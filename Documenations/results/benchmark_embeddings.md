# Frozen-embedding benchmark (issue #49)

Five pretrained backbones are used as fixed feature extractors. A logistic-regression or SVM head is trained on top, and the two CLIP-family models are also tried zero-shot from text prompts. Nothing in the backbones is fine-tuned.

| Item | Value |
|---|---|
| Config | `pipeline/configs/benchmark_embeddings.yaml` |
| Command | `python pipeline/baselines/embed_benchmark.py --config pipeline/configs/benchmark_embeddings.yaml` |
| Where it ran | GIKI RTX A2000 12 GB, PyTorch 2.11 + CUDA 12.8, about 4 minutes including weight downloads |
| Preprocessing | Full-frame resize to 224×224 (no crop), each backbone's own normalisation, L2-normalised embeddings, then standardised |
| Heads | Logistic regression (C grid) and SVM (linear and RBF grid), class-balanced |
| Zero-shot | Mean text embedding of 2–3 prompts per class, written into the config before any scoring |
| Seed | 42. A rerun from cached embeddings gave identical predictions |

**Correction (CLIP ViT-B/32).** The first run loaded the OpenAI CLIP weights into open_clip's `ViT-B-32` config, which uses GELU, while those weights were trained with QuickGELU (open_clip printed a warning). The CLIP rows below are from a rerun with `ViT-B-32-quickgelu`; the other backbones were not affected and their numbers are unchanged. Before the fix, the CLIP + SVM row on last-databurn read test macro-F1 0.625 with third-degree recall 0.881; those figures are withdrawn.

## Selection rule (fixed in the config before the run)

- **BIP_US:** head and hyperparameters chosen by 5-fold × 10 repeated CV accuracy on the 20 training images.
- **last-databurn:** chosen by macro-F1 on the validation split (182 images).
- The model a rule picks is the result. The test columns below are shown for every model so the spread is visible, but **ranking by test score is not how a model is chosen**.

## Benchmark A: BIP_US, graft vs non-graft (20 train / 74 test)

