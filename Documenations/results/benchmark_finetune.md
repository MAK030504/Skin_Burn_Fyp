# Fine-tuning benchmark and pipeline classifier choice (issue #50)

Seven backbones fine-tuned end to end on the deduplicated last-databurn split, three training seeds each, plus the frozen-feature benchmark from #49 rerun on the same split. The pipeline classifier is chosen by a rule written into the config before any run.

Labels are Kaggle folder names, not a clinician review. None of these numbers is a clinical accuracy.

## Step 1: near-duplicate removal

The old split removed exact-byte copies only. A perceptual-hash step (`dedup.phash_max_distance` in the manifest) now groups images whose 64-bit pHash differs by at most 12 bits.

**How 12 was chosen:** sample pairs were inspected at several distances before any training. Every pair at distance ≤ 12 was the same photo (resized, re-encoded, or with a stock-photo watermark). From 14 upward most pairs were different photos, and the pair count jumps (73 pairs at ≤ 12, 93 at 14, 262 at 16, 986 at 18).

| Removed (on top of 111 exact same-label copies) | Images |
|---|---:|
| Exact copies filed under two labels (both copies now dropped) | 27 + 25 |
| Near-duplicate extra copies, same label | 46 |
| Near-duplicate groups whose copies carry different labels (whole group dropped) | 34 |

| Split | Old (`classify_last_databurn.yaml`) | New (`classify_last_databurn_dedup.yaml`) |
|---|---|---|
| Images kept | 1,219 | **1,114** |
| Train / val / test | 855 / 182 / 182 | **784 / 165 / 165** |
| Test first / second / third | 76 / 64 / 42 | 69 / 57 / 39 |

The old config is unchanged and still rebuilds its 1,219-image split, so earlier results stay reproducible. Old and new numbers are **not comparable row for row**: the data changed and so did the training recipe.

Seen while choosing the threshold: the "1st degree" folder contains photos that are not burns (an eye stye, rashes, what looks like a fungal skin infection). Deduplication does not fix that; clinician review of the gold set is still needed.

## Step 2: fine-tuning recipe (fixed before any run)

| Setting | Value |
|---|---|
| Config | `pipeline/configs/benchmark_finetune.yaml` (base: `classify_last_databurn_dedup.yaml`) |
| Command | `python pipeline/baselines/finetune_benchmark.py --config pipeline/configs/benchmark_finetune.yaml` |
| Split seed | 42 for every run (same 784 / 165 / 165 images) |
| Training seeds | 1, 2, 3 |
| Augmentation | Horizontal and vertical flip, rotation ±15°, colour jitter, full-frame resize to 224 (no crop) |
| Loss | Class-weighted cross-entropy |
| Optimiser | AdamW, cosine schedule, mixed precision, up to 20 epochs, early stop after 5 epochs without validation macro-F1 improvement |
| CNN learning rate / weight decay | 3e-4 / 1e-4 (ConvNeXt-Tiny 1e-4 / 0.05) |
| ViT learning rate / weight decay | 2e-5 / 0.05 (DINOv2, CLIP and BiomedCLIP image encoders) |
| Checkpoint | Best validation macro-F1; test scored once per run |
| Where it ran | GIKI RTX A2000 12 GB; 30–115 s per run, 21 runs |
| CPU latency | Same machine's CPU, 4 threads, batch of 1, 224×224, mean of 30 runs after 5 warm-up |

## Step 3: results

Mean ± standard deviation over the three training seeds. Ranked by **validation** macro-F1, which is what the rule uses.

| Model | Params (M) | CPU ms / image | **Val macro-F1** | Val recall 3rd | Test acc. | Test macro-F1 | Test recall 1st | Test recall 2nd | Test recall 3rd | Best epochs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| CLIP ViT-B/32 image encoder | 87.9 | 40.8 | **0.757 ± 0.007** | 0.778 | 0.760 ± 0.023 | 0.759 ± 0.014 | 0.792 | 0.667 | 0.838 | 6, 7, 4 |
| **DINOv2 ViT-S/14** (selected) | **21.6** | **33.4** | **0.756 ± 0.010** | 0.692 | 0.715 ± 0.048 | 0.715 ± 0.045 | 0.754 | 0.678 | 0.701 | 6, 13, 3 |
| BiomedCLIP image encoder | 86.2 | 77.9 | 0.756 ± 0.011 | 0.769 | 0.703 ± 0.022 | 0.702 ± 0.015 | 0.749 | 0.591 | 0.786 | 5, 5, 5 |
| ConvNeXt-Tiny | 27.8 | 31.9 | 0.745 ± 0.004 | 0.761 | 0.780 ± 0.025 | 0.784 ± 0.020 | 0.763 | 0.737 | 0.872 | 6, 3, 3 |
| MobileNetV3-Large | 4.2 | 13.7 | 0.708 ± 0.019 | 0.573 | 0.756 ± 0.007 | 0.756 ± 0.010 | 0.807 | 0.696 | 0.752 | 10, 11, 4 |
| EfficientNet-B0 | 4.0 | 20.1 | 0.706 ± 0.013 | 0.709 | 0.788 ± 0.018 | 0.786 ± 0.016 | 0.850 | 0.655 | 0.872 | 7, 3, 7 |
| ResNet-18 | 11.2 | 16.4 | 0.679 ± 0.011 | 0.761 | 0.737 ± 0.039 | 0.727 ± 0.042 | 0.850 | 0.614 | 0.718 | 15, 8, 9 |

