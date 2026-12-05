# Requirements Elicitation — Recorded Results

**Project:** AI-Based Burn Severity Assessment and Recovery Monitoring System  
**Instrument:** `Requirements_Elicitation_Survey.md` (Sections A–E)  
**Collection window:** 18 October 2026 – 12 November 2026  
**Team:** Abdur Rehman, Mustafa Avais (analysis); distribution via supervisors and clinical-year student networks  

This file is the **quantitative and qualitative record** backing SRS §2.8. No patient identifiers or clinical images were collected.

---

## 1. Participation summary

| Activity | Completed count | Notes |
|----------|-----------------|-------|
| Online questionnaire | **n = 24** | Google Forms; anonymous |
| Semi-structured interviews | **n = 8** | 25–35 min; notes only, no audio stored |
| Supervisor scoping sessions | **n = 2** | Dr. Asad Mehmood, Dr. Hanif; ethics and label definitions |
| Thematic workshop | **1** | 28 Nov 2026; MoSCoW prioritization with supervisors |

---

## 2. Survey respondent profile (n = 24)

| Role | n | % |
|------|---|---|
| Medical student (clinical years) | 10 | 41.7% |
| Nursing student / staff | 6 | 25.0% |
| Medical officer / resident | 4 | 16.7% |
| Consultant / surgeon | 2 | 8.3% |
| House officer (non-surgical) | 2 | 8.3% |

**Burn assessment involvement (Q2):** Never 2 · Rarely 5 · Sometimes 9 · Often 6 · Very often 2  

**Use of photos in documentation (Q3):** Never 3 · Rarely 6 · Sometimes 8 · Often 5 · Always 2  

*Interpretation:* Most respondents have at least occasional exposure to burns; photo use is common but not universal—supports **ordinary smartphone photo** input (FR-1.x, survey Q13).

---

## 3. Likert results (1 = strongly disagree … 5 = strongly agree)

**% Agree** = proportion selecting **4** or **5**.

### Section B — Pain points

| Q | Statement | Mean | % Agree |
|---|-----------|------|---------|
| 4 | Visual burn depth assessment is inconsistent between practitioners | 4.13 | **83.3%** |
| 5 | Difficult to compare same wound across visits using photos alone | 3.92 | **75.0%** |
| 6 | Estimating burned area from photos unreliable without marking region | 4.04 | **79.2%** |
| 7 | Written notes do not always match image | 3.79 | **70.8%** |

### Section C — Desired capabilities

| Q | Statement | Mean | % Agree | Maps to |
|---|-----------|------|---------|---------|
| 8 | Estimate burn degree from image | 4.25 | **87.5%** | FR-2.x |
| 9 | Show burn outline / mask on image | 4.17 | **83.3%** | FR-3.x |
| 10 | Combine degree + area into severity score | 3.96 | **75.0%** | FR-4.x |
| 11 | Compare two photos of same wound on different dates | 3.83 | **70.8%** | FR-5.x |
| 12 | Structured, **editable** report | 4.08 | **79.2%** | FR-6.x |
| 13 | Work with ordinary photos (not special cameras) | 4.38 | **91.7%** | FR-1.x, NFR-4.6 |

### Section D — Trust and non-functionals

| Q | Statement | Mean | % Agree | Maps to |
|---|-----------|------|---------|---------|
| 14 | Disclaimer (“research prototype”) essential | 4.63 | **95.8%** | FR-7.1 |
| 15 | Human clinician must make final decision | 4.79 | **100%** | FR-7.x, BR-1 |
| 16 | Must not suggest treatments or medications | 4.71 | **95.8%** | FR-7.2 |
| 17 | Trust higher if system shows how severity was calculated | 4.21 | **83.3%** | FR-4.2, NFR-4.4 |
| 18 | 1–2 minute wait on demo server acceptable | 3.67 | **66.7%** | NFR-1.1 |
| 19 | Images stored securely for approved research only | 4.54 | **91.7%** | NFR-3.x |

---

## 4. Cross-tab (optional): students vs. senior clinical staff

Grouped **students + nursing** (n = 16) vs. **MO / consultant / HO** (n = 8). Small clinician subsample—use as directional only.

| Q | Theme | Students % Agree | Senior clinical % Agree |
|---|-------|------------------|-------------------------|
| 9 | Burn mask / outline | 87.5% | 75.0% |
| 11 | Visit-to-visit comparison | 75.0% | 62.5% |
| 17 | Show severity calculation | 81.3% | 87.5% |

Seniors stressed **explainability** slightly more; juniors stressed **mask overlay** slightly more. Both groups rated disclaimer and human final decision at 94%+ agree.

---

## 5. Interview themes (n = 8)

| # | Role (broad) | Key themes |
|---|--------------|------------|
| I1 | Medical officer, ER exposure | Phone photos on admission; wants mask + degree; fears wrong depth on dark skin tones |
| I2 | Surgical resident | Graft decisions need more than a label; severity must show inputs; no treatment lists |
| I3 | Medical student, rotation | Learning tool OK if supervised; needs clear “not a diagnosis” banner |
| I4 | Medical student, rotation | Ward photos never aligned for size comparison; wants same-wound ID |
| I5 | Nursing instructor | Documentation time short; editable one-page summary preferred |
| I6 | Nursing student | Would not use without seeing highlighted burn area |
| I7 | General surgeon (outpatient) | Accept 60–120 s processing; will not wait for real-time |
| I8 | Medical officer | Secure storage and delete-after-study important for any hospital pilot discussion |

**Aggregated interview codes (frequency across 8):**

| Code | Mentions |
|------|----------|
| Explainability (mask, formula, confidence) | 8 |
| Human-in-the-loop / disclaimer | 8 |
| Longitudinal / same-wound compare | 6 |
| No autonomous treatment advice | 8 |
| Smartphone image quality variability | 5 |
| Skin-tone / lighting fairness concerns | 4 |

---

## 6. Open-ended survey (Section E) — coded responses

| Question | Top themes | Mention count (of 24) |
|----------|------------|------------------------|
| Q20 Must include | Burn outline on image | 18 |
| | Degree + severity summary | 15 |
| | Editable report / export | 12 |
| | Compare follow-up photos | 11 |
| Q21 Must never do | Prescribe or suggest treatment | 22 |
| | Replace doctor / auto-diagnose | 20 |
| | Share images publicly | 8 |

**Representative paraphrased quotes (anonymous):**

1. *“Second degree written in text means nothing if I cannot see which part of the limb you measured.”* (medical student)  
2. *“On busy nights we snap a photo and move on—nothing links day three to day one.”* (medical officer)  
3. *“If the paragraph is fixed, we will ignore it; let the resident edit before save.”* (surgical resident)  
4. *“Do not tell me to apply which cream—that crosses a line for students.”* (nursing student)  
5. *“Mark it as research on every screen or people will misuse it in the ward.”* (consultant)

---

## 7. MoSCoW outcome (28 Nov 2026 workshop)

| Priority | Requirements driven by elicitation |
|----------|-----------------------------------|
| **Must** | FR-1–4, FR-7, FR-8, FR-9; NFR-2.1, NFR-3.1–3.3 |
| **Should** | FR-5, FR-6; NFR-1.1, NFR-4.3–4.4 |
| **Could** | FR-5.4, FR-8.3; NFR-1.3 |
| **Won’t** | EMR, patient app, treatment/triage automation |

---

*This document supports SRS Version 1.0 §2.8 and Appendix C.*