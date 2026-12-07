# Title Defence Question Bank

**Project:** AI-Based Burn Severity Assessment and Recovery Monitoring System  
**Students:** Abdur Rehman (2023054), Mustafa Avais (2023564)  
**Panel role:** Examiner-style questions from the slides, with model answers and an explicit gap inventory.

*How to use:* Practise out loud. Prefer the short **Answer** under pressure; use **If pressed** when the panel digs deeper. Never claim clinical validation or hospital deployment.

---

## Quick rules for the viva

1. Say **prototype / decision support / human-in-the-loop** — never “diagnosis” or “replaces the doctor.”
2. Tie every accuracy number to **paper + dataset + task** (degree ≠ graft/non-graft ≠ surgery-need).
3. Admit gaps honestly, then say what you will do in the 14-week plan.
4. Contribution = **integration** (classify + segment + score + monitor + report), not inventing every model.

---

# Part A — Problem, motivation, justification

### Q1. What exactly is the problem you are solving?

**Answer:**  
Burn severity is still assessed mainly by eye. That judgment depends on depth, area, location, and change over time, but it is subjective, inconsistent across practitioners, and poorly documented across visits—especially where specialist burn care is scarce. We propose a research prototype that assists with consistent image-based assessment and recovery monitoring, with a clinician still making decisions.

**If pressed:** Expert visual depth assessment is often cited around 60–80%; non-specialists are lower (~60% depth / ~51% size in cited clinical literature). Specialist tools like laser Doppler exist but are expensive and rare at first contact.

---

### Q2. Why is this a Computer Engineering problem, not only a medical one?

**Answer:**  
It requires systems engineering: data pipelines, modular CV models, APIs, storage of wound history, privacy, evaluation, and a usable interface—not a single notebook model. Clinical need defines the requirements; CE delivers a testable software system.

---

### Q3. Motivation vs justification — how do they differ on your slides?

**Answer:**  
**Motivation** = why anyone should care (hard assessment, limited specialists, subjectivity, need for longitudinal monitoring, AI opportunity).  
**Justification** = why *this FYP* is reasonable (clinical + technical relevance, research gap, local relevance, feasibility as a prototype).

---

### Q4. You mention Khyber Pakhtunkhwa / Pakistani settings. Is this a deployed solution for local hospitals?

**Answer:**  
No. Local relevance means we design for smartphone-style capture, skin-tone diversity, and workflow constraints as *research design problems*. Out of scope: real hospital go-live, EMR integration, and regulatory validation.

---

### Q5. If clinicians already assess burns by eye, why build AI?

**Answer:**  
Not to replace judgment—to support **consistency and documentation**: localisation (mask), severity grounded in the segmented region, visit-to-visit comparison, and a structured draft report for human review. Especially useful where non-specialists see patients first.

---

# Part B — “Why this / why not that” (panel favourites)

### Q6. Why CNN / transfer learning (ResNet, EfficientNet) and not classical ML (SVM, handcrafted features)?

**Answer:**  
Classical ML (e.g. Yadav SVM on BIP_US, ~82% graft/non-graft) works on small controlled sets with engineered colour/texture features. Transfer-learning CNNs better capture hierarchical visual features for multi-class degree labelling on diverse photographs, and prior burn papers (Cirillo, Chauhan, Ethier) already justify that family. Classical ML remains a useful baseline; our primary path is CNN transfer learning because labels and images are more complex than BIP_US-style binary tasks.

**Why not only classical ML:** Harder to scale to localisation + multi-task pipeline; features are brittle under lighting/skin-tone shift.

---

### Q7. Why ResNet/EfficientNet and not Vision Transformers (ViT) or the newest foundation model?

**Answer:**  
For a 14-week undergrad prototype with **small medical datasets**, transfer CNNs are proven, lighter to train, and easier to reproduce. ViTs/foundation models often need more data or heavy compute. We freeze the stack in Week 2; if a stronger backbone is feasible after experiments, we can compare—but we will not chase novelty for its own sake.

---

### Q8. Why U-Net (encoder–decoder) for segmentation and not only Grad-CAM / attention maps?

