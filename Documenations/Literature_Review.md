# Literature Review

**Project:** AI-Based Burn Severity Assessment and Recovery Monitoring System  
**Programme:** BS Computer Engineering, FCSE, GIKI  
**Students:** Abdur Rehman (2023054), Mustafa Avais (2023564)  
**Supervisors:** Dr. Asad Mehmood; Dr. Hanif  

*This review summarises prior work on image-based burn assessment. Reported accuracies are taken only from the cited papers; figures are not invented or extrapolated.*

---

## 1. Introduction

Burn injuries remain a major clinical and public-health burden. Severity depends on interacting factors—**depth** (epidermis only, into dermis, or full thickness), **extent** (often expressed as percentage of total body surface area, TBSA), **anatomical location**, and **progression over time**. Early decisions such as whether a wound needs grafting, and later decisions about dressing changes or referral, rely heavily on how the wound looks and how it changes between visits.

In practice, assessment is still dominated by **visual inspection** and clinical experience. That standard is clinically important, but it is also subjective: non-specialists are less consistent than burn experts, lighting and camera conditions change appearance, early depth can be uncertain, and follow-up photographs are rarely compared in a quantitative way. Specialist tools such as laser Doppler imaging can aid depth assessment, yet they are expensive and uncommon in many first-contact and resource-constrained settings.

Computer vision and machine learning have therefore been explored as ways to support more consistent, image-based documentation. Published systems typically address **one** task—binary graft decision, degree classification, area segmentation, or (rarely) healing tracking. An integrated prototype that combines classification, segmentation, severity estimation, longitudinal recovery monitoring, and structured reporting remains an open practical challenge. That integration gap is the focus of this Final Year Project (FYP).

---

## 2. Clinical context of burn assessment

Clinically, burns are commonly discussed in terms of superficial / partial-thickness / full-thickness injury (sometimes labelled first, second, and third degree). Superficial injuries often heal with conservative care; deeper injuries may require excision and grafting. Area estimates (rule of nines, Lund–Browder charts, and related TBSA methods) influence fluid resuscitation and referral thresholds. Location matters: burns of the face, hands, joints, perineum, or airway-adjacent regions change management even at comparable depth.

Two implications matter for image-based AI:

1. **Label definitions are not interchangeable.** A paper that predicts “needs graft” is solving a different task from one that predicts three depth classes or “needs surgery.” Results cannot be compared as if they were the same metric.
2. **A single photograph is incomplete.** Depth may declare itself over days, and healing itself is clinical evidence. Systems that only classify a one-off image omit an important part of real care: visit-to-visit change.

These points frame how the literature below should be read: each study is successful within its task and dataset, but each also leaves parts of the clinical workflow unaddressed.

---

## 3. Classical machine learning for burn image diagnosis

Before deep convolutional networks became dominant, researchers used handcrafted colour and texture features with classical classifiers.

**Yadav et al. (2019)** developed an SVM-based system for graft versus non-graft decisions on the BIP_US burn image database [1]. After preprocessing and feature extraction, they reported **82.43%** accuracy on **74** test images, higher than a prior multidimensional scaling (MDS) baseline of 79.73% on the same setting. The work is important historically: it showed that colour-derived features can support a clinically meaningful binary decision, and BIP_US remains a small but useful clinical reference set.

**Limitations relative to this FYP.** The task is binary (graft / non-graft), not multi-degree classification; the test set is small; there is no burn localisation / segmentation and no longitudinal follow-up. Accuracy on BIP_US does not transfer automatically to smartphone photographs with diverse skin tones and uncontrolled lighting.

---

## 4. Deep learning for burn depth and severity classification

### 4.1 CNN depth prediction on specialised imaging

**Cirillo et al. (2019)** applied transfer learning with VGG-16, GoogLeNet, ResNet-50, and ResNet-101 to colour images from a **TiVi** camera for time-independent burn-depth prediction [2]. Labels reflected eventual healing outcomes rather than only early visual impression. ResNet-101 achieved the best **10-fold** average accuracy of **81.66%** (range 72.06–88.06%); average per-class accuracy, sensitivity, and specificity across four depth-related categories were reported as 90.54%, 74.35%, and 94.25%, respectively.

