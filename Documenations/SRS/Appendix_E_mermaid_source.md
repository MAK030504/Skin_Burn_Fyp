# Appendix E — diagram source code

| Figure | Tool | File / section |
|--------|------|----------------|
| **E.1** Use case | **PlantUML** (stick-figure actors) | [`Appendix_E_plantuml_usecase.puml`](Appendix_E_plantuml_usecase.puml) → [plantuml.com](https://www.plantuml.com/plantuml/uml/) |
| **E.2** Context DFD | Mermaid | below |
| **E.3** Level-1 DFD | Mermaid | below |
| **E.4** ER model | Mermaid (short entity names) | below — export **SVG** or PNG at **2×** zoom if labels clip |

Mermaid Live: [mermaid.live](https://mermaid.live) — paste one block at a time, **Actions → Export**.

---

## E.2 Context DFD (level 0)

```mermaid
flowchart LR
    U["Clinician / evaluator"] -- "burn image, wound_id, report edits, acceptance" --> P(("0. Burn Severity Assessment and Recovery Monitoring System"))
    P -- "degree, mask, severity, recovery trend, draft report" --> U
    ST["Supervised student"] -- "burn image" --> P
    P -- "degree, mask, severity" --> ST
    AD["Administrator"] -- "model weights, configs, retention settings" --> P
    P -- "logs, run metrics" --> AD
    DS["Public research datasets"] -. "training images and labels offline only" .-> P
```

---

## E.3 Data-flow diagram (level 1)

Matches **FR-9.1** runtime **control order**: preprocess → **classify** → **segment** → severity → recovery (if linked) → report. Process **3.0** still reads the preprocessed image; it runs only after **2.0** completes.

```mermaid
flowchart TD
    IMG[/D1: Burn image + optional wound_id/] --> P1["1.0 Validate and preprocess"]
    P1 -->|D2: Normalized image| P2["2.0 Classify burn degree"]
    P2 -->|D3: Degree class + confidence| P3["3.0 Segment burn region"]
    P1 -.->|D2| P3
    P2 -->|D3| P4["4.0 Severity formula"]
    P3 -->|D4: Mask + area %| P4
    P3 -->|D4| P5["5.0 Recovery comparison"]
    DB[(D5: Assessment store)] -->|Prior visit metrics| P5
    IMG -.->|wound_id| P5
    P4 -->|D6: Severity score| P6["6.0 Report fields + draft text"]
    P2 -->|D3| P6
    P5 -->|D7: Recovery trend| P6
    P6 --> R[/D8: Results + editable draft report/]
    P2 --> DB
    P3 --> DB
    P4 --> DB
    P6 --> DB
```

---

## E.4 Entity-relationship diagram

Short entity names avoid Mermaid label truncation (`WOUNE`, `ASSESSMEN`, etc.). Meanings match §6.1.

```mermaid
erDiagram
    Wound ||--o{ Visit : has
    Visit ||--|| Assess : produces
    Assess }o--|| ModelRun : uses
    Assess ||--o{ ReportRev : has
    Wound {
        string wound_id PK
        date created
    }
    Visit {
        string visit_id PK
        string wound_id FK
        datetime taken_at
        string image_path
    }
    Assess {
        string assessment_id PK
        string visit_id FK
        string degree
        float confidence
        int mask_pixels
        float area_percent
        float severity
        string model_run_id FK
    }
    ModelRun {
        string model_run_id PK
        string backbone
        string checkpoint
        string manifest
    }
    ReportRev {
        string revision_id PK
        string assessment_id FK
        text body
        bool accepted_by_reviewer
        datetime saved_at
    }
```

**Legend for submission (caption under figure):** Assess = Assessment; ModelRun = MODEL_RUN; ReportRev = REPORT_REVISION.

---

## §2.1 System context diagram (runtime pipeline order)

Use for SRS §2.1 / title defence when reviewers ask how the system fits together. **Runtime order:** preprocess → classify → segment → severity → recovery → report.

```mermaid
flowchart TD
    U[Clinician / evaluator] --> B[Web browser]
    B <-->|HTTPS| API[Backend API FastAPI]
    subgraph runtime["AI pipeline (PyTorch + VLM)"]
        direction TB
        PR[Preprocess] --> CL[Classify degree]
        CL --> SG[Segment burn region]
        SG --> SV[Severity · recovery · VLM report]
    end
    API --> PR
    SV --> API
    API <--> DB[(Assessment store\nSQLite / PostgreSQL)]
    DS[Public research datasets] -. offline training only .-> runtime
```

---

## E.1 — do not use Mermaid for submission

Mermaid flowcharts draw actors as boxes, not UML stick figures. Use PlantUML (`Appendix_E_plantuml_usecase.puml`) for E.1 only.