**Answer:**  
U-Net-style models produce **explicit pixel masks**, which we need for area proxies and severity scoring on the burn region. Grad-CAM/BAM (as in Ethier’s SATA) can highlight regions but is less precise for measured area. Literature (Liu, Boissin) supports dedicated segmentation for burn area.

**Why not DeepLab only:** DeepLab is valid; slides mention U-Net *family* as the planned starting point—exact architecture is a Week 2/5 experiment, not a religion.

---

### Q9. Why classify *and* segment? Isn’t classification enough?

**Answer:**  
Classification answers “what type/degree?” but not “where?” or “how large?” Severity clinically needs depth **and** extent. Segmentation localises the wound and supports an area proxy so severity is not an opaque whole-image score.

**Why not detection-only (bounding boxes):** Boxes are coarser; masks better support area change over time.

---

### Q10. Why severity from segmented-region statistics, not a single end-to-end severity CNN?

**Answer:**  
Interpretability and engineering honesty: combine predicted class + mask-derived measures so clinicians can see *what* drove the score. A black-box whole-image severity number is harder to trust and harder to debug when lighting or background fools the model.

---

### Q11. Why add a VLM (BLIP-family) for reporting? Why not templates / rule-based text only?

**Answer:**  
Templates alone are rigid; free-form VLM alone can hallucinate. Our design is **structured fields first** (class, area proxy, severity, recovery trend) → VLM drafts clinical-style language around those fields → human reviews. BLIP-family is a practical starting point for image+text drafting; exact model can change after Week 2.

**Why not ChatGPT API as the core product:** External APIs raise privacy issues for medical images; we prefer a controllable reporting layer and never treat fluent text as diagnosis.

---

### Q12. Why longitudinal recovery monitoring? Most papers don’t do it.

**Answer:**  
A single photo does not describe healing. Clinical care is visit-to-visit. Ethier et al. showed feasibility (single-patient PoC, area correlation *r* ≈ 0.87) but not an integrated reporting system. That is exactly our gap: few systems automatically compare sequential images of the **same** wound.

**Critical honesty:** Most public datasets are cross-sectional. We will **not** claim recovery accuracy on unpaired images. Evaluation needs paired visits (real or carefully constructed).

---

### Q13. Why not use laser Doppler / MSI / specialised cameras like Cirillo’s TiVi?

**Answer:**  
Those tools can help depth assessment but are expensive and rare in first-contact / LMIC settings—the problem context on our slides. We deliberately target ordinary RGB / smartphone-style images so the prototype matches resource-constrained realities. Trade-off: harder imaging conditions, but higher practical relevance.

---

### Q14. Why not fine-tune a large multimodal medical model end-to-end for everything?

**Answer:**  
Scope, data, and risk. We lack large burn image–report corpora; end-to-end VLMs can invent clinical claims. Modular pipeline (vision models + structured outputs + VLM draft) is safer, testable component-wise, and fits an FYP timeline.

---

### Q15. Why multi-task / multi-module instead of one joint multi-task network?

**Answer:**  
Engineering and evaluation: modules can be trained, swapped, and scored separately (F1 for class, Dice/IoU for masks, correlation for recovery). A single joint network is research-interesting but harder to debug and riskier under data scarcity. Architecture can evolve; modularity is the SE goal (Slide: modular, testable, reproducible system).

---

### Q16. Why first/second/third degree labels? Why not graft vs non-graft like Yadav?

**Answer:**  
Degree/depth classes match many public datasets (e.g. Kaggle degree folders) and clinical teaching language. Graft/non-graft is a **different clinical decision label**—valuable, but not interchangeable. If a dataset only has graft labels, we report that task honestly rather than renaming it as “degree.”

---

### Q17. Why web/public datasets instead of collecting from a Pakistani burn unit first?

**Answer:**  
Ethics, consent, and timeline. Public sets let us build and evaluate the pipeline now. Local clinical data—if obtained via supervisors with proper ethics—would strengthen external validity later. We do **not** pretend public web images equal Pakistani clinical deployment data.

---

### Q18. Why a full-stack app (frontend + API + DB)? Isn’t a trained model enough for FYP?

**Answer:**  
Because the claim is a **system** for assessment *and* monitoring: upload, history of the same wound, longitudinal comparison, and report viewing. A `.pt` file cannot demonstrate recovery monitoring or human-in-the-loop workflow. SE practices (requirements, APIs, logging, privacy) are part of the graded engineering contribution.

