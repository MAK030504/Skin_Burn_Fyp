# Google Form — Requirements Elicitation (SRS §2.8 / Appendix B / [15])

**Purpose:** Stakeholder questionnaire for the AI-Based Burn Severity Assessment and Recovery Monitoring System. Matches `Requirements_Elicitation_Survey.md` and the published SRS instrument.

**Ethics:** Do not collect patient names, national IDs, phone numbers, or clinical photos. Role field is broad and optional to minimize identification.

**Analysis:** Export responses to CSV for TBD-7 verification. `% Agree` = Likert **4** or **5** (n = total responses per question).

---

## Form settings (Google Forms → Settings)

| Setting | Value |
|---------|--------|
| Collect email addresses | **Off** (anonymous) |
| Limit to 1 response | Off (unless you need duplicate prevention via campus login) |
| Edit after submit | Off |
| See summary charts | On (for quick checks) |
| Make this a quiz | **Off** |
| Description | See **Form title block** below |

---

## Form title block

**Title:** Burn Assessment Prototype — Stakeholder Requirements Survey  

**Description:**

> GIKI FYP research prototype (decision support, not a medical device).  
> **No patient identifiers or clinical photos.** Optional anonymous role.  
> ~8–10 minutes. Results support Software Requirements Specification §2.8.  
> Supervisors: Dr. Asad Mehmood, Dr. Hanif.

---

## Section A — Background

**Section title:** Section A — Background  
**Section description:** Your role and experience with burn documentation.

| # | Type | Question | Options / notes |
|---|------|----------|-----------------|
| 1 | Multiple choice | **Role** | Consultant / surgeon; Medical officer / resident; House officer (non-surgical); Medical student (clinical years); Nursing student / staff; Other (show **Short answer** for specify) |
| 2 | Multiple choice | **Have you participated in burn wound assessment or documentation?** | Never; Rarely; Sometimes; Often; Very often |
| 3 | Multiple choice | **Do you use smartphone or camera photos for burn documentation?** | Never; Rarely; Sometimes; Often; Always |

---

## Section B — Current pain points

**Section title:** Section B — Current pain points  
**Section description:** 1 = Strongly disagree … 5 = Strongly agree.

| # | Type | Question |
|---|------|----------|
| 4 | Linear scale 1–5 | Visual burn depth assessment is inconsistent between practitioners. |
| 5 | Linear scale 1–5 | It is difficult to compare the same wound across multiple visits using photos alone. |
| 6 | Linear scale 1–5 | Estimating burned area from photos is unreliable without marking the region. |
| 7 | Linear scale 1–5 | Written notes do not always match what is visible in the image. |

**Scale labels:** 1 = Strongly disagree, 5 = Strongly agree.

---

## Section C — Desired system capabilities

**Section title:** Section C — Desired system capabilities  
**Section description:** Same 1–5 scale.

| # | Type | Question |
|---|------|----------|
| 8 | Linear scale 1–5 | The system should estimate burn degree (e.g., 1st / 2nd / 3rd) from an image. |
| 9 | Linear scale 1–5 | The system should show where the burn is on the image (outline/mask). |
| 10 | Linear scale 1–5 | The system should combine degree and approximate burned area into a severity score. |
| 11 | Linear scale 1–5 | The system should compare two photos of the same wound taken on different dates. |
| 12 | Linear scale 1–5 | The system should produce a structured report that staff can edit before saving. |
| 13 | Linear scale 1–5 | The system should work with ordinary photos (not only special cameras). |

---

## Section D — Trust, safety, and non-functionals

**Section title:** Section D — Trust, safety, and non-functionals  
**Section description:** Same 1–5 scale.

| # | Type | Question |
|---|------|----------|
| 14 | Linear scale 1–5 | A clear disclaimer (“research prototype, not a diagnosis”) is essential. |
| 15 | Linear scale 1–5 | A human clinician must always make the final decision. |
| 16 | Linear scale 1–5 | The system must not suggest treatments or medications. |
| 17 | Linear scale 1–5 | I would trust results more if the system shows how severity was calculated. |
| 18 | Linear scale 1–5 | Waiting 1–2 minutes for results on a demo server is acceptable. |
| 19 | Linear scale 1–5 | Patient images must be stored securely and only for approved research use. |

---

## Section E — Open ended

**Section title:** Section E — Open ended  

| # | Type | Question |
|---|------|----------|
| 20 | Paragraph | One feature this prototype **must** include: |
| 21 | Paragraph | One thing the system **must never** do: |
| 22 | Paragraph | Additional comments (optional): |

---

## Mapping to SRS (for analysis spreadsheet)

| Q | Primary requirements |
|---|----------------------|
| 4–7 | Motivation: FR-2, FR-3, FR-4, FR-5, FR-8 |
| 8 | FR-2.x |
| 9 | FR-3.x, NFR-4.4 |
| 10 | FR-4.x |
| 11 | FR-5.x, FR-8.x |
| 12 | FR-6.x |
| 13 | FR-1.x |
| 14–16 | FR-7.x, BR-1 |
| 17 | FR-4.2, NFR-4.4 |
| 18 | NFR-1.1 |
| 19 | NFR-3.x, FR-8.2 |

Recorded benchmark (Oct–Nov 2026, n=20): see `Requirements_Elicitation_Results.md`.

---

## After publishing

1. **Responses** → Link to Sheets (creates `Form Responses 1` tab).  
2. File anonymised CSV in repo: `Documenations/SRS/data/survey_responses_anonymised.csv` (TBD-7).  
3. Recompute §2.8.5 means and % agree; fix §2.8.2 role table to sum to n.