**Limitations.** The imaging modality is specialised, not ordinary smartphone RGB; the study focuses on classification without segmentation or recovery monitoring; dataset scale remains modest relative to general computer-vision benchmarks. The result supports CNN feasibility for depth-related prediction, not a ready clinical product.

### 4.2 Body-part-aware severity assessment

**Chauhan and Goyal (2020)** proposed **BPBSAM** (Body Part-Specific Burn Severity Assessment Model) [3]. Noting that skin thickness and burn impact vary by body region, they first identify the body part (face, hand, back, inner forearm) with a CNN—augmenting scarce burn images with larger non-burn body-part datasets—then apply body-part-specific SVMs on CNN features to estimate severity (severe / moderate / low). On their BI test set they reported accuracy **84.85%** and F1 **77.8%**; on UBI, accuracy **91.53%** and F1 **87.2%**. Body-part classification itself reached roughly 93% average accuracy in their experiments, and BPBSAM outperformed a generic (non-body-part-specific) baseline under several CNN pipelines.

**Limitations.** Labels and images partly reflect constrained or mixed collection conditions (including web-sourced material in related work from the same line of research); the pipeline does not provide pixel-level burn masks or longitudinal tracking. Severity here is a discrete clinical-style label, not a continuous area-plus-depth score derived from a segmented wound.

**Takeaway for this FYP.** Transfer-learning CNNs (ResNet / EfficientNet families) are a justified starting point for burn-type / degree classification, but published numbers must always be tied to the exact label definition and camera setting used.

---

## 5. Segmentation of burn area and multi-depth regions

Severity is incomplete without knowing **where** the burn is and approximately **how large** it is. Segmentation networks address localisation at pixel level and can support TBSA-style area proxies when combined with body-context cues.

### 5.1 End-to-end area and depth segmentation

**Liu et al. (2021)** built a labelled clinical dataset (expanded to 1,200 images from hospital photographs) and trained encoder–decoder segmentation networks for (i) burn versus non-burn and (ii) multi-depth regions (superficial partial thickness, deep partial thickness, full thickness, undebrided, background) [4]. Best reported intersection-over-union (IoU) was **0.8467** for binary burn / non-burn segmentation and average IoU **0.5144** for multi-depth segmentation. The framework also discusses extending outputs toward TBSA-related area calculation.

**Limitations.** Data are single-centre; multi-depth IoU is substantially harder than binary masks; there is no recovery-monitoring module. Pixel labels require expert effort and remain a bottleneck for reproducible training elsewhere.

### 5.2 Wound identification and surgery-need classification

**Boissin et al. (2023)** trained two deep-learning algorithms on annotated acute burn images (1,105 burn and 536 background images), focusing on burns within roughly the first 48 hours [5]. A wound-identifier model detected on average **87.2%** of wound area correctly on the held-out test set; a surgery-need classifier achieved AUC **0.885**. Performance differed by Fitzpatrick skin type: the identifier tended to do better on darker skin types, while the classifier tended to do better on lighter skin types—underscoring demographic and imaging diversity as first-order design issues.

**Limitations.** Scope is acute assessment, not healing follow-up; surgery-need is again a different label from three-class degree; authors themselves call for larger, more variable datasets and finer depth segmentation before point-of-care use.

**Takeaway for this FYP.** U-Net-style / encoder–decoder segmentation is the natural companion to classification: masks support area proxies and make severity estimates more interpretable than whole-image scores alone. Skin-tone and acquisition diversity must be treated as evaluation dimensions, not afterthoughts.

---

## 6. Longitudinal recovery and healing monitoring

Most public burn datasets are **cross-sectional**: one image (or patch) per wound episode. Clinical care is not. A smaller body of work studies whether computer vision can track the **same** wound over time.

