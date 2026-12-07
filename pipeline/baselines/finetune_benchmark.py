"""Fine-tuning benchmark for issue #50.

From the repository root (GPU recommended):
    python pipeline/baselines/finetune_benchmark.py --config pipeline/configs/benchmark_finetune.yaml

Trains every model in the config with every training seed on the same frozen split,
then applies the selection rule (mean validation macro-F1; ties go to the smaller,
faster model) and measures CPU latency. Finished runs are skipped, so an interrupted
benchmark can be restarted with the same --run-root.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from burnpipe.config import resolve_cli_path, resolve_repo_path  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-root", default=None, help="Folder for all runs (reuse it to resume)")
    parser.add_argument("--only", nargs="*", default=None, help="Subset of model names")
    parser.add_argument("--seeds", nargs="*", type=int, default=None, help="Override the training seeds")
    parser.add_argument("--epochs", type=int, default=None, help="Override epochs (smoke tests only)")
    parser.add_argument("--split-seed", type=int, default=None,
                        help="Override the base config's split seed (a different train/val/test split)")
    args = parser.parse_args(argv)

    bench_path = resolve_cli_path(args.config)
    bench = yaml.safe_load(bench_path.read_text(encoding="utf-8"))
    base = yaml.safe_load(resolve_repo_path(bench["base_config"]).read_text(encoding="utf-8"))
    split_seed = args.split_seed if args.split_seed is not None else bench.get("split_seed")
    if split_seed is not None:
        base["seed"] = int(split_seed)
        base["name"] = f"{base['name']}__split{int(split_seed)}"
    root = (
        resolve_cli_path(args.run_root)
        if args.run_root
        else resolve_repo_path(f"runs/benchmark/{bench['name']}/{datetime.now():%Y%m%d_%H%M%S}")
    )
    root.mkdir(parents=True, exist_ok=True)
    (root / "benchmark.snapshot.yaml").write_text(bench_path.read_text(encoding="utf-8"), encoding="utf-8")

    from burnpipe.engine import train

    models = [name for name in bench["models"] if not args.only or name in args.only]
    seeds = args.seeds or list(bench["train_seeds"])
    runs: dict[str, list[dict]] = {}
    for model_name in models:
        for seed in seeds:
            run_dir = root / model_name / f"seed{seed}"
            metrics_path = run_dir / "metrics.json"
            if not metrics_path.is_file():
                run_dir.mkdir(parents=True, exist_ok=True)
                config = _merged_config(base, bench, model_name)
                config_path = run_dir / "config.yaml"
                config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
                print(f"\n##### {model_name} seed {seed}", flush=True)
                started = time.perf_counter()
                train(str(config_path), args.epochs, None, str(run_dir), seed)
                (run_dir / "wall_seconds.txt").write_text(f"{time.perf_counter() - started:.1f}", encoding="utf-8")
            runs.setdefault(model_name, []).append(_read_run(run_dir))

    latency = {name: _cpu_latency(bench["models"][name]["backbone"], bench.get("cpu_latency", {})) for name in models}
    summary = _summarise(runs, latency, base)
    (root / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _print_summary(summary)
    print(f"run root: {root}")
    return 0


def _merged_config(base: dict, bench: dict, model_name: str) -> dict:
    config = json.loads(json.dumps(base))
    config["name"] = f"{base['name']}__{model_name}"
    config["train"] = {**config.get("train", {}), **bench.get("train", {}), **bench["models"][model_name]}
    return config


def _read_run(run_dir: Path) -> dict:
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    val = metrics["val_at_best"]
    wall = run_dir / "wall_seconds.txt"
    return {
        "run_dir": str(run_dir),
        "train_seed": metrics["train_seed"],
        "best_epoch": val["epoch"],
        "val_macro_f1": val["macro_f1"],
        "val_recall": {k: v["recall"] for k, v in val["per_class"].items()},
        "test_accuracy": metrics["accuracy"],
        "test_macro_f1": metrics["macro_f1"],
        "test_recall": {k: v["recall"] for k, v in metrics["per_class"].items()},
        "test_confusion_matrix": metrics["confusion_matrix"],
        "wall_seconds": float(wall.read_text()) if wall.is_file() else None,
    }


def _cpu_latency(backbone: str, cfg: dict) -> dict:
    import torch

    from burnpipe.model import build_model

    torch.set_num_threads(int(cfg.get("threads", 4)))
    model = build_model(backbone, num_classes=3, pretrained=False).eval()
    params = sum(p.numel() for p in model.parameters())
    image = torch.randn(1, 3, 224, 224)
    with torch.no_grad():
        for _ in range(int(cfg.get("warmup", 5))):
            model(image)
        started = time.perf_counter()
        iterations = int(cfg.get("iterations", 30))
        for _ in range(iterations):
            model(image)
    return {
        "params_millions": round(params / 1e6, 2),
        "cpu_ms_per_image": round((time.perf_counter() - started) / iterations * 1000, 1),
        "cpu_threads": int(cfg.get("threads", 4)),
    }


def _summarise(runs: dict[str, list[dict]], latency: dict, base: dict) -> dict:
    classes = list(base["classes"])
    key = classes[-1]
    table = {}
    for name, items in runs.items():
        def stat(values):
            return {"mean": round(statistics.mean(values), 4),
                    "std": round(statistics.stdev(values), 4) if len(values) > 1 else 0.0}

        table[name] = {
            "seeds": [item["train_seed"] for item in items],
            "val_macro_f1": stat([item["val_macro_f1"] for item in items]),
            f"val_recall_{key}": stat([item["val_recall"][key] for item in items]),
            "test_macro_f1": stat([item["test_macro_f1"] for item in items]),
            "test_accuracy": stat([item["test_accuracy"] for item in items]),
            "test_recall": {c: stat([item["test_recall"][c] for item in items]) for c in classes},
            **latency[name],
            "runs": items,
        }

    ranked = sorted(table, key=lambda name: -table[name]["val_macro_f1"]["mean"])
    leader = ranked[0]
    tied = [
        name for name in ranked
        if table[leader]["val_macro_f1"]["mean"] - table[name]["val_macro_f1"]["mean"]
        <= max(table[leader]["val_macro_f1"]["std"], table[name]["val_macro_f1"]["std"])
    ]
    chosen = min(tied, key=lambda name: (table[name]["params_millions"], table[name]["cpu_ms_per_image"]))
    return {
        "split": base["name"],
        "split_seed": int(base.get("seed", 42)),
        "key_class": key,
        "selection_rule": "highest mean validation macro-F1; models within the larger seed std of the leader "
                          "are tied and the smallest (then fastest) tied model is chosen; test never used to choose",
        "ranking_by_val": ranked,
        "val_leader": leader,
        "tied_with_leader": tied,
        "selected": chosen,
        "models": table,
    }


def _print_summary(summary: dict) -> None:
    key = summary["key_class"]
    print(f"\nmodel                val macro-F1      test macro-F1     test recall {key:<7} params(M)  cpu ms")
    for name in summary["ranking_by_val"]:
        row = summary["models"][name]
        third = row["test_recall"][key]
        print(f"{name:<20} {row['val_macro_f1']['mean']:.4f}±{row['val_macro_f1']['std']:.4f}  "
              f"{row['test_macro_f1']['mean']:.4f}±{row['test_macro_f1']['std']:.4f}  "
              f"{third['mean']:.4f}±{third['std']:.4f}     {row['params_millions']:>7}  {row['cpu_ms_per_image']:>6}")
    print(f"val leader: {summary['val_leader']}  tied: {summary['tied_with_leader']}  selected: {summary['selected']}")


if __name__ == "__main__":
    raise SystemExit(main())