---

### Q19. Why PyTorch (or TF) + OpenCV rather than a no-code AutoML tool?

**Answer:**  
We need custom segmentation, longitudinal comparison, and controlled evaluation splits. AutoML can prototype classification quickly but poorly supports a reproducible medical-image research pipeline and modular integration.

---

### Q20. Why human-in-the-loop? Why not fully automatic triage?

**Answer:**  
Liability, ethics, and evidence level. Early depth is clinically uncertain; models err under lighting/skin tone; we have no regulatory validation. Automatic triage would be irresponsible for this FYP. Assistance + clinician review is the correct framing.

---

# Part C — Literature and research gap

### Q21. What is your research gap in one sentence?

**Answer:**  
Existing work largely solves **individual** tasks; an integrated practical system for **assessment + localisation + severity + longitudinal recovery monitoring + structured reporting** remains open.

---

### Q22. What did Yadav et al. (2019) do, and why isn’t that enough?

**Answer:**  
SVM on BIP_US for graft vs non-graft; **82.43%** on 74 test images. Binary task, small set, no localisation, no follow-up. Useful baseline history—not an integrated assess-and-monitor system.

---

### Q23. Cirillo et al. (2019) got ~81.66% with ResNet-101. Why reinvent classification?

**Answer:**  
We are not reinventing classification as the sole contribution. Cirillo used specialised **TiVi** imaging and classification only. We need smartphone-style RGB, plus segmentation, severity, recovery, and reporting in one workflow.

---

### Q24. Chauhan & Goyal (BPBSAM) already do severity. What’s new?

**Answer:**  
Body-part-specific severity is valuable, but typically without pixel masks or longitudinal tracking. We add segmentation-grounded scoring and recovery comparison, plus reporting—integration, not a claim that BPBSAM numbers transfer to our data.

---

### Q25. Liu et al. already segment burns (IoU ~0.85 binary). Why segment again?

**Answer:**  
Segmentation is a component, not the whole thesis. Liu is single-centre, multi-depth IoU drops (~0.51), and there is no recovery monitoring or VLM reporting. We reuse the *idea* of encoder–decoder masks inside a larger system.

---

### Q26. Boissin et al. detect wound area and surgery need. Overlap?

**Answer:**  
They focus on **acute** burns (≈ first 48 h). Surgery-need ≠ three-class degree. No recovery tracking. Skin-type performance differences in their paper actually strengthen our point: diversity must be evaluated, not ignored.

---

### Q27. Ethier et al. (SATA) already track healing. Aren’t you duplicating them?

**Answer:**  
SATA is a strong precedent for longitudinal tracking, but evidence is essentially a **single-patient PoC**, not an integrated classify–segment–score–report platform. We position recovery as one module inside a broader prototype, with honest limits on longitudinal data.

---

### Q28. Your references slide only lists three papers. Is the review thin?

**Answer:**  
The defence slide is a short pointer; the full review covers six verified studies (Yadav, Cirillo, Chauhan & Goyal, Liu, Boissin, Ethier) with metrics taken only from the papers. We do not invent accuracies.

---

### Q29. Is “integration” a real research contribution or just software gluing?

**Answer:**  
For an undergrad FYP in Computer Engineering, the contribution is a **modular, evaluated system addressing a practical workflow gap** documented in literature—not a claim of a new network architecture that beats every paper. Novelty of *problem framing + recoverable monitoring + reporting* is acceptable if claims stay honest.

---

# Part D — Datasets, labels, and evaluation

### Q30. Which datasets will you use?

**Answer (honest):**  
Public/research sets already collected (see inventory below). Exact training mix is frozen after cleaning/label alignment (Week 3). Local clinical images from Nowshera Burn Centre are expected soon and will strengthen external validity. Private hospital sets from papers are **not** automatically available.

#### Dataset inventory — what we have, what is usable, and how it helps

