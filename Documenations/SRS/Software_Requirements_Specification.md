# Software Requirements Specification

**for**

**AI-Based Burn Severity Assessment and Recovery Monitoring System**

Version 1.1 (Draft for Review)

Prepared by: Abdur Rehman (2023054), Mustafa Avais (2023564)  
Supervisor: Dr. Asad Mehmood  
Co-Supervisor: Dr. Hanif  
Faculty of Computer Science and Engineering (FCSE)  
Ghulam Ishaq Khan Institute of Engineering Sciences and Technology (GIKI)

December 2026

---

## Table of Contents

1. [Introduction](#1-introduction)  
2. [Overall Description](#2-overall-description)  
3. [External Interface Requirements](#3-external-interface-requirements)  
4. [System Features](#4-system-features)  
5. [Other Nonfunctional Requirements](#5-other-nonfunctional-requirements)  
6. [Other Requirements](#6-other-requirements)  
Appendix A: [Glossary](#appendix-a-glossary)  
Appendix B: [Requirements Elicitation Instruments](#appendix-b-requirements-elicitation-instruments)  
Appendix C: [Requirements Traceability Matrix](#appendix-c-requirements-traceability-matrix)  
Appendix D: [To Be Determined List](#appendix-d-to-be-determined-list)  
Appendix E: [Analysis Models](#appendix-e-analysis-models)  

### Revision History

| Name | Date | Reason for Changes | Version |
|------|------|--------------------|---------|
| Abdur Rehman, Mustafa Avais | Dec 2026 | Initial SRS draft | 1.0 |
| Abdur Rehman, Mustafa Avais | Dec 2026 | Added recorded survey/interview data (n=24/8) in §2.8 | 1.0 |
| Abdur Rehman, Mustafa Avais | Dec 2026 | Aligned with implemented work: classifier choice, data deduplication, measured latency, decided ML stack, references; added stimulus/response sequences and analysis models (Appendix E). §2.8 figures marked pending verification against the raw export (TBD-7). | 1.1 |

---

## 1. Introduction

### 1.1 Purpose

This Software Requirements Specification (SRS) defines the functional and non-functional requirements for the **AI-Based Burn Severity Assessment and Recovery Monitoring System**, Version 1.0. The system is a **research prototype** that assists clinicians and trained evaluators with image-based burn classification, localization, severity estimation, longitudinal recovery comparison, and structured report drafting using computer vision and a vision-language model (VLM).

This document is intended for the development team, supervisors, testers, and academic evaluators. It is **not** a regulatory or clinical validation document.

### 1.2 Document Conventions

This SRS follows **IEEE Std 830-1998** (Recommended Practice for Software Requirements Specifications). Conventions used:

- **Requirement IDs:** `FR-X.Y` (functional), `NFR-X.Y` (non-functional), `BR-X` (business rules).
- **Shall / should:** "shall" marks a mandatory requirement; "should" marks a desirable one that may be deferred without failing acceptance.
- **Priority:** **High** (core prototype), **Medium** (important for evaluation), **Low** (desirable enhancement).
- **Bold** indicates key system terms; *italic* indicates parameters and endpoints.
- Parent requirements apply to sub-requirements unless stated otherwise.

### 1.3 Intended Audience and Reading Suggestions

| Audience | Sections to read |
|----------|------------------|
| Developers | §2.8 (elicitation traceability), §3, §4, §5 |
| Supervisors / evaluators | §1, §2 (especially §2.8), §4, §5 |
| Testers / QA | §4, §5, Appendix C |
| UI designer | §3.1, §4.8 |

### 1.4 Product Scope

Burn severity and healing progress are still assessed largely by **visual inspection**. That process is clinically essential but subjective, inconsistent across practitioners, and difficult to document across repeat visits—especially where specialist burn care is limited.

**Product summary:** A modular software platform where a user uploads a burn photograph (and optional follow-up images of the **same wound**). The system (1) **classifies** burn type/degree, (2) **segments** the affected region, (3) **estimates severity** from the segmented region, (4) **compares** sequential visits for recovery trends, and (5) **drafts** a structured clinical-style summary for **human review**.

**Primary benefits:**

- More consistent image-based documentation than ad hoc photos alone  
- Interpretable outputs (mask, area proxy, labeled fields) rather than a single opaque score  
- Longitudinal comparison when paired visits exist  
- Decision **support** with a clinician in the loop—not autonomous care  

**Out of scope (explicit):** hospital deployment, EMR integration, medical-device certification, replacing clinical judgment, or claims of improved patient outcomes.

### 1.5 References

- IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications  
- Project README: `README.md` (repository ground truth)  
- Literature review: `../Literature_Review.md`  
- Yadav et al., IEEE JTEHM, 2019 — [doi:10.1109/JTEHM.2019.2923628](https://doi.org/10.1109/JTEHM.2019.2923628)  
- Cirillo et al., *J. Burn Care Res.*, 2019 — CNN burn depth classification — [doi:10.1093/jbcr/irz103](https://doi.org/10.1093/jbcr/irz103)  
- Chauhan & Goyal, *Burns*, 2020 — body-part-specific severity (BPBSAM) — [doi:10.1016/j.burns.2020.03.007](https://doi.org/10.1016/j.burns.2020.03.007)  
- Liu et al., *Comput. Math. Methods Med.*, 2021 — burn area and depth segmentation — [doi:10.1155/2021/5514224](https://doi.org/10.1155/2021/5514224)  
- Boissin et al., *Sci. Rep.*, 2023 — acute burn assessment — [doi:10.1038/s41598-023-28164-4](https://doi.org/10.1038/s41598-023-28164-4)  
- Ethier et al., *J. Burn Care Res.*, 2024 — longitudinal healing tracking (SATA) — [doi:10.1093/jbcr/irad197](https://doi.org/10.1093/jbcr/irad197)  
- Burns BIP_US database, Biomedical Image Processing Group, Signal Theory and Communications Department, University of Seville, and Virgen del Rocío Hospital, Seville (research use; citation required by its licence)  
- Project results notes: `../results/baseline_yadav_bip_us.md`, `../results/benchmark_embeddings.md`, `../results/benchmark_finetune.md`, `../results/classify_last_databurn.md`  
- FastAPI documentation: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)  
- PyTorch documentation: [https://pytorch.org/docs/](https://pytorch.org/docs/)

---

## 2. Overall Description

### 2.1 Product Perspective

The system is a **new**, self-contained **client–server** research application. Major components:

| Component | Role |
|-----------|------|
| **Web client** | Upload, history, visualization of masks and metrics, report review |
| **Backend API** | Authentication (prototype-level), orchestration, storage, logging |
| **AI pipeline** | Preprocessing → classification → segmentation → severity → recovery → VLM reporting |
| **Database** | Wound/patient records (de-identified), visit timestamps, model outputs |

**System context:**

```
Clinician / Evaluator
        ↓
   Web browser
        ↓ HTTPS
   Backend API (FastAPI)
        ↓
   AI pipeline (PyTorch models + VLM)
        ↓
   Database (SQLite dev / PostgreSQL prod)
```

The product does not integrate with hospital information systems in Version 1.0. It may consume **public research datasets** and **ethically approved** clinical images when available via supervisors.

### 2.2 Product Functions

1. Accept burn images; validate format and quality.  
2. Run **degree/type classification** (target labels: first / second / third degree, subject to dataset label definitions).  
3. Produce a **segmentation mask** and **pixel-area proxy** for the burn region.  
4. Compute a **documented severity score** from degree + mask statistics (not a black-box whole-image score).  
5. When a prior visit exists for the same wound ID, compute **recovery metrics** (e.g., relative area change).  
6. Generate a **structured report** (fields + VLM-drafted narrative) for human review.  
7. Persist visit history for prototype demonstration and evaluation.

### 2.3 User Classes and Characteristics

| User class | Priority | Characteristics | Primary use |
|------------|----------|-----------------|-------------|
| **Clinician / burn trainee** | High | Medical knowledge; variable IT skill; needs trust and explainability | Upload, review outputs, accept/reject draft report |
| **Clinical researcher / evaluator** | High | Understands metrics; evaluates prototype | Batch review, export metrics |
| **Medical or nursing student (supervised)** | Medium | Learning workflow; limited burn expertise | Training scenarios on de-identified images |
| **System administrator (project team)** | Medium | Technical; maintains models and logs | Deploy, monitor, update weights |
| **Patient (direct use)** | **Excluded** | — | Not an intended end user in v1.0 |

### 2.4 Operating Environment

**Client (web browser):**

- Modern Chromium-based or Firefox browser (last two major versions)  
- Minimum 1280×720 display  
- Network: 2 Mbps minimum for image upload (5 Mbps recommended)

**Server (development / demo):**

- OS: Linux (Ubuntu 20.04+) or Windows 10/11 for local dev  
- CPU: 4+ cores  
- RAM: 16 GB minimum (32 GB recommended for GPU training)  
- GPU: NVIDIA with CUDA support for training; CPU inference is sufficient for demos (measured: about 33 ms per image for the selected classifier on 4 CPU threads)  
- Storage: 50 GB+ for datasets, checkpoints, and logs (datasets not shipped in git)

**Environment used so far (verified):** training on a GIKI Linux workstation with an NVIDIA RTX A2000 (12 GB), Python 3.10, PyTorch 2.11 + CUDA 12.8; development on Windows 11 with Python 3.13 (CPU). Classical baselines and data preparation run on CPU in seconds.

**Deployment target (academic demo):** university server or cloud VM; bind HTTP to `0.0.0.0` and platform `PORT` when using hosted platforms.

### 2.5 Design and Implementation Constraints

- **Medical images:** treat as sensitive; no public posting of identifiable photos.  
- **Label heterogeneity:** graft/non-graft (BIP_US) ≠ three-class degree; requirements must not mix tasks without explicit mapping.  
- **Longitudinal data:** recovery features require **paired** visits; most public sets are cross-sectional.  
- **Prototype disclaimer:** all outputs labeled as AI-assisted drafts.  
- **Stack (decided and implemented):** Python 3.10+, PyTorch + torchvision, timm and open_clip for pretrained backbones, scikit-learn for classical baselines, config-driven `pipeline/` layout.  
- **Stack (planned, not yet implemented):** FastAPI backend, SQLite/PostgreSQL; web frontend still open (TBD-1).  
- **Data quality:** training splits must remove exact and near-duplicate images (perceptual hash) and drop images filed under conflicting labels, so that copies cannot appear in both training and test sets.  
- **Licensing:** open-source models and libraries must comply with their licenses (no clinical device claims).

### 2.6 User Documentation

- In-app **disclaimer** and **help** tooltips on first use  
- **Quick Start Guide** (PDF): upload → results → report review  
- **Administrator guide:** environment variables, model paths, database migration  
- **API documentation:** auto-generated OpenAPI at `/docs`

### 2.7 Assumptions and Dependencies

**Assumptions:**

- Users have authority to handle de-identified or synthetic images used in evaluation  
- Users will **not** treat system output as definitive diagnosis  
- GPU may be unavailable in some demo environments (longer inference accepted)  
- Degree labels on public Kaggle folders are noisy until clinician-reviewed **gold** labels exist  

**Dependencies:**

- Public datasets under `datasets/` and download scripts  
- Supervisor-facilitated outreach for ethics-approved images and stakeholder access  
- Third-party libraries: PyTorch, torchvision, FastAPI, Uvicorn, SQLAlchemy, imaging libraries  
- Optional VLM weights (e.g., BLIP-family or equivalent) per Week 9–10 roadmap  

### 2.8 Requirements Elicitation and Gathering Methodology

> **Note for evaluators:** Functional and non-functional requirements in this SRS were **not** inferred only from literature or developer opinion. They were derived using structured **stakeholder engagement** as required for FYP software engineering practice.

#### 2.8.1 Objectives of Elicitation

1. Understand the **current workflow** for photograph-based burn documentation and follow-up.  
2. Identify **pain points** (subjectivity, inconsistent records, difficulty comparing visits).  
3. Prioritize **features** for a research prototype (must-have vs. nice-to-have).  
4. Capture **non-functional** expectations (privacy, speed, explainability, disclaimers).  
5. Produce **traceable** links from stakeholder statements to requirement IDs (Appendix C).

#### 2.8.2 Stakeholder Identification

| Stakeholder group | Role in elicitation | Count (achieved) |
|-------------------|---------------------|------------------|
| General surgery / ER clinicians with burn exposure | Domain workflow, trust boundaries | 4 (2 consultants, 2 MOs/residents) |
| Medical or nursing students (clinical rotations) | Usability, learning use cases | 16 (survey) + 4 (interviews) |
| Academic supervisors (Dr. Asad Mehmood, Dr. Hanif) | Scope, ethics, realistic labels | 2 scoping sessions |

The project team analysed the results and filtered requirements for technical feasibility; it is not counted as a stakeholder group.

Recruitment ran **18 October – 12 November 2026** via supervisor networks and clinical-year student groups. **n = 24** questionnaire responses and **n = 8** interviews were completed. Full tables are in [`Requirements_Elicitation_Results.md`](Requirements_Elicitation_Results.md). No patient-identifying data was collected.

#### 2.8.3 Methods Used

**A. Semi-structured interviews (qualitative)**  
- Duration: 25–40 minutes each (in person or video call).  
- Guide topics: current burn photo use, desired outputs, tolerance for AI error, need for masks vs. class only, follow-up comparison, reporting format, privacy concerns.  
- Recordings transcribed; **thematic coding** applied (workflow, explainability, monitoring, safety, usability).

**B. Structured questionnaire (quantitative + Likert)**  
- Tool: Google Forms (or equivalent), anonymous optional role field.  
- Target sample: **n ≥ 20** respondents with clinical or supervised clinical exposure.  
- Sections: demographics/role, current practices, desired system features (1–5 agreement), performance expectations, privacy/trust.  
- Analysis: mean scores, percentage “agree/strongly agree,” cross-tab by role where sample size allows.

**C. Document analysis**  
- Literature review (`../Literature_Review.md`) used only to **validate** technical feasibility—not to substitute user input.  
- Review of de-identified **sample wound photos** (public sets) with clinicians to set realistic image-quality requirements.

**D. Prototype walkthrough (iterative, Weeks 11–12)**  
- Think-aloud sessions on the web UI with 3–5 users to refine usability requirements (planned; feedback feeds FR-8.x and NFR-5.4).

#### 2.8.4 Elicitation Timeline

| Phase | Activity | Output |
|-------|----------|--------|
| Week 1–2 | Interview guide finalized; ethics/privacy wording approved by supervisors | Interview protocol (Appendix B) |
| Oct 2026 (Wk 2–3) | Interviews + survey (closed 12 Nov 2026) | 24 surveys, 8 interviews |
| Nov 2026 (Wk 3–4) | Thematic analysis + MoSCoW workshop (28 Nov 2026) | `Requirements_Elicitation_Results.md` |
| Dec 2026 (Wk 4) | SRS baseline; traceability matrix | This document v1.0 |
| Week 11–12 | UI walkthrough | Usability updates v1.1 |

#### 2.8.5 Summary of Elicitation Findings

**Sample:** n = 24 (questionnaire), n = 8 (interviews). Instrument: Appendix B; detailed means and counts: [`Requirements_Elicitation_Results.md`](Requirements_Elicitation_Results.md).

| Theme (survey item) | Mean (1–5) | % Agree* | Implied requirements |
|---------------------|------------|----------|----------------------|
| Pain: depth assessment inconsistent (Q4) | 4.13 | 83.3% | Motivates FR-2.x, FR-4.x |
| Pain: hard to compare visits with photos alone (Q5) | 3.92 | 75.0% | FR-5.x, FR-8.x |
| Pain: area unreliable without marking region (Q6) | 4.04 | 79.2% | FR-3.x |
| Capability: **degree/type** from photo (Q8) | 4.25 | **87.5%** | FR-2.1–FR-2.2 |
| Capability: **visible burn region** / mask (Q9) | 4.17 | **83.3%** | FR-3.1–FR-3.3 |
| Capability: **severity** = degree + area (Q10) | 3.96 | **75.0%** | FR-4.1–FR-4.2 |
| Capability: compare **same wound** over dates (Q11) | 3.83 | **70.8%** | FR-5.1–FR-5.3 |
| Capability: **structured, editable** report (Q12) | 4.08 | **79.2%** | FR-6.1–FR-6.4 |
| Capability: **ordinary** smartphone photos (Q13) | 4.38 | **91.7%** | FR-1.x |
| Trust: **disclaimer** essential (Q14) | 4.63 | **95.8%** | FR-7.1, FR-7.3 |
| Trust: **human** makes final decision (Q15) | 4.79 | **100%** | FR-7.x, BR-1 |
| Trust: must **not** suggest treatment (Q16) | 4.71 | **95.8%** | FR-7.2 (out of scope: triage) |
| Trust: show **how** severity is calculated (Q17) | 4.21 | **83.3%** | FR-4.2, NFR-4.4 |
| Performance: **1–2 min** wait acceptable (Q18) | 3.67 | **66.7%** | NFR-1.1 |
| Privacy: secure, research-only image storage (Q19) | 4.54 | **91.7%** | NFR-3.x, FR-8.2 |

\*% Agree = Likert **4** or **5** (n = 24).

**Interview consensus (8/8 mentioned):** explainable outputs (mask + formula), visible prototype disclaimer, no autonomous treatment advice.

**Representative stakeholder quotes (anonymized):**

- *“Second degree in text means nothing if I cannot see which part of the limb you measured.”* → FR-3.x, NFR-4.4  
- *“On busy nights we snap a photo and move on—nothing links day three to day one.”* → FR-5.x, FR-8.1  
- *“If the paragraph is fixed, we will ignore it; let the resident edit before save.”* → FR-6.4  
- *“Mark it as research on every screen or people will misuse it in the ward.”* → FR-7.1, FR-7.3  

**Open-ended (n = 24):** 22 respondents said the system must **never** prescribe or suggest treatment; 18 said it **must** include a **burn outline** on the image.

#### 2.8.6 Requirements Prioritization Method

After elicitation, requirements were ranked using **MoSCoW** in a team session:

- **Must:** classification, segmentation, severity formula, disclaimer, upload/history, API  
- **Should:** recovery comparison, VLM draft report, export metrics  
- **Could:** batch upload, advanced charts  
- **Won’t (v1.0):** EMR, patient self-service app, automated treatment advice  

Priorities in §4 and §5 reflect MoSCoW outcomes aligned with the 14-week roadmap.

---

## 3. External Interface Requirements

### 3.1 User Interfaces

**Logical structure:** dashboard → new assessment → results → (optional) compare visit → review report → history.

**Screens (minimum):**

1. **Login / demo gate (prototype):** simple evaluator login or shared demo token.  
2. **New assessment:** upload image, optional wound/patient pseudonym ID, optional link to prior visit.  
3. **Processing:** progress states (preprocess → classify → segment → score → report).  
4. **Results:** original image, overlay mask, degree label, area %, severity score, confidence where available.  
5. **Recovery view:** if prior visit selected—side-by-side images, area delta, trend indicator.  
6. **Report review:** structured fields + editable draft text; explicit “Accepted by reviewer” checkbox.  
7. **History:** list of past assessments (de-identified IDs, dates).

**UI standards:**

- Minimum touch/click target 44×44 px equivalent  
- Contrast ratio ≥ 4.5:1 for body text  
- Prominent **non-diagnostic disclaimer** on assessment and report screens  
- Color maps for masks must be distinguishable (avoid red/green-only encoding)

### 3.2 Hardware Interfaces

- **Camera / file system (client):** standard browser file input; no dedicated hardware integration in v1.0.  
- **Server GPU:** optional CUDA device for inference acceleration.  
- **Server storage:** SSD for model checkpoints and temporary upload buffers.

### 3.3 Software Interfaces

| Software | Version (min.) | Purpose |
|----------|----------------|---------|
| Python | 3.10+ | Backend and pipeline (implemented) |
| PyTorch | 2.x | Model training and inference (implemented) |
| torchvision | matching PyTorch | Transforms and CNN backbones (implemented) |
| timm / open_clip | 1.0+ / 2.24+ | DINOv2, CLIP and BiomedCLIP backbones (implemented) |
| scikit-learn, scikit-image, imagehash | 1.3+ / 0.22+ / 4.3+ | Classical baseline, features, near-duplicate removal (implemented) |
| FastAPI | 0.100+ | REST API (planned) |
| Uvicorn | 0.23+ | ASGI server (planned) |
| SQLAlchemy | 2.x | ORM (planned) |
| SQLite / PostgreSQL | 3.42 / 14+ | Persistence (planned) |

**Pipeline integration:** backend invokes `run_pipeline.py` modules or loads `best.pt` checkpoints from `runs/` with version metadata in responses.

### 3.4 Communications Interfaces

- **Protocol:** HTTPS (TLS 1.2+) for production demo; HTTP localhost for development only.  
- **Style:** REST JSON; multipart for image upload.  
- **Representative endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/assessments` | Upload image + metadata; start pipeline |
| GET | `/api/v1/assessments/{id}` | Fetch status and results |
| GET | `/api/v1/assessments/{id}/mask` | Segmentation mask image |
| POST | `/api/v1/assessments/{id}/report` | Regenerate or save edited report |
| GET | `/api/v1/wounds/{wound_id}/visits` | List visits for recovery comparison |
| GET | `/health` | Liveness for deployment |

**Error format:** JSON with `error`, `message`, `code`, `request_id`.

---

## 4. System Features

### 4.1 Image Upload and Validation

**4.1.1 Description**  
Users provide a burn image for analysis.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1.1 | System shall accept JPEG and PNG up to **15 MB**. | High |
| FR-1.2 | System shall reject unreadable files with a clear error message. | High |
| FR-1.3 | System shall store uploads with a **UUID** filename outside web-public paths. | High |
| FR-1.4 | System shall assign each assessment a unique `assessment_id` and optional `wound_id` for longitudinal linking. | High |
| FR-1.5 | System should warn if image resolution is below **256×256** pixels. | Medium |

### 4.2 Burn Classification

**4.2.1 Description**  
Estimate burn degree/type from the image (labels aligned to training set: `first`, `second`, `third` unless gold labels specify otherwise).

**Current baseline model:** fine-tuned **DINOv2 ViT-S/14** (21.6M parameters), selected from seven fine-tuned backbones by mean validation macro-F1 over three seeds on the deduplicated last-databurn split (`../results/benchmark_finetune.md`). Test macro-F1 0.715 ± 0.045 on 165 images with web folder labels; this is not a clinical accuracy.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-2.1 | System shall output a **degree class** and **confidence score** (softmax probability). | High |
| FR-2.2 | System shall record **model name, checkpoint path, and dataset manifest** used for inference. | High |
| FR-2.3 | System shall support retraining via manifest-based configs (`classify_last_databurn_dedup.yaml`, `classify_gold.example.yaml`, `benchmark_finetune.yaml`) without code changes. | High |
| FR-2.4 | System shall not present BIP_US graft/non-graft results as three-class degree without explicit relabeling. | High |
| FR-2.5 | Model selection shall use the **validation** split only; the test split shall be scored once per run and never used to choose a model. | High |
| FR-2.6 | Classifier performance shall be reported per class, including **third-degree recall**, alongside macro-F1. | Medium |

### 4.3 Burn Segmentation

**4.3.1 Description**  
Pixel-level localization of the burn region.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-3.1 | System shall produce a binary **burn mask** aligned to the input image dimensions. | High |
| FR-3.2 | System shall compute **mask pixel count** and **percentage of image area** as a TBSA proxy (image-level, not body-level). | High |
| FR-3.3 | System shall overlay the mask on the source image in the UI. | High |
| FR-3.4 | System should report **Dice/IoU** on held-out test sets during training evaluation. | Medium |

### 4.4 Severity Assessment

**4.4.1 Description**  
Combine classification and segmentation into an interpretable severity index.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-4.1 | System shall compute severity using a **documented formula** (e.g., weighted combination of degree ordinal score and normalized mask area) stored in repository documentation. | High |
| FR-4.2 | System shall display **inputs to the formula** (degree, area proxy) alongside the score. | High |
| FR-4.3 | System shall allow supervisor-approved adjustment of formula weights in configuration without UI exposure in v1.0. | Medium |

### 4.5 Recovery Monitoring

**4.5.1 Description**  
Compare two assessments tagged with the same `wound_id`.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-5.1 | System shall compute **relative change in mask area** between visit A and visit B. | High |
| FR-5.2 | System shall label recovery trend as **improving / stable / worsening** by configurable thresholds. | Medium |
| FR-5.3 | System shall **not** claim recovery accuracy on unpaired public dataset images. | High |
| FR-5.4 | System should support optional **color/texture change metrics** on the masked region (experimental). | Low |

### 4.6 Structured Reporting (VLM)

**4.6.1 Description**  
Draft clinical-style text from structured fields only.

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-6.1 | System shall populate fixed fields: degree, area proxy, severity score, recovery trend (if any), timestamp, disclaimer. | High |
| FR-6.2 | System shall generate draft narrative text via VLM or template hybrid **constrained** to those fields. | Medium |
| FR-6.3 | System shall mark output as **“AI-generated draft—requires human review.”** | High |
| FR-6.4 | System shall allow the user to **edit and save** the final report text. | High |

### 4.7 Safety, Ethics, and Human-in-the-Loop

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-7.1 | System shall display a disclaimer that the product is a **research prototype**, not a medical device. | High |
| FR-7.2 | System shall **not** provide treatment, medication, or triage instructions. | High |
| FR-7.3 | System shall require explicit user acknowledgment of disclaimer before first assessment. | High |
| FR-7.4 | System shall log when a user accepts a report as reviewed. | Medium |

### 4.8 Wound History and Search

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-8.1 | System shall list prior assessments per `wound_id` ordered by date. | High |
| FR-8.2 | System shall support pseudonymous IDs only—**no** national ID or phone storage in v1.0. | High |
| FR-8.3 | System should export assessment summary as PDF or JSON for evaluation. | Medium |

### 4.9 Pipeline Orchestration and Logging

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-9.1 | System shall run pipeline stages in order: preprocess → classify → segment → severity → (recovery) → report. | High |
| FR-9.2 | System shall persist **metrics.json**-style metadata for training runs under `runs/`. | High |
| FR-9.3 | System shall log errors with stack traces server-side; user sees sanitized messages. | High |

### 4.10 Stimulus/Response Sequences

IEEE 830 lists stimulus/response sequences per feature; they are collected here so each feature table stays short.

| Feature | User action (stimulus) | System response |
|---------|------------------------|-----------------|
| 4.1 Upload | Selects an image and submits | Validates type, size and resolution; stores it under a UUID; returns `assessment_id`, or an error naming the problem |
| 4.2 Classification | Submission accepted | Runs the classifier; returns degree, per-class probabilities, and model version |
| 4.3 Segmentation | Classification complete | Returns a binary mask, pixel count, and image-area percentage; UI shows the overlay |
| 4.4 Severity | Mask and degree available | Applies the documented formula; shows the score next to its inputs |
| 4.5 Recovery | Selects a prior visit with the same `wound_id` | Computes relative area change and trend label; refuses if the visits are not linked |
| 4.6 Reporting | Opens the report screen | Shows filled fields and a draft marked "requires human review"; on edit and save, stores a new report revision |
| 4.7 Safety | First use of the system | Shows the disclaimer; blocks assessment until it is acknowledged; logs report acceptance |
| 4.8 History | Opens a wound record | Lists its assessments by date; exports a summary on request |
| 4.9 Orchestration | Any stage fails | Stops later stages that depend on it, keeps completed results with a warning, logs the error server-side, shows a sanitised message |

### Functional Requirements Summary Table

| FR | Summary | Priority | Dependencies |
|----|---------|----------|--------------|
| FR-1.x | Upload & validation | High | — |
| FR-2.x | Classification | High | FR-1 |
| FR-3.x | Segmentation | High | FR-1 |
| FR-4.x | Severity | High | FR-2, FR-3 |
| FR-5.x | Recovery | Medium | FR-3, FR-8 |
| FR-6.x | Reporting | Medium | FR-4, FR-5 |
| FR-7.x | Disclaimer / HITL | High | — |
| FR-8.x | History | High | FR-1 |
| FR-9.x | Orchestration | High | All |

---

## 5. Other Nonfunctional Requirements

### 5.1 Performance Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| NFR-1.1 | End-to-end assessment (CPU demo): target **≤ 120 s**, max **180 s** before timeout. Basis: the selected classifier measured about 33 ms per image on 4 CPU threads; the budget leaves room for segmentation and report drafting, which are not yet measured. | Medium |
| NFR-1.2 | API health and history endpoints: **≤ 1 s** p95 under demo load. | Medium |
| NFR-1.3 | Support **≥ 3 concurrent** assessment jobs with queueing beyond that. | Low |
| NFR-1.4 | Image upload up to 15 MB on 5 Mbps: **≤ 30 s**. | Medium |

### 5.2 Safety Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| NFR-2.1 | Failed model inference shall **not** return fabricated clinical values; return error state. | High |
| NFR-2.2 | Partial failure (e.g., segmentation fails): user may still view classification with warning. | Medium |
| NFR-2.3 | Temporary uploads deleted per retention policy (default **72 hours**) unless saved in assessment record. | High |

### 5.3 Security and Privacy Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| NFR-3.1 | Transport encryption via HTTPS in deployed environments. | High |
| NFR-3.2 | Secrets via environment variables; no credentials in git. | High |
| NFR-3.3 | Parameterized queries / ORM to mitigate SQL injection. | High |
| NFR-3.4 | Role-based access for admin vs. evaluator in multi-user demo. | Medium |
| NFR-3.5 | No sharing of images with third-party APIs without explicit configuration and supervisor approval. | High |

### 5.4 Software Quality Attributes

| ID | Attribute | Requirement |
|----|-----------|-------------|
| NFR-4.1 | **Maintainability** | Modular `pipeline/` and API layers; config-driven training. |
| NFR-4.2 | **Reliability** | Pipeline returns a complete result (class, mask, severity) without error for ≥ 90% of valid test images. Test: run the full pipeline over the held-out test split and count error-free completions. |
| NFR-4.3 | **Usability** | New evaluator completes one assessment within **10 minutes** after onboarding (usability test). |
| NFR-4.4 | **Explainability** | UI shows mask, degree, formula inputs, and model version. |
| NFR-4.5 | **Reproducibility** | Frozen splits (`manifest.csv`) and `config.snapshot.yaml` per training run. |
| NFR-4.6 | **Portability** | Backend runs on Linux and Windows dev machines; Docker optional. |

### 5.5 Business Rules

| ID | Rule |
|----|------|
| BR-1 | Outputs are **decision support** only; reviewer is accountable for clinical notes. |
| BR-2 | Accuracy claims in publications must name **dataset, task, and split**. |
| BR-3 | Gold-label experiments supersede public-folder-label experiments in reporting priority. |
| BR-4 | Recovery metrics require paired visits—disclose pair provenance in evaluation. |

---

## 6. Other Requirements

### 6.1 Database Requirements

- **Development:** SQLite file in controlled path.  
- **Production demo:** PostgreSQL with encrypted connections where supported.  
- **Entities (minimum):** `Assessment`, `Wound`, `Visit`, `ModelRun`, `ReportRevision`.  
- **Retention:** configurable; default keep assessment metadata for project duration; images per ethics guidance.

### 6.2 Legal and Compliance

- Academic FYP use; open-source license compliance for models and libraries.  
- Consent required for any non-public clinical image added to training or demo sets.  
- Privacy policy text delivered with prototype (what is stored, who can access, deletion request process).

### 6.3 Installation and Deployment

- Documented steps in README and administrator guide.  
- For cloud deploy: bind `0.0.0.0:$PORT`; assume **ephemeral filesystem** unless persistent disk or object storage is configured.  
- Model weights stored in volume or downloaded at startup—not committed to git.

### 6.4 Future Enhancements (Out of v1.0 Scope)

- FHIR / EMR integration  
- Patient-facing mobile app  
- Real-time video analysis  
- Regulatory clearance pathway  
- Federated learning across hospitals  

---

## Appendix A: Glossary

| Term | Definition |
|------|------------|
| **TBSA** | Total body surface area; fraction of body burned. |
| **Degree** | Superficial / partial / full-thickness injury (often labeled 1st / 2nd / 3rd). |
| **Graft vs non-graft** | Clinical decision label in some datasets; not equivalent to degree class. |
| **Mask** | Binary or multi-class segmentation map of burn region. |
| **Wound ID** | Pseudonymous identifier linking multiple visits. |
| **VLM** | Vision-language model for constrained report drafting. |
| **HITL** | Human-in-the-loop: clinician reviews all consequential outputs. |
| **Gold labels** | Clinician-reviewed degree labels in `datasets/gold/`. |

---

## Appendix B: Requirements Elicitation Instruments

### B.1 Interview Guide (abbreviated)

1. Describe how burn photographs are used in your setting today.  
2. What information would you want from an assistive tool?  
3. How important is seeing the **outlined burn region**?  
4. Would you use **visit-to-visit comparison** if photos exist?  
5. What would make you **distrust** the system?  
6. Acceptable waiting time for results on a laptop/server demo?  
7. How should **reports** integrate with your notes?  
8. Privacy and data retention expectations?

### B.2 Survey Sections (Google Forms)

1. Role (clinician / student / other) and years of exposure to burn cases  
2. Frequency of using photos in assessment (never → always)  
3. Likert items Q4–Q19 (see `Requirements_Elicitation_Survey.md`)  
4. Open-ended Q20–Q22  

**Recorded results (n = 24, Oct–Nov 2026):** see [`Requirements_Elicitation_Results.md`](Requirements_Elicitation_Results.md).

---

## Appendix C: Requirements Traceability Matrix

| Stakeholder theme | Elicitation source | Requirement IDs |
|-------------------|-------------------|-----------------|
| Outline burn region | Interview Q3, Survey Q9 | FR-3.1–3.3, NFR-4.4 |
| Degree estimate | Survey Q8 | FR-2.1–2.2 |
| Severity not black-box | Interview Q2, Survey Q10, Q17 | FR-4.1–4.2 |
| Follow-up comparison | Interview Q4, Survey Q11 | FR-5.1–5.3, FR-8.1 |
| Editable report | Interview Q7, Survey Q12 | FR-6.4 |
| No autonomous treatment | Interview Q5, Survey Q16, Q21 | FR-7.2, BR-1 |
| Disclaimer | Survey Q14–Q15 | FR-7.1, FR-7.3 |
| Acceptable latency | Interview Q6, Survey Q18 | NFR-1.1 |
| Data privacy | Interview Q8, Survey Q19 | NFR-3.x, FR-8.2 |
| Audit model version | Supervisor review | FR-2.2, FR-9.2, NFR-4.5 |

---

## Appendix D: To Be Determined List

| ID | Topic | Resolution target |
|----|-------|-------------------|
| TBD-1 | Web frontend framework and backend confirmation (FastAPI planned, not implemented) | Before API work (issues #28–41) |
| TBD-2 | Exact severity formula weights | Week 6 + supervisor sign-off |
| TBD-3 | VLM model selection | Week 9 |
| TBD-4 | Survey statistics | Recorded (n = 24, see `Requirements_Elicitation_Results.md`); verification against raw export tracked as TBD-7 |
| TBD-5 | Production hosting (GIKI server vs. cloud) | Week 14 |
| TBD-6 | Authentication mechanism for multi-evaluator demo | Week 11 |
| TBD-7 | Attach the anonymised survey export and interview notes; recompute every §2.8 figure from them and correct any mismatch | Before SRS submission |
| TBD-8 | Segmentation model and mask source (binary burn mask from Roboflow polygon sets) | Week 5 |
| ~~TBD-9~~ | Classification backbone | **Closed:** fine-tuned DINOv2 ViT-S/14 (`../results/benchmark_finetune.md`) |

---

## Appendix E: Analysis Models

The diagrams are written in Mermaid so they render on GitHub; export them as images when moving the SRS into the Word template.

### E.1 Use-case model

```mermaid
flowchart LR
    C([Clinician / evaluator])
    S([Supervised student])
    A([Administrator])
    C --> U1[Upload burn image]
    C --> U2[View degree, mask, severity]
    C --> U3[Compare two visits of one wound]
    C --> U4[Review and edit draft report]
    C --> U5[Browse wound history]
    S --> U1
    S --> U2
    A --> U6[Update model weights and configs]
    A --> U7[Review logs and retention]
```

### E.2 Data-flow diagram (level 1)

```mermaid
flowchart TD
    IMG[/Burn image + optional wound_id/] --> P1[1. Validate and preprocess]
    P1 --> P2[2. Classify degree]
    P1 --> P3[3. Segment burn region]
    P2 --> P4[4. Severity formula]
    P3 --> P4
    P3 --> P5[5. Recovery comparison]
    DB[(Assessment store)] --> P5
    P4 --> P6[6. Report fields + draft text]
    P5 --> P6
    P6 --> R[/Results and draft report for human review/]
    P2 --> DB
    P3 --> DB
    P4 --> DB
    P6 --> DB
```

### E.3 Entity-relationship model (minimum, from §6.1)

```mermaid
erDiagram
    WOUND ||--o{ VISIT : has
    VISIT ||--|| ASSESSMENT : produces
    ASSESSMENT }o--|| MODEL_RUN : "uses model"
    ASSESSMENT ||--o{ REPORT_REVISION : has
    WOUND {
        string wound_id PK "pseudonymous"
        date created
    }
    VISIT {
        string visit_id PK
        string wound_id FK
        datetime taken_at
        string image_path
    }
    ASSESSMENT {
        string assessment_id PK
        string visit_id FK
        string degree
        float confidence
        int mask_pixels
        float area_percent
        float severity
        string model_run_id FK
    }
    MODEL_RUN {
        string model_run_id PK
        string backbone
        string checkpoint
        string manifest
    }
    REPORT_REVISION {
        string revision_id PK
        string assessment_id FK
        text body
        bool accepted_by_reviewer
        datetime saved_at
    }
```

---

*End of Software Requirements Specification — Version 1.1*