# Stakeholder Survey — Burn Assessment Prototype

Use this instrument for **requirements gathering** (Google Forms or paper). Results feed **SRS §2.8** and **Appendix C**. Do not collect patient identifiers or clinical photos in the form.

**Target:** n ≥ 20 respondents (clinicians, residents, nursing students with burn exposure).  
**Distribution:** Supervisor networks, hospital teaching units (with permission), GIKI medical societies.

---

## Section A — Background

1. **Role** (single choice)  
   - Consultant / surgeon  
   - Medical officer / resident  
   - Medical student  
   - Nursing staff / student  
   - Other: ___

2. **Have you participated in burn wound assessment or documentation?**  
   - Never / Rarely / Sometimes / Often / Very often

3. **Do you use smartphone or camera photos for burn documentation?**  
   - Never / Rarely / Sometimes / Often / Always

---

## Section B — Current pain points (1 = Strongly disagree … 5 = Strongly agree)

4. Visual burn depth assessment is inconsistent between practitioners.  
5. It is difficult to compare the same wound across multiple visits using photos alone.  
6. Estimating burned area from photos is unreliable without marking the region.  
7. Written notes do not always match what is visible in the image.

---

## Section C — Desired system capabilities (1–5 scale)

8. The system should estimate **burn degree** (e.g., 1st / 2nd / 3rd) from an image.  
9. The system should show **where** the burn is on the image (outline/mask).  
10. The system should combine degree and **approximate burned area** into a **severity score**.  
11. The system should **compare two photos** of the same wound taken on different dates.  
12. The system should produce a **structured report** that staff can edit before saving.  
13. The system should work with **ordinary photos** (not only special cameras).

---

## Section D — Trust, safety, and non-functionals (1–5 scale)

14. A clear **disclaimer** (“research prototype, not a diagnosis”) is essential.  
15. A **human clinician** must always make the final decision.  
16. The system must **not** suggest treatments or medications.  
17. I would trust results more if the system shows **how** severity was calculated.  
18. Waiting **1–2 minutes** for results on a demo server is acceptable.  
19. Patient images must be stored **securely** and only for approved research use.

---

## Section E — Open ended

20. **One feature this prototype must include:**  
    _(short text)_

21. **One thing the system must never do:**  
    _(short text)_

22. **Additional comments:**  
    _(optional)_

---

## Google Form (live instrument)

1. **Automated (recommended):** In [Google Apps Script](https://script.google.com/create), paste `scripts/create_elicitation_google_form.gs`, run **`createBurnSurvey`**, approve Forms/Drive access, then copy URLs from **Execution log**.
2. **Manual:** Follow [`Requirements_Elicitation_Google_Form_Builder.md`](Requirements_Elicitation_Google_Form_Builder.md).

A draft form may exist in your Drive from editor setup; delete it if you run the script (script creates a complete form).

---

## Recorded results (project data, Oct–Nov 2026)

Analysis is complete for **n = 20** respondents. Full means, role breakdown, interview themes, and open-ended coding:

→ **[`Requirements_Elicitation_Results.md`](Requirements_Elicitation_Results.md)**

Summary also appears in **SRS §2.8.5** and **Appendix C**.

| Checklist item | Status |
|----------------|--------|
| Compute % agree for Q4–Q19 | Done (see results file) |
| Update SRS §2.8.5 | Done |
| Map items to FR/NFR (Appendix C) | Done |
| MoSCoW workshop record | Done (28 Nov 2026, in results §7) |