# Classification pipeline

Image-level burn degree classifier. The first source is the Kaggle `last-databurn` folders (`1st degree`, `2nd degree`, `3nd degree`). Those names are public labels, not a clinician review.

The trainer does not care which folder the pictures came from. It reads a manifest of `image_path` + `degree`. When the reviewed labels are ready, point a new config at that folder or CSV and run the same command. Keep the two runs separate. They are not the same experiment.

## Train the current labeled set

From the repository root:

```powershell
python run_pipeline.py train --config pipeline/configs/classify_last_databurn.yaml
```

That builds a stratified 70/15/15 split (seed 42), fine-tunes ImageNet ResNet-18, keeps the checkpoint with the best validation macro-F1, and scores the test split once. Outputs land in `runs/classify/last_databurn_degree/<timestamp>/`:

| File | What it is |
|---|---|
| `manifest.csv` | Frozen split used for this run |
| `manifest_meta.json` | Class counts and the label warning |
| `skipped.csv` | Unreadable files and exact-byte duplicates |
| `best.pt` | Weights selected on validation macro-F1 |
| `history.csv` | Loss and validation scores per epoch |
| `metrics.json` | Test accuracy, macro-F1, per-class scores, confusion matrix |
| `config.snapshot.yaml` | Config copied into the run |

A short look at the split, without training:

```powershell
python run_pipeline.py prepare --config pipeline/configs/classify_last_databurn.yaml
```

Smoke test (a few steps, no test-set score):

```powershell
python run_pipeline.py train --config pipeline/configs/classify_last_databurn.yaml --max-steps 2
```

Score a finished run again, or classify one photo:

```powershell
python run_pipeline.py evaluate --run-dir runs/classify/last_databurn_degree/<timestamp>
python run_pipeline.py predict --run-dir runs/classify/last_databurn_degree/<timestamp> --image path\to\burn.jpg
```

This machine build uses CPU PyTorch. Eight epochs is the default. `--epochs 3` is enough to confirm the loop if you do not want a full baseline yet.

## Train again on better labels

Put reviewed images in class folders:

```text
datasets/gold/first/
datasets/gold/second/
datasets/gold/third/
```

or write `datasets/gold/labels.csv` with columns `image_path,degree`. Then:

```powershell
python run_pipeline.py train --config pipeline/configs/classify_gold.example.yaml
```

Edit that file first if the folder or CSV path differs. `degree` must be `first`, `second`, or `third`.

`efficientnet_b0` is the other backbone. Set `train.backbone` in the config.

## What this run is not

- Not a clinical accuracy number. Say which dataset and that the labels are folder names.
- Not segmentation, severity, or recovery. Those need masks and paired visits. Degree classification is the first module on the roadmap.
- Not mixed with BIP_US. That set uses superficial / deep dermal / full thickness, which is a different label scheme.
- Roboflow exports are not in this config. Several of them use unnamed classes `0/1/2` or add a fourth degree, so they are not the same three-class task.

## Literature baseline: Yadav et al. (2019) SVM on BIP_US

A classical baseline kept apart from the degree trainer. It reads the BIP_US labels from the database `README.pdf`, keeps the official 20 training / 74 test split, collapses depth into graft vs non-graft (superficial dermal = non-graft), extracts CIELAB colour statistics and HoG, picks SVM hyperparameters by cross-validation on the training images, and scores the test images once.

From the repository root (CPU, a few seconds):

```powershell
python pipeline/baselines/yadav_bip_us_svm.py --config pipeline/configs/baseline_yadav_bip_us.yaml
```

It needs `datasets/bip_us/extracted/Burns_BIP_US_database/` with `README.pdf`, `Training set/`, and `Testing set/`. The run stops if the label counts differ from the config. Outputs land in `runs/baseline/yadav_bip_us/<timestamp>/`:

| File | What it is |
|---|---|
| `manifest.csv` | Every image with photo id, depth, graft label, and split |
| `metrics.json` | Test metrics per feature set, majority baseline, chosen hyperparameters, paper reference |
| `predictions.csv` | Test prediction per image for each feature set |
| `cv_results.csv` | Cross-validation score for every hyperparameter combination |
| `train.log`, `config.snapshot.yaml` | Log and config copy |

The config also lists `hog_variants`. Each is combined with the colour features and ranked by cross-validation on the training images only; the winner is scored on test once and reported as a separate follow-up result (`hog_sweep` in `metrics.json`).

Results and the deviations from the paper are in [`Documenations/results/baseline_yadav_bip_us.md`](../Documenations/results/baseline_yadav_bip_us.md). This is a binary graft task on a different dataset; do not put it in the same headline as the last-databurn degree result.

## Benchmark: frozen embeddings (issue #49)

ResNet-18, EfficientNet-B0, DINOv2-S, CLIP ViT-B/32, and BiomedCLIP as fixed feature extractors with logistic-regression and SVM heads, plus zero-shot prompts for the CLIP models, on BIP_US and last-databurn. Best run on the GPU machine; embeddings are cached under `runs/benchmark/embeddings/cache/`.

```powershell
python pipeline/baselines/embed_benchmark.py --config pipeline/configs/benchmark_embeddings.yaml
```

`--only resnet18 dinov2_vits14` limits the backbones. `benchmark_embeddings_dedup.yaml` runs the same benchmark on the deduplicated split. Outputs: `metrics.json` (ranking, the model picked by the selection rule, McNemar test), `results.csv`, and test predictions per benchmark. Results: [`Documenations/results/benchmark_embeddings.md`](../Documenations/results/benchmark_embeddings.md).

## Benchmark: fine-tuning and the pipeline classifier (issue #50)

`classify_last_databurn_dedup.yaml` adds perceptual-hash near-duplicate removal (`dedup.phash_max_distance: 12`) to the last-databurn split. The runner fine-tunes seven backbones (`resnet18`, `efficientnet_b0`, `mobilenet_v3_large`, `convnext_tiny`, `dinov2_vits14`, `clip_vitb32`, `biomedclip`) with three training seeds on that split, picks one by mean validation macro-F1, and measures CPU latency. Finished runs are skipped, so the same `--run-root` resumes.

```powershell
python pipeline/baselines/finetune_benchmark.py --config pipeline/configs/benchmark_finetune.yaml
```

Trainer options added for this (all off unless a config sets them): `train.augment: strong`, `train.scheduler: cosine`, `train.amp: true`, and `--seed` / `train.seed` for a training seed separate from the split seed. Results and the decision: [`Documenations/results/benchmark_finetune.md`](../Documenations/results/benchmark_finetune.md).
