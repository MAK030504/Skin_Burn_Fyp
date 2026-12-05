# Appendix E — Google Doc / draw.io redraw checklist

Use this when updating the **four PNG figures** in the [SRS Google Doc](https://docs.google.com/document/d/1G1Cv823HUKXE1kXGOoNEGu1w34x44SbjGUhKejjk3ps/edit) so they match `Software_Requirements_Specification.md` (Mermaid source).

| Figure | File (local export reference) | Changes to apply |
|--------|--------------------------------|------------------|
| **E.1** Use case | `tools/_srs_diagrams/E1_use_case.png` | Add dashed **«include»** from **Compare two visits of one wound** → **Browse wound history** (keep existing **Upload** → **Acknowledge disclaimer**). |
| **E.2** Context DFD | `E2_dfd_context.png` | Add **Supervised student** (burn image in; degree, mask, severity out). Add dotted arrow **Public research datasets** → system labeled *training images and labels (offline development only)*. Clinician flow: include *acceptance* on inbound data. Admin: *retention settings* in; *run metrics* out. |
| **E.3** Level-1 DFD | `E3_dfd_level1.png` | **Reorder:** 1 preprocess → **2 segment** → **3 classify on masked region** (not parallel classify/segment). Draw arrow **5 recovery comparison** → **6 report fields + draft text**. Keep **Assessment store** feeds step 5 and receives writes from 2–4 and 6. |
| **E.4** ER | `E4_er.png` | **WOUND** entity: only `wound_id` (PK) and `created` — remove a separate `pseudonymous` attribute (the ID itself is pseudonymous). |

## Export

1. Render Mermaid from the repo (GitHub preview on `Software_Requirements_Specification.md` Appendix E, or [mermaid.live](https://mermaid.live)).
2. Or redraw in draw.io / StarUML using the tables above.
3. Replace images under **Appendix E** in the Google Doc; export PDF for submission.

## Related SRS text (already updated in repo)

- §3.1 processing steps  
- FR-9.1 pipeline order  
- §4.10 stimulus/response (segment before classify)  
- Functional summary dependencies (FR-3 before FR-2)  