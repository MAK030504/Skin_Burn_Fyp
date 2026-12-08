# Extra experiments after #50: recipe ablation, split robustness, BIP_US fine-tuning

Follow-up checks on the [#50 fine-tuning benchmark](benchmark_finetune.md). None of them changes the pipeline classifier decision (DINOv2 ViT-S/14, confirmed 1 December 2026). They test whether that decision and the #50 conclusions hold up.

All runs: GIKI RTX A2000 12 GB, training seeds 1, 2, 3, test scored once per run, checkpoint on best validation macro-F1. The machine was shared and heavily loaded (load average about 300 throughout), so **the CPU latency columns in these `summary.json` files are not comparable with #50 and are not quoted here.**

| Experiment | Config | Runs |
|---|---|---:|
| 1. Recipe ablation (ResNet-18, old vs new recipe) | `pipeline/configs/experiment_recipe_ablation.yaml` | 6 |
| 2. Split robustness (5 models × split seeds 7 and 123) | `pipeline/configs/experiment_split_robustness.yaml --split-seed {7,123}` | 30 |
| 3. Fine-tuning on BIP_US (7 models) | `pipeline/configs/experiment_bip_us_finetune.yaml` | 21 |

## 1. Was it the data or the recipe?

#50 reported ResNet-18 going from 0.616 (old split, old recipe) to 0.727 (deduplicated split, new recipe) and could not say which change did it. Here both recipes are trained on the same deduplicated split (seed 42, 784 / 165 / 165).

| ResNet-18 recipe | Val macro-F1 | Test macro-F1 | Test acc. | Test recall 3rd | Best epochs |
|---|---:|---:|---:|---:|---|
| Old: basic augmentation, constant LR, fp32, 8 epochs, patience 3 | 0.656 ± 0.005 | **0.739 ± 0.011** | 0.741 | **0.855 ± 0.097** | 4, 3, 8 |
| New (#50): strong augmentation, cosine, AMP, 20 epochs, patience 5 | **0.679 ± 0.011** | 0.727 ± 0.042 | 0.737 | 0.718 ± 0.026 | 15, 8, 9 |

- **The gain came from cleaning the data, not from the recipe.** On the cleaned split the old recipe already scores 0.739 on test. The new recipe raises validation macro-F1 by 0.02, but test macro-F1 is level (the difference is inside the seed spread).
- The new-recipe rows match #50 exactly (0.679 / 0.727, best epochs 15, 8, 9), so training is reproducible run to run.
- Removing the 105 conflicting-label and near-duplicate images (1,219 → 1,114) is what lifted the score. That supports keeping deduplication as a required step in the pipeline.

## 2. Does the choice survive a different split?

The five models that were tied on validation or led on test in #50 were retrained on two more random stratified splits of the same 1,114 deduplicated images. Every split has the same class counts (test 69 / 57 / 39). The test sets differ from seed 42's: they share only 29 (seed 7) and 38 (seed 123) of 165 images with it.

Selected model per split (same rule as #50: highest validation macro-F1, ties within the larger seed std, smallest tied model wins):

| Split seed | Validation leader | Tied | **Selected** | Test leader |
|---:|---|---|---|---|
| 42 (#50) | CLIP ViT-B/32 | CLIP, DINOv2-S, BiomedCLIP | **DINOv2-S** | EfficientNet-B0 (0.786) |
| 7 | BiomedCLIP | BiomedCLIP, CLIP, DINOv2-S, ConvNeXt-T | **DINOv2-S** | ConvNeXt-T (0.751) |
| 123 | ConvNeXt-T | ConvNeXt-T, DINOv2-S, BiomedCLIP | **DINOv2-S** | ConvNeXt-T (0.779) |

Test macro-F1 (mean of 3 training seeds) and test third-degree recall, per split:

| Model | Test F1, s42 | s7 | s123 | **Mean** | 3rd recall, s42 | s7 | s123 | **Mean** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ConvNeXt-Tiny | 0.784 | 0.751 | 0.779 | **0.771** | 0.872 | 0.761 | 0.769 | 0.801 |
| CLIP ViT-B/32 | 0.759 | 0.741 | 0.770 | 0.757 | 0.838 | 0.795 | 0.821 | **0.818** |
| **DINOv2-S** (selected) | 0.715 | 0.741 | 0.769 | 0.742 | 0.701 | 0.709 | 0.744 | **0.718** |
| EfficientNet-B0 | 0.786 | 0.693 | 0.707 | 0.729 | 0.872 | 0.735 | 0.812 | 0.806 |
| BiomedCLIP | 0.702 | 0.733 | 0.741 | 0.725 | 0.786 | 0.752 | 0.769 | 0.769 |

Mean validation macro-F1 over the three splits: BiomedCLIP 0.757, DINOv2-S 0.756, ConvNeXt-T 0.752, CLIP 0.745, EfficientNet-B0 0.722.

What this shows:

- **The selection rule is stable.** DINOv2-S is tied with the leader on every split and is the smallest tied model each time, so it is chosen on all three.
- **EfficientNet-B0's test lead in #50 was luck of the split.** It was first on test at seed 42 and last at seeds 7 and 123, and it never tied on validation. It should no longer be described as the strongest alternative on test.
- **ConvNeXt-Tiny is the most consistent on test** (0.751–0.784, mean 0.771). It ties on validation in two of three splits.
- **DINOv2-S has the lowest third-degree recall of the five on every split** (0.70–0.74, mean 0.72; the others average 0.77–0.82). This is now a consistent finding, not noise from one split. If the SRS keeps a third-degree recall target, DINOv2-S as trained here is the weakest of the five on it. Any change to the rule (for example a recall floor) still has to be made before the gold set is scored.
- Validation and test still disagree on the order within each split. With 165 images per set, gaps of 0.03 are within sampling noise. Averaging over splits is more trustworthy than any single split.

## 3. Fine-tuning on BIP_US (graft vs non-graft)

Same task and test set as the [Yadav SVM reproduction](baseline_yadav_bip_us.md): 74 clinical test images, official split. The 20 training images were split into 16 train and 4 validation (2 per class, seed 42). Up to 40 epochs, patience 10, batch 16, strong augmentation, cosine LR, AMP, and the per-model learning rates from #50.

| Model | Val macro-F1 | Test macro-F1 | Test acc. | Test recall graft | Per-seed test acc. |
|---|---:|---:|---:|---:|---|
| CLIP ViT-B/32 | 1.000 ± 0.000 | **0.796 ± 0.067** | **0.806** | **0.911** | 0.824, 0.851, 0.743 |
| ConvNeXt-Tiny | 1.000 ± 0.000 | 0.757 ± 0.124 | 0.761 | 0.772 | 0.865, 0.622, 0.797 |
| ResNet-18 | 0.822 ± 0.154 | 0.732 ± 0.063 | 0.739 | 0.691 | 0.662, 0.757, 0.797 |
| DINOv2-S (rule's pick) | 0.911 ± 0.154 | 0.667 ± 0.191 | 0.671 | 0.715 | 0.459, 0.838, 0.716 |
| MobileNetV3-Large | 0.733 ± 0.000 | 0.611 ± 0.170 | 0.617 | 0.480 | – |
| BiomedCLIP | 0.911 ± 0.154 | 0.584 ± 0.051 | 0.590 | 0.610 | – |
| EfficientNet-B0 | 0.733 ± 0.000 | 0.541 ± 0.114 | 0.577 | 0.317 | – |
| *Yadav SVM, colour + 2×2 HoG ([#47](baseline_yadav_bip_us.md))* | – | *0.824* | *0.824* | – | one run |
| *Yadav SVM, colour only* | – | *0.778* | *0.784* | – | one run |
| *Best frozen embedding, EfficientNet-B0 + SVM ([#49](benchmark_embeddings.md))* | – | – | *0.811* | – | one run |
| *Majority class* | – | – | *0.554* | – | – |

- **Fine-tuning on 16 images does not beat the hand-crafted SVM.** The best model, CLIP ViT-B/32 (mean 0.806 accuracy, graft recall 0.91), is level with the Yadav SVM (0.824) and the best frozen embedding (0.811). With 74 test images one image is 1.35 points, and the 95% interval around 0.82 is roughly 0.72–0.89.
- **Seed variance is very large.** DINOv2-S ranges from 0.46 (chance) to 0.84 across seeds, and ConvNeXt-Tiny from 0.62 to 0.86. With 16 training images, the training seed matters about as much as the architecture.
- **Validation selection is meaningless at this size.** Four validation images give macro-F1 values of 0.73, 0.82, 0.91 or 1.0, and four models tie at the top. The rule still runs (it picks DINOv2-S, the smallest tied model), but this result should not be used to choose anything.
- **Conclusion for the report:** with about 20 labelled images, the hand-crafted colour and HoG features and pretrained embeddings are as good as end-to-end fine-tuning. Fine-tuning pays off on the larger last-databurn set (#50), not here.

## Limitations

- Last-databurn labels are web folder names, not clinician-verified. BIP_US labels are clinical, but there are only 94 images.
- Three training seeds; split robustness uses three splits of the same 1,114 images, which is not an external test.
- CPU latency was not measured reliably because the machine was heavily loaded.
- The log line "No pretrained weights loaded for model 'ViT-B-32-quickgelu'" comes from building an untrained model only to time CPU latency (`finetune_benchmark.py`, `pretrained=False`). The trained CLIP models load the OpenAI weights.

Raw outputs (on the A2000, not committed): `runs/benchmark/extra/{recipe_ablation,split_seed7,split_seed123,bip_us_finetune}/summary.json`.
