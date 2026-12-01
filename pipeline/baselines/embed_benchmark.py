"""Frozen-feature benchmark for issue #49.

From the repository root:
    python pipeline/baselines/embed_benchmark.py --config pipeline/configs/benchmark_embeddings.yaml

For every backbone: extract one embedding per image (cached), then
  - fit logistic-regression and SVM heads (chosen by CV on train for BIP_US,
    on the validation split for last-databurn) and score the test split once;
  - for vision-language backbones, also classify zero-shot from text prompts.
Writes metrics.json, results.csv, and per-benchmark predictions under
runs/benchmark/embeddings/<timestamp>/.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from baselines.bip_us_labels import build_manifest as build_bip_manifest  # noqa: E402
from burnpipe.config import REPO_ROOT, load_config, resolve_cli_path, resolve_repo_path  # noqa: E402
from burnpipe.manifest import build_manifest, read_manifest  # noqa: E402
from burnpipe.metrics import classification_metrics  # noqa: E402

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-dir", default=None)
    parser.add_argument("--only", nargs="*", default=None, help="Subset of backbone names")
    args = parser.parse_args(argv)

    config_path = resolve_cli_path(args.config)
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    run_dir = (
        resolve_cli_path(args.run_dir)
        if args.run_dir
        else resolve_repo_path(f"runs/benchmark/{cfg['name']}/{datetime.now():%Y%m%d_%H%M%S}")
    )
    run_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = resolve_repo_path(f"runs/benchmark/{cfg['name']}/cache")
    cache_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "config.snapshot.yaml").write_text(config_path.read_text(encoding="utf-8"), encoding="utf-8")

    log_file = (run_dir / "train.log").open("w", encoding="utf-8")

    def log(message: str) -> None:
        print(message, flush=True)
        log_file.write(message + "\n")
        log_file.flush()

    try:
        _run(cfg, run_dir, cache_dir, args.only, log)
    finally:
        log_file.close()
    return 0


def _run(cfg, run_dir, cache_dir, only, log) -> None:
    import torch

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    log(f"device={device}" + (f" ({torch.cuda.get_device_name(0)})" if device.type == "cuda" else ""))

    benchmarks = {name: _load_benchmark(name, spec, run_dir) for name, spec in cfg["benchmarks"].items()}
    for name, bench in benchmarks.items():
        log(f"{name}: classes={bench['classes']}  " + "  ".join(
            f"{split}={_counts(bench, split)}" for split in ("train", "val", "test") if _idx(bench, split).size))

    backbone_names = [name for name in cfg["backbones"] if not only or name in only]
    results: list[dict] = []
    predictions: dict[str, dict[str, list[str]]] = {name: {} for name in benchmarks}
    backbone_info: dict[str, dict] = {}

    for backbone_name in backbone_names:
        spec = cfg["backbones"][backbone_name]
        log("")
        log(f"=== {backbone_name} ({spec['arch']})")
        model, normalize, text_encoder = _load_backbone(spec, device)
        backbone_info[backbone_name] = {"arch": spec["arch"], "params_millions": round(_params(model) / 1e6, 2)}

        for bench_name, bench in benchmarks.items():
            features, seconds_per_image = _embed(
                model, normalize, bench["paths"], cfg, device, cache_dir / f"{bench_name}__{backbone_name}.npz"
            )
            if seconds_per_image is not None:
                backbone_info[backbone_name][f"seconds_per_image_{device.type}"] = round(seconds_per_image, 5)
            features = _l2(features)
            log(f"  [{bench_name}] embedding dim={features.shape[1]}")

            for head_name, grid in cfg["heads"].items():
                result, test_pred = _fit_head(features, bench, head_name, grid, cfg)
                results.append(_row(bench_name, backbone_name, head_name, result))
                predictions[bench_name][f"{backbone_name}/{head_name}"] = test_pred
                _log_result(log, bench_name, backbone_name, head_name, result)

            if text_encoder is not None and bench_name in cfg.get("prompts", {}):
                result, test_pred = _zero_shot(features, bench, text_encoder, cfg["prompts"][bench_name], device)
                results.append(_row(bench_name, backbone_name, "zero_shot", result))
                predictions[bench_name][f"{backbone_name}/zero_shot"] = test_pred
                _log_result(log, bench_name, backbone_name, "zero_shot", result)

        del model
        if device.type == "cuda":
            torch.cuda.empty_cache()

    summary = {"benchmarks": {}, "backbones": backbone_info, "device": str(device)}
    for bench_name, bench in benchmarks.items():
        rows = sorted((r for r in results if r["benchmark"] == bench_name), key=lambda r: -r["test_macro_f1"])
        mcnemar = None
        if len(rows) >= 2:
            first, second = rows[0], rows[1]
            mcnemar = _mcnemar(
                bench["y"][_idx(bench, "test")],
                predictions[bench_name][f"{first['backbone']}/{first['head']}"],
                predictions[bench_name][f"{second['backbone']}/{second['head']}"],
                bench["classes"],
            )
            mcnemar.update({"model_a": f"{first['backbone']}/{first['head']}", "model_b": f"{second['backbone']}/{second['head']}"})
        # The model chosen by the declared rule: best selection score (training CV or
        # validation), never the test score. Ties keep config order.
        trained = [r for r in results if r["benchmark"] == bench_name and isinstance(r["selection_score"], float)]
        selected = max(trained, key=lambda r: r["selection_score"]) if trained else None
        summary["benchmarks"][bench_name] = {
            "selected_by_rule": selected and {
                "model": f"{selected['backbone']}/{selected['head']}",
                "selection_score": selected["selection_score"],
                "test_macro_f1": selected["test_macro_f1"],
                "test_accuracy": selected["test_accuracy"],
            },
            "task": bench["task"],
            "classes": bench["classes"],
            "selection": bench["selection"],
            "split_counts": {s: _counts(bench, s) for s in ("train", "val", "test") if _idx(bench, s).size},
            "ranking": rows,
            "mcnemar_top2": mcnemar,
        }
        _write_predictions(bench, predictions[bench_name], run_dir / f"predictions_{bench_name}.csv")
        log("")
        log(f"{bench_name} ranking by test macro-F1:")
        for r in rows:
            log(f"  {r['backbone']:<16} {r['head']:<10} acc={r['test_accuracy']:.4f}  macro_f1={r['test_macro_f1']:.4f}  "
                f"{r['key_recall_name']}={r['key_recall']:.4f}  sel={r['selection_score']}")
        if mcnemar:
            log(f"  McNemar top-2: b={mcnemar['b']} c={mcnemar['c']} p={mcnemar['p_value']:.4f}")
        if selected:
            log(f"  selected by {bench['selection']} (not by test): {selected['backbone']}/{selected['head']} "
                f"sel={selected['selection_score']}  test macro_f1={selected['test_macro_f1']:.4f}")

    (run_dir / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _write_results(results, run_dir / "results.csv")
    log(f"run directory: {run_dir}")


# ---------------------------------------------------------------- data

def _load_benchmark(name: str, spec: dict, run_dir: Path) -> dict:
    sub_cfg = load_config(spec["config"])
    classes = list(sub_cfg["classes"])
    if name == "bip_us":
        rows = build_bip_manifest(resolve_repo_path(sub_cfg["source"]["root"]))
        paths = [row["image_path"] for row in rows]
        labels = [row["graft"] for row in rows]
        splits = [row["split"] for row in rows]
        task = "graft vs non-graft"
        key = "graft"
    else:
        manifest = build_manifest(sub_cfg, run_dir / f"manifest_{name}")
        rows = read_manifest(manifest)
        paths = [str((REPO_ROOT / row["image_path"]).resolve()) for row in rows]
        labels = [row["label"] for row in rows]
        splits = [row["split"] for row in rows]
        task = "first / second / third degree"
        key = classes[-1]
    return {
        "name": name, "classes": classes, "paths": paths, "splits": np.array(splits),
        "y": np.array([classes.index(label) for label in labels]), "task": task,
        "selection": spec["selection"], "key_class": key, "rows": rows,
    }


def _idx(bench: dict, split: str) -> np.ndarray:
    return np.flatnonzero(bench["splits"] == split)


def _counts(bench: dict, split: str) -> dict[str, int]:
    y = bench["y"][_idx(bench, split)]
    return {name: int((y == i).sum()) for i, name in enumerate(bench["classes"])}


# ---------------------------------------------------------------- backbones

def _load_backbone(spec: dict, device):
    import torch

    kind, arch = spec["kind"], spec["arch"]
    text_encoder = None
    mean, std = IMAGENET_MEAN, IMAGENET_STD
    if kind == "torchvision":
        import torchvision

        weights = torchvision.models.get_model_weights(arch).DEFAULT
        model = torchvision.models.get_model(arch, weights=weights)
        if hasattr(model, "fc"):
            model.fc = torch.nn.Identity()
        else:
            # Replace only the last Linear, so blocks such as ConvNeXt's norm + flatten stay.
            last = max(i for i, layer in enumerate(model.classifier) if isinstance(layer, torch.nn.Linear))
            model.classifier[last] = torch.nn.Identity()
        forward = model
    elif kind == "timm":
        import timm

        model = timm.create_model(arch, pretrained=True, num_classes=0, img_size=224)
        data_cfg = timm.data.resolve_data_config({}, model=model)
        mean, std = data_cfg["mean"], data_cfg["std"]
        forward = model
    elif kind == "open_clip":
        import open_clip

        model, _, preprocess = open_clip.create_model_and_transforms(arch, pretrained=spec.get("pretrained"))
        tokenizer = open_clip.get_tokenizer(arch)
        for step in getattr(preprocess, "transforms", []):
            if step.__class__.__name__ == "Normalize":
                mean, std = tuple(step.mean), tuple(step.std)
        forward = model.encode_image

        def text_encoder(prompts: list[str]) -> np.ndarray:
            with torch.no_grad():
                tokens = tokenizer(prompts).to(device)
                return model.encode_text(tokens).float().cpu().numpy()
    else:
        raise SystemExit(f"Unknown backbone kind: {kind}")

    model.eval().to(device)
    return _Forward(model, forward), (mean, std), text_encoder


class _Forward:
    def __init__(self, model, forward):
        self.model, self.forward = model, forward

    def __call__(self, batch):
        return self.forward(batch)

    def parameters(self):
        return self.model.parameters()


def _params(model) -> int:
    return sum(p.numel() for p in model.parameters())


def _embed(model, normalize, paths, cfg, device, cache_path: Path):
    """Return (features, seconds per image). Reuses the cache when the image list matches."""
    import torch
    from PIL import Image
    import torchvision.transforms as T

    if cache_path.is_file():
        cached = np.load(cache_path, allow_pickle=False)
        if list(cached["paths"]) == [_rel(p) for p in paths]:
            return cached["features"], None

    size = int(cfg["image_size"])
    transform = T.Compose([T.Resize((size, size)), T.ToTensor(), T.Normalize(*normalize)])
    batch_size = int(cfg["batch_size"])
    chunks = []
    start = time.perf_counter()
    with torch.no_grad():
        for offset in range(0, len(paths), batch_size):
            images = []
            for path in paths[offset: offset + batch_size]:
                with Image.open(path) as image:
                    images.append(transform(image.convert("RGB")))
            chunks.append(model(torch.stack(images).to(device)).float().cpu().numpy())
    if device.type == "cuda":
        torch.cuda.synchronize()
    seconds = (time.perf_counter() - start) / len(paths)
    features = np.concatenate(chunks)
    np.savez(cache_path, features=features, paths=np.array([_rel(p) for p in paths]))
    return features, seconds


def _rel(path: str) -> str:
    try:
        return Path(path).resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def _l2(x: np.ndarray) -> np.ndarray:
    return x / np.clip(np.linalg.norm(x, axis=1, keepdims=True), 1e-12, None)


# ---------------------------------------------------------------- heads

def _make_pipeline(head_name: str, seed: int):
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC

    if head_name == "logreg":
        clf = LogisticRegression(max_iter=5000, class_weight="balanced", random_state=seed)
    elif head_name == "svm":
        clf = SVC(class_weight="balanced", random_state=seed)
    else:
        raise SystemExit(f"Unknown head: {head_name}")
    return Pipeline([("scale", StandardScaler()), ("clf", clf)])


def _fit_head(X, bench, head_name, grid, cfg):
    from sklearn.base import clone
    from sklearn.metrics import f1_score
    from sklearn.model_selection import GridSearchCV, ParameterGrid, RepeatedStratifiedKFold

    seed = int(cfg["seed"])
    y = bench["y"]
    train, test = _idx(bench, "train"), _idx(bench, "test")
    base = _make_pipeline(head_name, seed)

    if bench["selection"] == "train_cv":
        cv = RepeatedStratifiedKFold(n_splits=int(cfg["cv"]["n_splits"]), n_repeats=int(cfg["cv"]["n_repeats"]), random_state=seed)
        search = GridSearchCV(base, grid, scoring="accuracy", cv=cv, n_jobs=1).fit(X[train], y[train])
        model, params, selection_score = search.best_estimator_, search.best_params_, round(float(search.best_score_), 4)
    else:
        val = _idx(bench, "val")
        best = None
        for params in ParameterGrid(grid):
            candidate = clone(base).set_params(**params).fit(X[train], y[train])
            score = f1_score(y[val], candidate.predict(X[val]), average="macro")
            if best is None or score > best[0] + 1e-12:
                best = (score, params, candidate)
        selection_score, params, model = round(float(best[0]), 4), best[1], best[2]

    test_pred = model.predict(X[test])
    result = _score(y[test], test_pred, bench)
    result.update({
        "params": {k.replace("clf__", ""): v for k, v in params.items()},
        "selection_score": selection_score,
        "train_accuracy": float((model.predict(X[train]) == y[train]).mean()),
    })
    return result, [bench["classes"][i] for i in test_pred]


def _zero_shot(image_features, bench, text_encoder, prompts, device):
    class_vectors = []
    for name in bench["classes"]:
        class_vectors.append(_l2(text_encoder(prompts[name])).mean(axis=0))
    class_matrix = _l2(np.stack(class_vectors))
    test = _idx(bench, "test")
    test_pred = (image_features[test] @ class_matrix.T).argmax(axis=1)
    result = _score(bench["y"][test], test_pred, bench)
    result.update({"params": {"prompts_per_class": {k: len(v) for k, v in prompts.items()}},
                   "selection_score": "none (no training)", "train_accuracy": None})
    return result, [bench["classes"][i] for i in test_pred]


def _score(y_true, y_pred, bench) -> dict:
    metrics = classification_metrics(list(map(int, y_true)), list(map(int, y_pred)), bench["classes"])
    correct = int((np.asarray(y_true) == np.asarray(y_pred)).sum())
    return {"test": metrics, "test_correct": correct, "accuracy_ci95": _wilson(correct, len(y_true))}


def _row(bench_name, backbone, head, result) -> dict:
    metrics = result["test"]
    key = next(k for k in metrics["per_class"] if k in ("graft", "third")) if any(
        k in metrics["per_class"] for k in ("graft", "third")) else metrics["classes"][-1]
    return {
        "benchmark": bench_name, "backbone": backbone, "head": head,
        "test_accuracy": round(metrics["accuracy"], 4), "test_macro_f1": round(metrics["macro_f1"], 4),
        "test_correct": result["test_correct"], "test_n": metrics["n"],
        "accuracy_ci95": result["accuracy_ci95"],
        "per_class_recall": {k: round(v["recall"], 4) for k, v in metrics["per_class"].items()},
        "key_recall_name": f"recall_{key}", "key_recall": round(metrics["per_class"][key]["recall"], 4),
        "confusion_matrix": metrics["confusion_matrix"],
        "params": result["params"], "selection_score": result["selection_score"],
        "train_accuracy": result["train_accuracy"],
    }


def _log_result(log, bench_name, backbone, head, result) -> None:
    m = result["test"]
    recalls = "  ".join(f"{k}={v['recall']:.3f}" for k, v in m["per_class"].items())
    log(f"  [{bench_name}] {head:<9} sel={result['selection_score']}  test acc={m['accuracy']:.4f} "
        f"macro_f1={m['macro_f1']:.4f}  recall: {recalls}  params={result['params']}")


# ---------------------------------------------------------------- statistics and output

def _wilson(successes: int, n: int, z: float = 1.959964) -> list[float]:
    p = successes / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [round(centre - margin, 4), round(centre + margin, 4)]


def _mcnemar(y_true, pred_a, pred_b, classes) -> dict:
    """Exact McNemar test on which test images each model gets right."""
    from scipy.stats import binomtest

    truth = [classes[i] for i in y_true]
    a_right = np.array([p == t for p, t in zip(pred_a, truth)])
    b_right = np.array([p == t for p, t in zip(pred_b, truth)])
    b = int((a_right & ~b_right).sum())
    c = int((~a_right & b_right).sum())
    p_value = 1.0 if b + c == 0 else float(binomtest(b, b + c, 0.5).pvalue)
    return {"b": b, "c": c, "p_value": p_value}


def _write_predictions(bench, preds: dict[str, list[str]], path: Path) -> None:
    test = _idx(bench, "test")
    names = list(preds)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["image_path", "label"] + names)
        for position, index in enumerate(test):
            writer.writerow([_rel(bench["paths"][index]), bench["classes"][bench["y"][index]]]
                            + [preds[name][position] for name in names])


def _write_results(results: list[dict], path: Path) -> None:
    fields = ["benchmark", "backbone", "head", "test_accuracy", "test_macro_f1", "test_correct", "test_n",
              "key_recall_name", "key_recall", "selection_score", "train_accuracy", "params"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in results:
            writer.writerow({**row, "params": json.dumps(row["params"])})


if __name__ == "__main__":
    raise SystemExit(main())
