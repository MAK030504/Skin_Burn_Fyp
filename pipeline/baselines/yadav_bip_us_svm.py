"""Yadav et al. (2019) style SVM baseline on the official BIP_US split.

From the repository root:
    python pipeline/baselines/yadav_bip_us_svm.py --config pipeline/configs/baseline_yadav_bip_us.yaml

Steps: read labels from README.pdf, build the frozen 20/74 manifest, extract
colour + HoG features, pick SVM hyperparameters by cross-validation on the
training images only, then score the 74 test images once per feature set.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from baselines.bip_us_labels import build_manifest, count_by  # noqa: E402
from baselines.yadav_features import COLOR_FEATURE_NAMES, extract  # noqa: E402
from burnpipe.config import load_config, resolve_cli_path, resolve_repo_path  # noqa: E402
from burnpipe.metrics import classification_metrics, format_metrics  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-dir", default=None, help="Output folder (default: runs/baseline/<name>/<timestamp>)")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    run_dir = (
        resolve_cli_path(args.run_dir)
        if args.run_dir
        else resolve_repo_path(f"runs/baseline/{cfg['name']}/{datetime.now():%Y%m%d_%H%M%S}")
    )
    run_dir.mkdir(parents=True, exist_ok=True)
    log_file = (run_dir / "train.log").open("w", encoding="utf-8")

    def log(message: str) -> None:
        print(message)
        log_file.write(message + "\n")
        log_file.flush()

    try:
        _run(cfg, run_dir, log)
    finally:
        log_file.close()
    return 0


def _run(cfg: dict, run_dir: Path, log) -> None:
    classes = list(cfg["classes"])
    positive = cfg["positive_class"]
    root = resolve_repo_path(cfg["source"]["root"])

    rows = build_manifest(root)
    _check_counts(rows, cfg["source"]["expected_counts"])
    _write_manifest(rows, run_dir / "manifest.csv")
    shutil.copyfile(cfg["_config_path"], run_dir / "config.snapshot.yaml")

    log(cfg["label_note"].strip())
    for split in ("train", "test"):
        log(f"{split}: graft={count_by(rows, split, 'graft')}  depth={count_by(rows, split, 'depth')}")

    features = [extract(row["image_path"], cfg) for row in rows]
    log(f"features: color={len(COLOR_FEATURE_NAMES)}  hog={features[0]['hog'].size}  image_size={cfg['image']['size']}")

    train_idx = [i for i, row in enumerate(rows) if row["split"] == "train"]
    test_idx = [i for i, row in enumerate(rows) if row["split"] == "test"]
    y = np.array([classes.index(row["graft"]) for row in rows])

    majority = _majority_baseline(y[train_idx], y[test_idx], classes)
    log(f"majority baseline (always '{classes[majority['predicted_class']]}'): test accuracy={majority['accuracy']:.4f}")

    feature_sets = [cfg["features"]["primary"]] + list(cfg["features"].get("ablations", []))
    results = {}
    cv_rows = []
    for feature_set in feature_sets:
        X = np.stack([_combine(item, feature_set) for item in features])
        result, search = _fit_and_score(X, y, train_idx, test_idx, classes, positive, cfg)
        results[feature_set] = result
        for params, mean, std in zip(
            search.cv_results_["params"],
            search.cv_results_["mean_test_score"],
            search.cv_results_["std_test_score"],
        ):
            cv_rows.append({"feature_set": feature_set, **{k.replace("svc__", ""): v for k, v in params.items()},
                            "cv_mean": round(float(mean), 4), "cv_std": round(float(std), 4)})
        log("")
        log(f"[{feature_set}] dims={X.shape[1]}  best={result['best_params']}  cv_{cfg['train']['scoring']}={result['cv_best_score']:.4f}")
        log(f"  train accuracy={result['train_accuracy']:.4f}")
        log(f"  test sensitivity({positive})={result['sensitivity']:.4f}  specificity={result['specificity']:.4f}  "
            f"accuracy 95% CI={result['accuracy_ci95'][0]:.3f}-{result['accuracy_ci95'][1]:.3f}")
        log("  " + format_metrics(result["test"]).replace("\n", "\n  "))

    hog_sweep = None
    variants = cfg["features"].get("hog_variants", {})
    if variants:
        hog_sweep = _hog_sweep(features, variants, y, train_idx, cfg, log)
        chosen = hog_sweep["selected_feature_set"]
        X = np.stack([_combine(item, chosen) for item in features])
        result, search = _fit_and_score(X, y, train_idx, test_idx, classes, positive, cfg)
        results[chosen] = result
        log(f"[{chosen}] selected on training CV only; test scored once")
        log(f"  best={result['best_params']}  train accuracy={result['train_accuracy']:.4f}")
        log(f"  test sensitivity({positive})={result['sensitivity']:.4f}  specificity={result['specificity']:.4f}  "
            f"accuracy 95% CI={result['accuracy_ci95'][0]:.3f}-{result['accuracy_ci95'][1]:.3f}")
        log("  " + format_metrics(result["test"]).replace("\n", "\n  "))

    primary = cfg["features"]["primary"]
    _write_predictions(rows, test_idx, results, classes, run_dir / "predictions.csv")
    _write_cv(cv_rows, run_dir / "cv_results.csv")

    summary = {
        "name": cfg["name"],
        "task": cfg["task"],
        "label_note": cfg["label_note"].strip(),
        "classes": classes,
        "positive_class": positive,
        "split": {split: count_by(rows, split, "graft") for split in ("train", "test")},
        "test_depth_counts": count_by(rows, "test", "depth"),
        "primary_feature_set": primary,
        "majority_baseline": majority,
        "hog_sweep": hog_sweep,
        "results": {name: {k: v for k, v in res.items() if k != "predictions"} for name, res in results.items()},
        "paper_reference": cfg.get("paper_reference"),
        "config": {"image": cfg["image"], "features": cfg["features"], "train": cfg["train"], "seed": cfg["seed"]},
    }
    (run_dir / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    best = results[primary]
    log("")
    log(f"PRIMARY [{primary}] test accuracy={best['test']['accuracy']:.4f} "
        f"({best['test_correct']}/{best['test']['n']})  macro_f1={best['test']['macro_f1']:.4f}  "
        f"paper={cfg['paper_reference']['test_accuracy']:.4f}")
    log(f"run directory: {run_dir}")


def _combine(item: dict, feature_set: str) -> np.ndarray:
    return np.concatenate([item[name] for name in feature_set.split("+")])


def _fit_and_score(X, y, train_idx, test_idx, classes, positive, cfg):
    search = _grid_search(X[train_idx], y[train_idx], cfg)

    train_pred = search.predict(X[train_idx])
    test_pred = search.predict(X[test_idx])
    test_metrics = classification_metrics(y[test_idx].tolist(), test_pred.tolist(), classes)
    correct = int((test_pred == y[test_idx]).sum())
    negative = next(name for name in classes if name != positive)
    return {
        "best_params": {k.replace("svc__", ""): v for k, v in search.best_params_.items()},
        "cv_best_score": float(search.best_score_),
        "feature_dims": int(X.shape[1]),
        "train_accuracy": float((train_pred == y[train_idx]).mean()),
        "test": test_metrics,
        "test_correct": correct,
        "sensitivity": test_metrics["per_class"][positive]["recall"],
        "specificity": test_metrics["per_class"][negative]["recall"],
        "accuracy_ci95": _wilson(correct, len(test_idx)),
        "predictions": test_pred.tolist(),
    }, search


def _hog_sweep(features, variants, y, train_idx, cfg, log) -> dict:
    """Rank colour+HoG variants by cross-validation on the training images only.

    The test split is not touched here. Ties go to the variant with fewer dimensions.
    """
    log("")
    log("HoG sweep (colour + each HoG variant), scored by training CV only:")
    ranking = []
    for name in variants:
        feature_set = f"color+hog_{name}"
        X = np.stack([_combine(item, feature_set) for item in features])
        search = _grid_search(X[train_idx], y[train_idx], cfg)
        entry = {
            "feature_set": feature_set,
            "dims": int(X.shape[1]),
            "cv_score": round(float(search.best_score_), 4),
            "cv_std": round(float(search.cv_results_["std_test_score"][search.best_index_]), 4),
            "best_params": {k.replace("svc__", ""): v for k, v in search.best_params_.items()},
        }
        ranking.append(entry)
        log(f"  {feature_set:<26} dims={entry['dims']:<4} cv_{cfg['train']['scoring']}={entry['cv_score']:.4f} "
            f"(sd {entry['cv_std']:.3f})  best={entry['best_params']}")
    ranking.sort(key=lambda entry: (-entry["cv_score"], entry["dims"]))
    log(f"  selected: {ranking[0]['feature_set']}")
    return {"selection_rule": "highest training CV score, ties to fewer dims; test scored once",
            "ranking": ranking, "selected_feature_set": ranking[0]["feature_set"]}


def _grid_search(X_train, y_train, cfg):
    from sklearn.model_selection import GridSearchCV, RepeatedStratifiedKFold
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC

    seed = int(cfg["seed"])
    cv_cfg = cfg["train"]["cv"]
    cv = RepeatedStratifiedKFold(n_splits=int(cv_cfg["n_splits"]), n_repeats=int(cv_cfg["n_repeats"]), random_state=seed)
    model = Pipeline([("scale", StandardScaler()), ("svc", SVC(random_state=seed))])
    search = GridSearchCV(model, cfg["train"]["grid"], scoring=cfg["train"]["scoring"], cv=cv, refit=True, n_jobs=1)
    return search.fit(X_train, y_train)


def _majority_baseline(y_train, y_test, classes) -> dict:
    predicted = int(np.bincount(y_train, minlength=len(classes)).argmax())
    correct = int((y_test == predicted).sum())
    return {"predicted_class": predicted, "accuracy": correct / len(y_test), "correct": correct, "n": len(y_test)}


def _wilson(successes: int, n: int, z: float = 1.959964) -> list[float]:
    p = successes / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [round(centre - margin, 4), round(centre + margin, 4)]


def _check_counts(rows: list[dict], expected: dict) -> None:
    for split, wanted in expected.items():
        found = count_by(rows, split, "graft")
        if found != dict(sorted(wanted.items())):
            raise SystemExit(f"{split} counts {found} differ from the config's expected_counts {wanted}.")


def _write_manifest(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["image_path", "photo_id", "depth", "graft", "split"])
        writer.writeheader()
        writer.writerows(rows)


def _write_predictions(rows, test_idx, results, classes, path: Path) -> None:
    names = list(results)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["photo_id", "depth", "graft"] + [f"pred_{name}" for name in names])
        for position, index in enumerate(test_idx):
            row = rows[index]
            writer.writerow([row["photo_id"], row["depth"], row["graft"]]
                            + [classes[results[name]["predictions"][position]] for name in names])


def _write_cv(cv_rows: list[dict], path: Path) -> None:
    fields = ["feature_set", "kernel", "C", "gamma", "cv_mean", "cv_std"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(cv_rows)


if __name__ == "__main__":
    raise SystemExit(main())