| Backbone | Head | Params (M) | CV acc. on train | Test acc. | 95% CI | Macro-F1 | Graft recall | Non-graft recall |
|---|---|---:|---:|---:|---|---:|---:|---:|
| EfficientNet-B0 | SVM | 4.0 | 0.890 | 0.811 | 0.71–0.88 | 0.806 | 0.878 | 0.727 |
| EfficientNet-B0 | logreg | 4.0 | 0.900 | 0.797 | 0.69–0.87 | 0.791 | 0.878 | 0.697 |
| CLIP ViT-B/32 | logreg | 151.3 | 0.790 | 0.784 | 0.68–0.86 | 0.780 | 0.829 | 0.727 |
| CLIP ViT-B/32 | SVM | 151.3 | 0.770 | 0.784 | 0.68–0.86 | 0.780 | 0.829 | 0.727 |
| DINOv2 ViT-S/14 | logreg | 21.6 | 0.880 | 0.757 | 0.65–0.84 | 0.750 | 0.829 | 0.667 |
| DINOv2 ViT-S/14 | SVM | 21.6 | 0.890 | 0.757 | 0.65–0.84 | 0.750 | 0.829 | 0.667 |
| ResNet-18 | logreg | 11.2 | 0.870 | 0.743 | 0.63–0.83 | 0.742 | 0.732 | 0.758 |
| ResNet-18 | SVM | 11.2 | 0.800 | 0.743 | 0.63–0.83 | 0.735 | 0.829 | 0.636 |
| BiomedCLIP | logreg | 195.9 | 0.975 | 0.689 | 0.58–0.78 | 0.689 | 0.610 | 0.788 |
| **BiomedCLIP** | **SVM** (selected by rule) | 195.9 | **0.995** | **0.676** | 0.56–0.77 | 0.676 | 0.610 | 0.758 |
| BiomedCLIP | zero-shot | 195.9 | – | 0.568 | 0.45–0.67 | 0.507 | 0.829 | 0.242 |
| CLIP ViT-B/32 | zero-shot | 151.3 | – | 0.527 | 0.41–0.64 | 0.494 | 0.244 | 0.879 |
| *Yadav SVM, colour + 2×2 HoG ([#47](baseline_yadav_bip_us.md))* | | | 0.875 | *0.824* | 0.72–0.89 | 0.824 | 0.805 | 0.848 |
| *Majority class (always graft)* | | | | *0.554* | | | 1.000 | 0.000 |

What this says:

- **No frozen embedding beats the reproduced hand-crafted SVM on BIP_US.** The best test rows (EfficientNet-B0 + SVM 0.811, CLIP 0.784) are level with the Yadav SVM (0.824), and the selection rule did not pick either.
- **Training CV on 20 images is not a reliable judge.** BiomedCLIP scored 0.995 in CV and was selected, then reached only 0.676 on test, the lowest of the trained heads. With 9 and 11 images per class this cannot be checked further.
- **Zero-shot prompting is at or below chance** (0.527–0.568, majority class 0.554). A VLM does not know the graft decision from text descriptions alone.

## Benchmark B: last-databurn, first / second / third degree (855 train / 182 val / 182 test)

Same frozen 70/15/15 split (seed 42, exact duplicates removed) as the fine-tuned ResNet-18 run. Labels are Kaggle folder names, not a clinician review.

| Backbone | Head | Val macro-F1 | Test acc. | 95% CI | Test macro-F1 | Recall 1st | Recall 2nd | Recall 3rd |
|---|---|---:|---:|---|---:|---:|---:|---:|
| **CLIP ViT-B/32** | **SVM** (selected by rule) | **0.704** | 0.670 | 0.60–0.73 | **0.657** | 0.776 | 0.531 | 0.690 |
| CLIP ViT-B/32 | logreg | 0.703 | 0.659 | 0.59–0.72 | 0.651 | 0.750 | 0.484 | 0.762 |
| BiomedCLIP | SVM | 0.690 | 0.670 | 0.60–0.73 | 0.665 | 0.750 | 0.531 | 0.738 |
| BiomedCLIP | logreg | 0.674 | 0.676 | 0.60–0.74 | 0.670 | 0.750 | 0.547 | 0.738 |
| DINOv2 ViT-S/14 | logreg | 0.659 | 0.643 | 0.57–0.71 | 0.639 | 0.632 | 0.656 | 0.643 |
| DINOv2 ViT-S/14 | SVM | 0.659 | 0.698 | 0.63–0.76 | 0.689 | 0.763 | 0.688 | 0.595 |
| ResNet-18 | SVM | 0.657 | 0.626 | 0.55–0.69 | 0.619 | 0.711 | 0.547 | 0.595 |
| EfficientNet-B0 | SVM | 0.654 | 0.648 | 0.58–0.71 | 0.642 | 0.737 | 0.531 | 0.667 |
| ResNet-18 | logreg | 0.640 | 0.637 | 0.57–0.70 | 0.631 | 0.711 | 0.516 | 0.690 |
| EfficientNet-B0 | logreg | 0.622 | 0.626 | 0.55–0.69 | 0.618 | 0.711 | 0.484 | 0.690 |
| CLIP ViT-B/32 | zero-shot | – | 0.566 | 0.49–0.64 | 0.517 | 0.684 | 0.656 | 0.214 |
| BiomedCLIP | zero-shot | – | 0.528 | 0.46–0.60 | 0.472 | 0.750 | 0.469 | 0.214 |
| *ResNet-18 fine-tuned ([note](classify_last_databurn.md))* | | – | *0.632* | | *0.616* | 0.737 | 0.406 | 0.786 |

What this says:

- **Every trained head lands between 0.62 and 0.69 test macro-F1, with overlapping intervals.** The two best test rows are not significantly different (exact McNemar, p = 0.62). With 182 test images, the frozen backbones cannot be told apart.
- **The rule-selected model (CLIP + SVM, test macro-F1 0.657) is slightly above the fine-tuned ResNet-18 (0.616)** but inside the same interval. Its third-degree recall (0.690) is lower than the fine-tuned ResNet-18's (0.786).
- **Validation and test disagree on the order.** CLIP is first on validation, DINOv2 + SVM first on test. That disagreement is itself evidence that the differences are noise at this data size.
- **Second degree stays the weak class for every model** (0.48–0.69 recall), as in the fine-tuned run. This points at the labels and the class definition, not only the model.
- **Zero-shot fails on third degree** (0.214 recall for both).

## Cost

| Backbone | Params (M) | GPU seconds per image (A2000, batch 32, includes image loading) |
|---|---:|---:|
| EfficientNet-B0 | 4.0 | 0.0035 |
| ResNet-18 | 11.2 | 0.0030 |
| DINOv2 ViT-S/14 | 21.6 | 0.0061 |
| CLIP ViT-B/32 (image + text towers) | 151.3 | 0.0047 |
| BiomedCLIP (image + text towers) | 195.9 | 0.0118 |

CPU timing for the API is part of issue #50.

## Recommendation for issue #50

- Carry **CLIP ViT-B/32 + SVM** forward as the frozen-feature entry, because the validation rule picked it. Name DINOv2-S and BiomedCLIP as statistically tied alternatives, not as better models.
- **Do not use a zero-shot VLM as the classifier.** Keep the generative VLM in the reporting module.
- **Fix the data before reading small differences.** No frozen model separates second from third degree reliably on folder labels. The near-duplicate cleanup in #50 and the clinician-reviewed gold set will move these numbers more than a backbone choice.

## Limitations

- BIP_US: 20 training images; one test image is 1.35 points. CV selection was unreliable here.
- last-databurn: web folder labels, exact-byte deduplication only (near-duplicates may leak across splits, see #50).
- Frozen features only. Fine-tuning may change the order.
- No external test set yet: the 50-image gold set has no `degree` labels filled in, and BIP_US uses a different label scheme.