| Dataset | What we have | Usable? | How it benefits us |
|---|---|---|---|
| **BIP_US** (Univ. of Seville) | ~94 clinical hospital images; depth-related labels (superficial / deep dermal / full thickness) | **Yes — high priority** | Small but trusted clinical reference; sanity-check classification; same family of data used in Yadav et al.; good for honest baselines on real wounds |
| **Kaggle Skin Burn Dataset** | ~1.3k images + YOLO labels (1st / 2nd / 3rd degree) | **Yes** | Main volume for degree classification and detection; supports early CNN / transfer-learning training |
| **Kaggle last-databurn** | ~1.3k images in degree folders (1st / 2nd / 3rd) | **Yes** | Extra degree-labelled photos for classification; helps class balance and diversity after cleaning |
| **Kaggle human-skin-burns** | ~2.8k files; hospital-style burn photographs | **Yes, after cleaning** | Larger visual diversity; useful for robustness once quality filters and label checks are applied |
| **Roboflow Skin Burns** | ~1.1k images; YOLOv8 export (classes 0/1/2) | **Yes** | Detection / localisation training; bridges classification and “where is the burn?” |
| **Roboflow PFA** | ~730 images; YOLOv8 export | **Yes** | Additional detection data; augments Roboflow mix after duplicate/quality checks |
| **Roboflow Burn Segmentation** | ~9.6k images; YOLOv8 export (classes 0/1/2) | **Yes — key for segmentation** | Largest mask/box source for U-Net-style burn localisation and area-proxy experiments |
| **Roboflow skin-burn-ankzs** | ~1.3k images; YOLOv8 export | **Yes** | Extra detection/segmentation volume; supports hold-out and cross-set checks |
| **HuggingFace MassHumanBurns** | Archives on disk (unpack via project script) | **Yes, selectively** | Extra real-image pool after unpacking and filtering; use only cleaned, non-duplicate subsets |
| **HuggingFace HSR_Burns** | Synthetic TBSA-style renders (~204 MB) | **Limited — caution** | Useful only for TBSA-style / stress tests; **not** real wounds — never report as clinical accuracy |
| **Nowshera Burn Centre** *(expected soon)* | Local Pakistani clinical burn photographs (pending collection / ethics) | **Pending — high value when available** | Local skin tones, lighting, and clinical workflow closer to our design context; strengthens external validity beyond public web sets |

**Labelling note:** Public sets already carry their own labels (degree folders, YOLO classes, or depth categories). For **Nowshera Burn Centre** images — and for any public images we re-check for the final evaluation set — **we will have these labelled by burn experts**, so severity / degree ground truth is clinically grounded rather than relying only on web-scraped or crowd-sourced tags.

---

### Q31. How will you handle label mismatch across datasets?

**Answer:**  
Map to a documented label scheme or train separate heads per task. Never mix “1st/2nd/3rd,” “graft/non-graft,” and “needs surgery” into one accuracy number without stating the definition.

---

### Q32. Synthetic burns (HSR) — why include / why distrust?

**Answer:**  
Useful for TBSA-style experiments or augmentation stress tests, but **not** real wounds. We will not report synthetic-only accuracy as clinical performance.

---

### Q33. How do you evaluate each module?

| Module | Metrics |
|---|---|
| Classification | Accuracy, macro-F1, per-class recall (watch imbalance) |
| Segmentation | Dice / IoU |
| Severity | Agreement with the project’s defined severity scheme |
| Recovery | Correlation/trend agreement **only on paired same-wound visits** |
| Report | Field completeness + qualitative clinician/student review |
| System | Inference behaviour, failure modes, privacy handling |

---

### Q34. What if recovery data is missing?

**Answer:**  
Then we demonstrate the module on any paired sequences we can obtain/construct and clearly mark public single-shot sets as **not** valid for recovery claims. That limitation is already named as a primary project constraint.

---

### Q35. How do you prevent data leakage?

**Answer:**  
Patient/wound-level splits where possible; no identical or near-duplicate images across train/test; versioned datasets; fixed seeds; report which split and which set for every number.

---

# Part E — Clinical, ethical, and safety

### Q36. Will this diagnose patients?

**Answer:**  
No. Decision-support prototype only. Human-in-the-loop. Not a medical device.

---

### Q37. What about misclassification harm?

**Answer:**  
We mitigate by scope (no autonomous triage), confidence/uncertainty display where feasible, clinician review, and conservative language in reports. Residual risk is why regulatory validation is out of scope and deployment is not claimed.

