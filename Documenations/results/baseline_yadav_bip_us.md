# Yadav-style SVM on BIP_US (graft vs non-graft)

A Python reimplementation of the classical baseline in Yadav et al. (2019), *IEEE JTEHM*, [doi:10.1109/JTEHM.2019.2923628](https://doi.org/10.1109/JTEHM.2019.2923628). It is a separate experiment from the last-databurn degree classifier: different images, different labels, different task.

The labels are the BIP_US clinical depth labels from the database `README.pdf`, collapsed the way the paper does: superficial dermal is **non-graft**, deep dermal and full thickness are **graft**. This is not a clinical validation.

| Item | Value |
|---|---|
| Dataset | BIP_US (Univ. of Seville / Virgen del Rocío Hospital) |
| Config | `pipeline/configs/baseline_yadav_bip_us.yaml` |
| Command | `python pipeline/baselines/yadav_bip_us_svm.py --config pipeline/configs/baseline_yadav_bip_us.yaml` |
| Task | graft vs non-graft (binary) |
| Split | Official: 20 training images (`.bmp`, photos 1–20), 74 test images (`.jpg`, photos 21–94) |
| Train counts | non-graft 9, graft 11 (superficial 9, deep dermal 5, full thickness 6) |
| Test counts | non-graft 33, graft 41 (superficial 33, deep dermal 27, full thickness 14) |
| Preprocessing | Resize to 128×128, RGB → CIELAB |
| Features | 16 colour features (L\*, a\*, b\* mean and variance; circular hue mean and spread; chroma mean and variance; skewness and kurtosis of L\*, a\*, b\*) and 324 HoG features on L\* |
| Classifier | scikit-learn `StandardScaler` + `SVC` |
| Hyperparameters | Chosen by 5-fold × 10 repeated stratified CV on the 20 training images only |
| Seed | 42; two runs gave identical predictions |
| Where it ran | CPU, a few seconds |

## Test results (74 images, scored once per feature set)

`color+hog` is the paper's feature set and was fixed as the primary result in the config before the run. The other two rows are an ablation.

| Feature set | Dims | Selected SVM | CV acc. (train) | Train acc. | **Test acc.** | 95% CI | Macro-F1 | Sensitivity (graft) | Specificity |
|---|---:|---|---:|---:|---:|---|---:|---:|---:|
| **color+hog** (paper's set, primary) | 340 | linear, C=0.1 | 0.630 | 1.000 | **0.622** (46/74) | 0.508–0.724 | 0.577 | 0.854 | 0.333 |
| color only | 16 | RBF, C=10, γ=0.1 | **0.945** | 1.000 | **0.784** (58/74) | 0.677–0.862 | 0.778 | 0.854 | 0.697 |
| HoG only | 324 | linear, C=0.01 | 0.520 | 1.000 | 0.554 (41/74) | 0.441–0.662 | 0.515 | 0.756 | 0.303 |
| Majority class (always graft) | – | – | – | – | 0.554 (41/74) | – | – | 1.000 | 0.000 |
| *Yadav et al. 2019 (reported)* | – | not stated | – | 0.98 | *0.8243* (61/74) | – | – | – | – |
| *MDS, prior work (as quoted by Yadav)* | – | – | – | – | *0.7973* | – | – | – | – |

Confusion matrices, rows are the README label:

| color+hog | pred non-graft | pred graft |
|---|---:|---:|
| non-graft | 11 | 22 |
| graft | 6 | 35 |

| color only | pred non-graft | pred graft |
|---|---:|---:|
| non-graft | 23 | 10 |
| graft | 6 | 35 |

Errors by depth:

| Depth (n) | Wrong, color+hog | Wrong, color only |
|---|---:|---:|
| Superficial dermal (33) | 22 | 10 |
| Deep dermal (27) | 6 | 4 |
| Full thickness (14) | 0 | 2 |

## What the numbers say

- **The paper's full feature set did not reproduce its accuracy here.** 62.2% against the reported 82.43%, and the 95% interval (51–72%) overlaps the 55.4% majority baseline.
- **The colour features carry the signal.** Colour alone reaches 78.4% (interval 68–86%), which overlaps both the paper's 82.43% and the MDS 79.73%. This fits the paper's own remark that a\* variance is the most useful feature.
- **Our HoG hurts.** 324 HoG dimensions outnumber 16 colour dimensions and drown them out. With 20 training images, the SVM fits the training set perfectly with every feature set (train accuracy 1.0) and the HoG-heavy sets do not generalise. HoG alone is no better than always answering "graft".
- **Picking the feature set without the test data also chooses colour.** Cross-validation on the training images alone ranks colour (0.945) far above colour+HoG (0.630). Selected that way, the result is 78.4%. Both numbers are reported; neither was tuned on the test set.
- **The model leans towards "graft".** Most errors are superficial burns called graft. Clinically that is the safer error, but specificity is low.

## Deviations from the paper

The paper (MATLAB R2016a) does not give these details, so each is our choice:

| Paper says | We used |
|---|---|
| "resized" | 128×128, aspect ratio not kept |
| HoG | 9 orientations, 32-pixel cells, 2×2 blocks, L2-Hys, on L\* only (324 values) |
| Hue, Chroma | Circular mean and spread of hue, mean and variance of chroma |
| Kurtosis, Skewness | Per L\*, a\*, b\* channel |
| Feature combination | Concatenation then standardisation |
| SVM kernel, C, γ | Grid search on the training images (linear and RBF) |
| No burn segmentation described | Whole image |

The most likely reason for the gap is the HoG configuration and how it is weighted against colour. The follow-up below tests that.

## Follow-up: HoG size chosen by training cross-validation

Four HoG settings, each concatenated with the 16 colour features, were ranked by repeated CV on the 20 training images. The test set was not used for the choice. Only the winner was scored on test, once. Selection rule (in the config before the run): highest CV accuracy, ties to fewer dimensions.

| HoG variant (on 128×128 L\*) | Dims with colour | CV acc. on train (sd) | Selected SVM |
|---|---:|---:|---|
| One global orientation histogram (9) | 25 | 0.860 (0.143) | linear, C=0.1 |
| **2×2 cells, 64 px (36)** | **52** | **0.875** (0.152) | linear, C=0.1 |
| 4×4 cells, 32 px, no overlap (144) | 160 | 0.655 (0.217) | linear, C=0.1 |
| 4×4 cells, 2×2 blocks (324), the primary run | 340 | 0.630 (0.189) | linear, C=0.1 |

Test result for the selected variant, colour + 2×2-cell HoG:

| | Value |
|---|---|
| **Test accuracy** | **0.8243 (61/74)**, 95% CI 0.722–0.894 |
| Macro-F1 | 0.824 |
| Sensitivity (graft) | 0.805 (33/41) |
| Specificity (non-graft) | 0.848 (28/33) |
| Train accuracy | 1.000 |

| | pred non-graft | pred graft |
|---|---:|---:|
| non-graft | 28 | 5 |
| graft | 8 | 33 |

Errors by depth: superficial dermal 5 of 33, deep dermal 4 of 27, full thickness 4 of 14.

What this shows:

- **The paper's reported accuracy is reproduced** (61/74, the same count) once HoG is a short summary rather than a 324-value vector. The setting was chosen without the test set.
- **The gap in the primary run came from HoG dimensionality, not from the method.** CV accuracy falls as HoG grows (0.86–0.875 at 25–52 dims, 0.63–0.66 at 160–340 dims), and the test results follow the same order.
- **Errors are more balanced than colour-only.** Specificity rises from 0.70 to 0.85; sensitivity drops from 0.85 to 0.80. Four full-thickness burns are now called non-graft, which is the more dangerous error and should be stated in the viva.
- **Treat the exact match with care.** The CV standard deviations are about 0.15 and the test interval spans 72–89%, so matching 61/74 exactly is partly luck. The claim is "consistent with the paper", not "identical method".
- **The primary result stays 62.2%.** It was fixed before the run with the first HoG guess. This follow-up is a second, separately declared experiment, and both numbers are reported.

## Limitations

- 20 training images. One test image is 1.35 percentage points, and the intervals above are wide.
- Training images are `.bmp` and test images are small `.jpg` files (3–78 KB), so compression differs between the splits.
- Binary graft decision only. It does not estimate degree, area, or location.
- A Python reimplementation, not the authors' code.
- Labels come from one hospital's database. Not a clinical validation.

## Next to last-databurn

These are different tasks. Do not quote them as one headline number.

| Experiment | Data | Task | Test images | Test accuracy | Macro-F1 |
|---|---|---|---:|---:|---:|
| ResNet-18 ([note](classify_last_databurn.md)) | Kaggle last-databurn, folder labels | first / second / third degree | 182 | 0.632 | 0.616 |
| Yadav-style SVM, paper's features (this note) | BIP_US, clinical labels | graft vs non-graft | 74 | 0.622 | 0.577 |
| Yadav-style SVM, colour only (this note) | BIP_US, clinical labels | graft vs non-graft | 74 | 0.784 | 0.778 |
| Yadav-style SVM, colour + 2×2 HoG, chosen by training CV (this note) | BIP_US, clinical labels | graft vs non-graft | 74 | 0.824 | 0.824 |