**Ethier et al. (2024)** presented the **SATA** (Skin Abnormality Tracking Algorithm) pipeline [6]. An EfficientNetB7-based CNN classifies superficial versus deep partial-thickness burns; a Boundary Attention Mapper (**BAM**), built from network activation / Grad-CAM-style maps with contour filtering, segments the wound for size and colour analysis (including fiducial-based measurement). In a proof-of-concept on a single patient tracked for six clinical weeks plus two weeks of remote home monitoring, automated area measurements correlated with clinician reference measurements at Pearson **r = 0.87**.

**Limitations.** Evidence is essentially a single-case longitudinal prototype, not a multi-patient trial; it is not an end-to-end clinical reporting workflow; further validation on larger cohorts is required. Public datasets used in many classification papers cannot simply be reused to claim recovery-monitoring accuracy, because they lack paired same-wound sequences.

**Takeaway for this FYP.** Longitudinal comparison (mask area change, appearance / colour change) is technically feasible and clinically motivated, but it is data-constrained. Any recovery module in this project must be evaluated only on paired visits (real or carefully constructed), never on unrelated single-shot images.

---

## 7. Structured reporting and vision–language models

Burn-imaging papers reviewed above output classes, masks, or area trends. Documentation in care, however, is textual: structured notes that a human can review. In broader medical AI, vision–language models (VLMs) and BLIP-family architectures have been explored mainly for **radiology** captioning and report generation, where paired image–text corpora exist. Burn-specific VLM reporting with validated clinical text remains sparse compared with classification and segmentation research.

For this FYP, a VLM is therefore treated as a **reporting layer**: structured fields (degree estimate, mask-derived area proxy, severity summary, recovery trend if available) are drafted into clinical-style text for human review—not as an autonomous diagnosis. Fluency of generated text must not be confused with clinical correctness.

---

## 8. Comparative summary of key studies

| Study | Year | Main task | Data / setting (high level) | Headline result (as reported) | Gap vs this FYP |
|---|---|---|---|---|---|
| Yadav et al. [1] | 2019 | Graft vs non-graft (SVM) | BIP_US; 74 test images | Acc. **82.43%** | Binary only; no localisation or follow-up |
| Cirillo et al. [2] | 2019 | Depth classes (CNN) | TiVi camera patches | ResNet-101 10-fold avg. **81.66%** | Specialised camera; classification only |
| Chauhan & Goyal [3] | 2020 | Body-part-specific severity | BI / UBI labelled sets | BI **84.85%** / F1 **77.8%**; UBI **91.53%** / F1 **87.2%** | Limited labels; no segmentation or tracking |
| Liu et al. [4] | 2021 | Area + multi-depth segmentation | Single-centre clinical photos | IoU **0.8467** (binary), **0.5144** (multi-depth) | No recovery tracking; modest multi-depth IoU |
| Boissin et al. [5] | 2023 | Wound area + surgery need | Acute burns ≤ ~48 h | **87.2%** area detected; AUC **0.885** | Acute only; no recovery monitoring |
| Ethier et al. [6] | 2024 | Healing tracking (SATA) | Single-patient PoC; EfficientNetB7 + BAM | Area correlation **r = 0.87** | Single-case; not integrated reporting workflow |

Across these works, recurring limitations include small or single-centre datasets, limited skin-tone diversity, specialised or controlled cameras, expert labelling cost, classification *or* segmentation rather than both plus follow-up, and little external clinical validation.

---

## 9. Research gap and positioning of this FYP

Existing literature establishes that:

- classical ML and CNNs can support burn-related decisions from images;
- segmentation networks can outline burns and, with more difficulty, depth subclasses;
- early prototypes can track wound area over time for an individual patient.

What remains weakly covered as a **practical system** is the combination of:

1. burn type / degree classification,  
2. localisation / segmentation,  
3. severity estimation grounded in the segmented region (depth-related class + area-related measures),  
4. longitudinal recovery comparison across sequential images of the same wound, and  
5. structured, human-reviewed reporting (including a VLM draft summary).

**Primary contribution of this FYP (intended):** engineering integration of that workflow as a modular research prototype—not a claim of inventing every underlying model, and not a claim of clinical validation or improved patient outcomes. The system is decision-support software with a clinician in the loop.