Frozen features on the same split (one run each, head chosen on validation; full table in `runs/benchmark/embeddings_dedup/`):

| Frozen backbone + head | Val macro-F1 | Test macro-F1 | 95% CI (acc.) | Test recall 3rd |
|---|---:|---:|---|---:|
| CLIP ViT-B/32 + SVM (selected on val) | 0.780 | 0.723 | 0.65–0.78 | 0.795 |
| DINOv2-S + logreg (best test row) | 0.698 | 0.736 | 0.66–0.79 | 0.846 |
| EfficientNet-B0 + logreg | 0.646 | 0.729 | 0.66–0.79 | 0.769 |
| ConvNeXt-Tiny + SVM | 0.706 | 0.670 | 0.59–0.73 | 0.923 |
| CLIP zero-shot | – | 0.431 | 0.41–0.56 | 0.154 |
| BiomedCLIP zero-shot | – | 0.488 | 0.46–0.61 | 0.333 |

## Step 4: the decision

Rule (issue #50, fixed before running): highest mean validation macro-F1; models whose mean is within the larger of the two seed standard deviations of the leader count as tied; among tied models, take the smallest, then the fastest.

- Validation leader: **CLIP ViT-B/32** (0.757 ± 0.007).
- Tied with it: **DINOv2-S** (0.756 ± 0.010) and **BiomedCLIP** (0.756 ± 0.011). ConvNeXt-Tiny (0.745 ± 0.004) is 0.012 behind, outside the band.
- Smallest tied model: **DINOv2 ViT-S/14, 21.6M parameters, 33 ms per image on 4 CPU threads.**

**Pipeline classifier: fine-tuned DINOv2 ViT-S/14.**

Confirmed by the team on 1 December 2026, before any gold-set scoring: the rule stays as written (validation macro-F1, not third-degree recall), so DINOv2-S is the classifier carried into the pipeline. EfficientNet-B0 remains the documented alternative if the rule is ever changed, and any such change must be made before the gold set is scored.

## What the numbers say

- **Fine-tuning beats frozen features on this split** for five of the seven families; for DINOv2-S and BiomedCLIP the two are level (best frozen head 0.736 vs fine-tuned 0.715 ± 0.045; 0.697 vs 0.702 ± 0.015). Overall: fine-tuned test macro-F1 0.70–0.79, frozen 0.66–0.74. Zero-shot is still near or below chance.
- **Validation and test disagree on the order again.** On test, EfficientNet-B0 (0.786) and ConvNeXt-Tiny (0.784) are best, and the selected DINOv2-S is fifth (0.715 ± 0.045, with the largest seed spread). The test numbers are reported, not used: choosing on them is exactly what makes a reported score optimistic. With 165 images in each of validation and test, a macro-F1 difference of 0.03–0.05 is within sampling noise, and three seeds do not capture that noise.
- **The rule's choice holds if the tie band is widened.** Counting everything within 0.035 of the leader on validation (roughly the sampling noise of 165 images) adds ConvNeXt-Tiny to the tie; DINOv2-S is still the smallest tied model.
- **Third-degree recall is the safety number.** On test, EfficientNet-B0 and ConvNeXt-Tiny reach 0.872 (34 of 39), CLIP 0.838, DINOv2-S 0.701. On validation, DINOv2-S is lower than the other tied models too (0.692). If missed deep burns are weighted above macro-F1, EfficientNet-B0 is the strongest alternative: 4M parameters, 20 ms on CPU. That is a change of rule, and it should be decided before the gold-set evaluation, not after it. *Update: over two more splits ([extra experiments](extra_experiments.md)), EfficientNet-B0 falls to last on test. ConvNeXt-Tiny (mean test macro-F1 0.771) and CLIP (mean third-degree recall 0.818) are the stronger alternatives. DINOv2-S has the lowest third-degree recall on all three splits.*
- **Models peak early** (best epochs mostly 3–7 of up to 20). With 784 training images, they overfit soon after.
- **Second degree is still the hardest class** (test recall 0.59–0.74), consistent with label noise between neighbouring degrees.
- **The jump from the old ResNet-18 number (0.616) to 0.727 is not one cause.** Both the data (duplicates and conflicting labels removed) and the recipe (augmentation, cosine schedule) changed. The old recipe was not rerun on the new split. *Update: it has been since ([extra experiments](extra_experiments.md)). The old recipe scores 0.739 on the cleaned split, so the gain came from the data cleaning.*

## Limitations

- Web folder labels, including some non-burn photos in "1st degree". No clinician review yet.
- 165 validation and 165 test images. Three seeds measure training randomness, not split randomness.
- One split seed; no cross-validation over splits.
- CPU latency measured on the GPU machine's CPU, not on a laptop or phone.
- No external test set: the 50-image gold set has no `degree` labels yet. That set, once labelled, is the real check of this choice.
