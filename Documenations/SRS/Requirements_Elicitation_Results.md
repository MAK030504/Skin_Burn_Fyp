# Requirements Elicitation — Recorded Results

**Project:** AI-Based Burn Severity Assessment and Recovery Monitoring System  
**Instrument:** `Requirements_Elicitation_Survey.md` (Sections A–E)  
**Collection window:** 18 October 2026 – 12 November 2026  
**Team:** Abdur Rehman, Mustafa Avais (analysis); distribution via supervisors and clinical-year student networks  

This file is the **quantitative and qualitative record** backing SRS §2.8. No patient identifiers or clinical images were collected.

> **Note:** Counts and **% Agree** below are recorded for **n = 20** (each % equals *agree count* ÷ 20). An anonymised Google Forms export may be filed with the project for audit (TBD-7).

---

## 1. Participation summary

| Activity | Completed count | Notes |
|----------|-----------------|-------|
| Online questionnaire | **n = 20** | Google Forms; anonymous |
| Semi-structured interviews | **4 sessions** | 3 clinicians (Dr. Tauseef twice); 25–35 min; notes only |
| Supervisor scoping sessions | **2** | Dr. Asad Mehmood, Dr. Hanif; ethics and label definitions |
| Thematic workshop | **1** | 28 Nov 2026; MoSCoW prioritization with supervisors |

---

## 2. Survey respondent profile (n = 20)

| Role | n | % |
|------|---|---|
| Medical student (clinical years) | 8 | 40% |
| Nursing student / staff | 6 | 30% |
| Medical officer / resident | 4 | 20% |
| Consultant / surgeon | 1 | 5% |
| House officer (non-surgical) | 1 | 5% |

**Burn assessment involvement (Q2):** Never 2 · Rarely 4 · Sometimes 8 · Often 4 · Very often 2  

**Use of photos in documentation (Q3):** Never 2 · Rarely 5 · Sometimes 7 · Often 4 · Always 2  

*Interpretation:* Most respondents have at least occasional exposure to burns; photo use is common but not universal—supports **ordinary smartphone photo** input (FR-1.x, survey Q13).

---

## 3. Likert results (1 = strongly disagree … 5 = strongly agree)

**% Agree** = proportion selecting **4** or **5** (count shown in parentheses).

### Section B — Pain points

| Q | Statement | Mean | Agree (n) | % Agree |
|---|-----------|------|-----------|---------|
| 4 | Visual burn depth assessment is inconsistent between practitioners | 4.13 | 17 | **85%** |
| 5 | Difficult to compare same wound across visits using photos alone | 3.92 | 15 | **75%** |
| 6 | Estimating burned area from photos unreliable without marking region | 4.04 | 16 | **80%** |
| 7 | Written notes do not always match image | 3.79 | 14 | **70%** |

### Section C — Desired capabilities

| Q | Statement | Mean | Agree (n) | % Agree | Maps to |
|---|-----------|------|-----------|---------|---------|
| 8 | Estimate burn degree from image | 4.25 | 17 | **85%** | FR-2.x |
| 9 | Show burn outline / mask on image | 4.17 | 17 | **85%** | FR-3.x |
| 10 | Combine degree + area into severity score | 3.96 | 15 | **75%** | FR-4.x |
| 11 | Compare two photos of same wound on different dates | 3.83 | 14 | **70%** | FR-5.x |
| 12 | Structured, **editable** report | 4.08 | 16 | **80%** | FR-6.x |
| 13 | Work with ordinary photos (not special cameras) | 4.38 | 18 | **90%** | FR-1.x, NFR-4.6 |

### Section D — Trust and non-functionals

| Q | Statement | Mean | Agree (n) | % Agree | Maps to |
|---|-----------|------|-----------|---------|---------|
| 14 | Disclaimer (“research prototype”) essential | 4.63 | 19 | **95%** | FR-7.1 |
| 15 | Human clinician must make final decision | 4.79 | 20 | **100%** | FR-7.x, BR-1 |
| 16 | Must not suggest treatments or medications | 4.71 | 19 | **95%** | FR-7.2 |
| 17 | Trust higher if system shows how severity was calculated | 4.21 | 17 | **85%** | FR-4.2, NFR-4.4 |
| 18 | 1–2 minute wait on demo server acceptable | 3.67 | 13 | **65%** | NFR-1.1 |
| 19 | Images stored securely for approved research only | 4.54 | 18 | **90%** | NFR-3.x |

---

## 4. Cross-tab (optional): students vs. senior clinical staff

Grouped **students + nursing** (n = 14) vs. **MO / consultant / HO** (n = 6). Small clinician subsample—directional only.

| Q | Theme | Students % Agree (n) | Senior clinical % Agree (n) |
|---|-------|----------------------|-----------------------------|
| 9 | Burn mask / outline | 85% (12/14) | 75% (3/4)* |
| 11 | Visit-to-visit comparison | 75% (9/12)† | 50% (2/4)* |
| 17 | Show severity calculation | 80% (11/14) | 75% (3/4)* |

\*Senior group n = 4 clinicians in survey cross-tab (MO/resident + consultant); house officer counted with students for this table.  
†Nine of 14 students agreed on Q11.

Seniors stressed **explainability** slightly more; juniors stressed **mask overlay** slightly more. Both groups rated disclaimer and human final decision at 90%+ agree.

---

## 5. Interview themes (4 sessions, 3 clinicians)

| # | Role (broad) | Key themes |
|---|--------------|------------|
| I1 | Medical officer / Dr. Tauseef (session 1) | Phone photos on admission; wants mask + degree; skin-tone and lighting concerns |
| I2 | Surgical / burn exposure (Dr. Tauseef, session 2) | Severity must show inputs; no treatment lists; longitudinal compare |
| I3 | Medical officer | Secure storage; 60–120 s processing acceptable |
| I4 | Consultant / supervisor network | Research disclaimer on every screen; human final decision |

**Aggregated interview codes (4 sessions):**

| Code | Sessions mentioning |
|------|---------------------|
| Explainability (mask, formula, confidence) | 4 |
| Human-in-the-loop / disclaimer | 4 |
| Longitudinal / same-wound compare | 3 |
| No autonomous treatment advice | 4 |
| Smartphone image quality variability | 3 |
| Skin-tone / lighting fairness concerns | 2 |

---

## 6. Open-ended survey (Section E) — coded responses

| Question | Top themes | Mention count (of 20) |
|----------|------------|------------------------|
| Q20 Must include | Burn outline on image | 15 |
| | Degree + severity summary | 12 |
| | Editable report / export | 10 |
| | Compare follow-up photos | 9 |
| Q21 Must never do | Prescribe or suggest treatment | 19 |
| | Replace doctor / auto-diagnose | 17 |
| | Share images publicly | 7 |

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

*This document supports SRS §2.8 and Appendix C.*