Local design constraints (dataset quality, skin-tone diversity, smartphone-style capture, and ethics around medical images) are part of the problem definition, not optional extras.

---

## 10. Implications for technical design

Guided by the literature above, the project’s working technical families are:

| Layer | Direction supported by prior work | Role in this FYP |
|---|---|---|
| Classification | CNN / transfer learning (ResNet, EfficientNet, or similar) [2], [3], [6] | Burn type / degree |
| Segmentation | Encoder–decoder / mask pipelines [4], [5], [6] | Burn mask + area proxy |
| Severity | Combine class with segmented-region statistics (avoid opaque whole-image-only scores) | Interpretable-enough prototype metric |
| Recovery | Visit-to-visit mask / appearance comparison [6] | Trend documentation, not prognosis |
| Reporting | VLM + structured fields | Draft text for clinician review |

Evaluation must remain component-wise (accuracy / macro-F1; Dice / IoU; agreement with the project’s chosen severity definition; correlation of area trends on paired visits; qualitative report completeness), then pipeline-level. Claims will always name the dataset, the task, and the limitation in the same statement.

---

## 11. Conclusion

Image-based burn assessment has progressed from handcrafted SVM classifiers to CNN depth predictors, pixel-level segmentation frameworks, acute surgery-need models, and early longitudinal tracking prototypes. Each line of work is useful; none alone constitutes an integrated assessment-and-monitoring system suitable as a documented software prototype for resource-aware settings.

This FYP therefore positions itself in the **integration and recoverability gap**: classify, segment, score, monitor over time, and draft a structured report—explicitly as research assistance for human review, not as a medical device.

---

## References

[1] D. P. Yadav, A. Sharma, M. Singh, and A. Goyal, “Feature Extraction Based Machine Learning for Human Burn Diagnosis From Burn Images,” *IEEE Journal of Translational Engineering in Health and Medicine*, vol. 7, 2019, Art. no. 1800507. [doi:10.1109/JTEHM.2019.2923628](https://doi.org/10.1109/JTEHM.2019.2923628) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6605086/)

[2] M. D. Cirillo, R. Mirdell, F. Sjöberg, and T. D. Pham, “Time-Independent Prediction of Burn Depth Using Deep Convolutional Neural Networks,” *Journal of Burn Care & Research*, vol. 40, no. 6, pp. 857–863, 2019. [doi:10.1093/jbcr/irz103](https://doi.org/10.1093/jbcr/irz103)

[3] J. Chauhan and P. Goyal, “BPBSAM: Body part-specific burn severity assessment model,” *Burns*, vol. 46, no. 6, pp. 1407–1423, 2020. [doi:10.1016/j.burns.2020.03.007](https://doi.org/10.1016/j.burns.2020.03.007)

[4] H. Liu, K. Yue, S. Cheng, W. Li, and Z. Fu, “A Framework for Automatic Burn Image Segmentation and Burn Depth Diagnosis Using Deep Learning,” *Computational and Mathematical Methods in Medicine*, vol. 2021, Art. no. 5514224, 2021. [doi:10.1155/2021/5514224](https://doi.org/10.1155/2021/5514224) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8046560/)

[5] C. Boissin et al., “Development and evaluation of deep learning algorithms for assessment of acute burns and the need for surgery,” *Scientific Reports*, vol. 13, Art. no. 1794, 2023. [doi:10.1038/s41598-023-28164-4](https://doi.org/10.1038/s41598-023-28164-4) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9889389/)

[6] O. Ethier et al., “Using Computer Vision and Artificial Intelligence to Track the Healing of Severe Burns,” *Journal of Burn Care & Research*, vol. 45, no. 3, pp. 700–708, 2024. [doi:10.1093/jbcr/irad197](https://doi.org/10.1093/jbcr/irad197) · [preprint](https://www.medrxiv.org/content/10.1101/2022.12.15.22283475v1)

---

*Document status: Week 1 literature-review deliverable for the FYP roadmap. Align claims with `README.md` Section 7; do not add unverified accuracy numbers to slides or reports.*