---

### Q38. Privacy of medical images?

**Answer:**  
Treat images as sensitive; prefer de-identified public sets; no public upload of identifiable patient photos; secure storage in the prototype; any local hospital data only with supervisor-approved ethics/consent.

---

### Q39. Skin tone / fairness?

**Answer:**  
Boissin et al. already showed performance can differ by Fitzpatrick type. We treat skin-tone and acquisition diversity as evaluation dimensions. Public web data may still be biased—another admitted gap.

---

### Q40. Early burns change over days. Can day-0 photos be wrong?

**Answer:**  
Yes—clinically, depth can declare itself later. That is why longitudinal monitoring is in scope and why we avoid absolute diagnostic language on a single early image.

---

# Part F — Architecture, SE, and feasibility

### Q41. Walk through the data flow.

**Answer:**  
Image → preprocessing → classification (type/degree) + segmentation (mask/area proxy) → severity from class + region stats → if prior visit exists, longitudinal comparison → VLM + templates draft report → store against wound history → clinician reviews.

---

### Q42. Who does what?

**Answer:**  
**Mustafa Avais** — classification/severity, segmentation, VLM, system integration/testing.  
**Abdur Rehman** — dataset collection/preprocessing, longitudinal recovery, UI, performance evaluation.

---

### Q43. 14 weeks — is this over-scoped?

**Answer:**  
Risk is real; mitigation is incremental delivery: Week 2 stack freeze, Week 3 clean splits, then classification → segmentation → severity → recovery → VLM → full-stack → test. Dataset quality is the named primary constraint. Out-of-scope items (EMR, regulatory, hospital go-live) protect the timeline.

---

### Q44. What is the MVP if time runs out?

**Answer:**  
Must-have: working classify + segment + severity on held-out public data, with a minimal UI and honest metrics. Stretch: recovery on paired visits + VLM draft report. We would rather ship fewer modules well than all modules with fake claims.

---

### Q45. How is this software engineering, not only ML?

**Answer:**  
Requirements (functional/non-functional, privacy), data versioning, modular architecture, API design, error handling, logging, reproducibility, testing, documentation—explicit on the SE slide. Goal: system, not a standalone model.

---

### Q46. Frontend — web or mobile?

**Answer:**  
Prototype web (or similar) for evaluation is in scope; native hospital apps and HIS integration are out of scope. Exact UI stack freezes in Week 2.

---

### Q47. Real-time?

**Answer:**  
Not real-time clinical deployment. Inference should be practical for a prototype demo (seconds, not hours), but we are not promising bedside SLA.

---

# Part G — Hard “trap” questions (answer carefully)

### Q48. Your system will improve patient outcomes — agree?

**Answer:**  
We do **not** claim improved outcomes. We claim a prototype that can support consistent documentation and structured summaries pending evaluation.

---

### Q49. Can you guarantee accuracy above clinicians?

**Answer:**  
No. We will report component metrics on named datasets. Comparing to clinicians requires a proper study we are not claiming in title defence.

---

### Q50. TBSA from a single photo — how?

**Answer:**  
A single photo without calibrated body context cannot give true TBSA. We estimate an **area proxy from the mask** (and, if available, scale/fiducial cues). Calling it full TBSA without body mapping would be incorrect—we will not overclaim.

---

### Q51. Location (face/hands) matters clinically. Do you model body part?

**Answer:**  
BPBSAM showed body part can matter. Our MVP focuses on burn region + degree/severity; body-part conditioning is a possible extension if labels allow—not a Day-1 promise.

---

### Q52. Why should we approve this title?

**Answer:**  
Clear clinical need, documented literature gap in **integration + recovery**, technically rich CE problem, feasible prototype path, honest out-of-scope boundaries, and local design relevance without false deployment claims.

---

# Part H — Gap inventory (list all gaps + how you answer them)

These are weaknesses a sharp panel will attack. Own them.

