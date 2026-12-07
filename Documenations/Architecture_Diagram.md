# System architecture diagrams

Use these for the SRS (§2.1), title defence slides, and the viva.

| Figure | Tool | Source |
|--------|------|--------|
| **Panel-style architecture** (compact; no offline-datasets cloud) | **PlantUML** | [`Architectural_Diagram_plantuml.puml`](Architectural_Diagram_plantuml.puml) → `tools/_srs_diagrams/Architectural_Diagram_Burn_FYP.png` |
| Layered / sequence / deployment | Mermaid | sections below → [mermaid.live](https://mermaid.live) |

**Export (Mermaid):** paste one block at a time → **Actions → Export** (SVG or PNG at 2× if text is small).

**Legend**

| Style in diagrams | Meaning |
|-------------------|---------|
| Solid boxes | Planned product components |
| `(implemented)` | Exists in this repo today |
| Dashed borders | Offline / batch only (not in the live upload path) |

Related SRS figures: context DFD (E.2), level-1 DFD (E.3), ER (E.4) in [`SRS/Appendix_E_mermaid_source.md`](SRS/Appendix_E_mermaid_source.md).

---

## 1. Recommended — layered architecture (slides + report)

Shows client–server layout, AI modules, and storage. Matches `README.md` §5.2 and SRS §2.1.

```mermaid
flowchart TB
    subgraph users["External actors"]
        CL["Clinician / evaluator"]
        ST["Supervised student"]
        AD["Administrator (project team)"]
    end

    subgraph client["Presentation layer (planned)"]
        WEB["Web client\nupload · history · mask overlay · report review"]
    end

    subgraph app["Application layer (planned)"]
        API["Backend API — FastAPI + Uvicorn\nauth (prototype) · orchestration · OpenAPI /docs"]
        LOG["Logging · run metrics · disclaimers"]
    end

    subgraph ai["AI processing layer"]
        direction TB
        PRE["1. Validate & preprocess"]
        CLS["2. Classify burn degree\nResNet / EfficientNet (implemented trainer)"]
        SEG["3. Segmentation — U-Net family (planned)"]
        SEV["4. Severity — degree + mask area formula (planned)"]
        REC["5. Recovery — paired-visit comparison (planned)"]
        VLM["6. VLM report draft — BLIP-family + templates (planned)"]
        PRE --> CLS --> SEG --> SEV
        SEG --> REC
        SEV --> VLM
        REC --> VLM
    end

    subgraph data["Data layer (planned)"]
        DB[("Assessment store\nSQLite dev / PostgreSQL demo\nWound · Visit · Assessment · Report")]
        OBJ[("Model artifacts\n checkpoints · configs · manifests")]
    end

    subgraph offline["Offline ML engineering (implemented)"]
        DS["Public datasets under datasets/"]
        BP["pipeline/ burnpipe\n train · evaluate · predict · baselines"]
        RUNS["runs/ — frozen splits · metrics.json"]
        DS -.-> BP --> RUNS
        RUNS -. "weights & manifest" .-> OBJ
    end

    CL --> WEB
    ST --> WEB
    AD --> API
    WEB <-->|HTTPS| API
    API --> PRE
    VLM --> API
    API --> DB
    SEG --> DB
    CLS --> DB
    API --> LOG
    OBJ --> SEG
    OBJ --> CLS
```

**Caption suggestion:** *Figure X — Logical architecture of the burn severity assessment and recovery monitoring prototype. Dashed offline path: dataset preparation and training; solid path: intended runtime assessment workflow.*

---

## 2. Runtime request path (sequence-style)

Use when the panel asks “what happens when someone uploads a photo?”

```mermaid
sequenceDiagram
    actor U as Clinician
    participant B as Web browser
    participant A as FastAPI backend
    participant P as AI pipeline
    participant D as Database

    U->>B: Select burn image (+ optional wound_id)
    B->>A: POST /assess (multipart image)
    A->>A: Validate format, size, disclaimer ack
    A->>P: preprocess → classify → segment → severity
    alt Prior visit exists for wound_id
        A->>D: Load previous mask / metrics
        P->>P: Recovery comparison
    end
    P->>P: Build structured fields → VLM draft text
    P-->>A: mask, degree, severity, recovery, draft report
    A->>D: Persist visit + assessment + report revision
    A-->>B: JSON + overlay assets
    B-->>U: Visualize · accept / edit report
```

---

## 3. AI pipeline modules (implementation status)

Aligns with SRS FR-9.1 (classify → segment) and `pipeline/README.md`.

```mermaid
flowchart LR
    subgraph impl["In repo now"]
        M1["Manifest & dedup\nburnpipe/manifest.py"]
        M2["Degree classifier train/eval/predict\nburnpipe/engine.py"]
        M3["Yadav BIP_US SVM baseline\npipeline/baselines/"]
        M4["Embedding / fine-tune benchmarks\npipeline/baselines/"]
    end

    subgraph next["Roadmap — same config-driven layout"]
        N1["Segmentation trainer"]
        N2["Severity function (documented formula)"]
        N3["Recovery on paired masks"]
        N4["VLM reporting from fields only"]
        N5["FastAPI wrapping predict path"]
    end

    M1 --> M2
    M2 --> N1 --> N2
    N2 --> N3
    N2 --> N4
    N4 --> N5
```

---

## 4. Deployment view (academic demo)

Not hospital production. Bind `0.0.0.0:$PORT` on cloud VMs (e.g. Render).

```mermaid
flowchart TB
    U["Evaluators on campus / VPN"] -->|HTTPS| LB["Reverse proxy / TLS\nnginx or platform edge"]
    LB --> APP["Web service container\nFastAPI + static frontend"]
    APP --> GPU["CPU inference OK for demo;\nGPU optional for speed"]
    APP --> DB[("Managed PostgreSQL or SQLite file\n persistent disk if needed")]
    APP --> STORE[("Object storage or disk\n model weights, run logs")]

    DEV["GIKI Linux workstation\nRTX GPU"] -. "train · export checkpoints" .-> STORE
```

---

## 5. Simple one-slide variant

If you only need one box diagram on a crowded slide:

```mermaid
flowchart LR
    U[User] --> FE[Web UI]
    FE --> API[FastAPI]
    API --> AI[PyTorch pipeline\nclassify · segment · severity · recovery · VLM]
    AI --> DB[(Wound history DB)]
    DB --> API
    API --> FE
```

---

## What to pick

| Audience | Use figure |
|----------|------------|
| Title defence / architecture slide | **§1** (layered) or **§5** (minimal) |
| SRS §2.1 product perspective | **§1** + pointer to Appendix E.2 |
| Viva “upload flow” | **§2** |
| Mid-year progress (honest scope) | **§3** |
| Deployment / NFR discussion | **§4** |