| # | Gap / weakness | Why it exists | How you answer / mitigate |
|---|---|---|---|
| G1 | **Not clinically validated** | FYP timeline; ethics/regulatory out of scope | Frame as research prototype; human-in-the-loop; no outcome claims |
| G2 | **Public datasets ≠ Pakistani clinical reality** | Access/ethics | Design for diversity; seek supervised local data later; report domain shift risk |
| G3 | **Label inconsistency** (degree vs graft vs surgery) | Different papers/tasks | Document label map; never merge metrics blindly |
| G4 | **Small / noisy / web-scraped images** | Burn data scarcity | Prefer clinical subsets (e.g. BIP_US) for sanity checks; quality filters; honest limits |
| G5 | **Limited longitudinal paired visits** | Most sets are cross-sectional | Evaluate recovery only on paired data; cite Ethier as precedent not proof |
| G6 | **Skin-tone / lighting bias** | Dataset imbalance | Evaluate subgroups where possible; augmentation; admit residual bias |
| G7 | **Early depth uncertainty** | Clinical biology | Longitudinal module; soft language; clinician review |
| G8 | **Segmentation labels expensive / imperfect** | Expert pixel annotation cost | Use available masks/YOLO-derived labels carefully; report Dice/IoU noise |
| G9 | **Area ≠ true TBSA** | Missing full-body context | Call it area proxy; optional future body-part/TBSA mapping |
| G10 | **Severity definition can be ad hoc** | No universal image severity scale | Define severity explicitly (class + region stats); consult clinician definition in Week 6 |
| G11 | **VLM hallucination** | Generative text risk | Structured fields constrain text; human review; no autonomous diagnosis |
| G12 | **Integration complexity / overscope** | Four capabilities + app | Modular roadmap; MVP prioritisation; out-of-scope list |
| G13 | **Architecture not frozen** | Week 2 decision | State families now (CNN, U-Net, BLIP-family); confirm after experiments |
| G14 | **Compute / inference cost** | Student hardware | Transfer learning; efficient backbones; prototype not production scale |
| G15 | **No EMR / hospital workflow integration** | Out of scope | Accept as limitation; demo standalone prototype |
| G16 | **Specialist imaging may be more accurate** | Cost/access trade-off | Justify RGB for LMIC/first-contact relevance |
| G17 | **Literature slide shows only 3 refs** | Slide space | Point to full lit review (6 papers) with verified numbers |
| G18 | **“Four capabilities” may dilute depth** | Breadth vs depth | Integration is the thesis; evaluate components rigorously |
| G19 | **Same-wound registration / pose change** | Photos differ by angle/distance | Preprocessing, relative area trends, fiducial/scale if available; admit hard cases |
| G20 | **Dressings / infection / blur hide burn** | Real clinical photos | Quality checks; reject/flag poor inputs; failure-mode testing |
| G21 | **Team bus factor / dependency between modules** | Parallel workstreams | Clear ownership; shared interfaces/API contracts early |
| G22 | **Reproducibility risk** | Ad-hoc training | Version data/splits; log configs; seed control; documentation |

---

# Part I — 60-second closing answer (memorise)

> We are not proposing a medical device or a doctor replacement. Burn assessment is still largely visual, subjective, and weakly tracked over time—especially where specialists are scarce. Prior AI work usually solves one piece: classify, or segment, or (rarely) track healing. Our FYP builds a modular prototype that classifies burn type, segments the region, estimates severity from that region, compares follow-up images of the same wound, and drafts a structured report with a VLM for human review. Success means honest component metrics on named datasets and a working end-to-end research system—not clinical certification.

---

# Part J — Rapid-fire cheat sheet

| Panel asks | You say |
|---|---|
| Diagnose? | No — assist, human-in-the-loop |
| Better than doctors? | Not claimed |
| Novelty? | Integration + recovery + reporting as a system |
| Why CNN? | Transfer learning fits small medical data; literature support |
| Why U-Net? | Pixel masks for area + interpretable severity |
| Why VLM? | Draft text from structured fields, not free diagnosis |
| Why not hospital deploy? | Out of scope / no regulatory validation |
| Biggest risk? | Dataset quality + lack of paired recovery images |
| Success metric? | Component metrics + working prototype workflow |
| Contribution? | Engineered integrated pipeline, not a new universal architecture |

---

*Aligned with `README.md`, `Literature_Review.md`, and `FYP_Title_Defence.pptx` / `SDP_TITLE_DEFENCE.pptx`. Do not add unverified accuracy numbers when answering.*
