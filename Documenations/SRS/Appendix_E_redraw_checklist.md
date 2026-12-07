# Appendix E — Google Doc / draw.io redraw checklist

| Figure | Tool | Action |
|--------|------|--------|
| **E.1** | **PlantUML** [`Appendix_E_plantuml_usecase.puml`](Appendix_E_plantuml_usecase.puml) | Stick-figure actors + ovals. Keep «include» Upload→Disclaimer and Compare→Browse history. **Do not use Mermaid for E.1.** |
| **E.2** | Mermaid in [`Appendix_E_mermaid_source.md`](Appendix_E_mermaid_source.md) | Solid runtime flows + dotted offline datasets line. |
| **E.3** | Mermaid (same file) | **2.0 → 3.0** classify then segment; **P1 ⇢ P3** dotted = image to segment; **D3/D4 → 4.0** severity; **5.0 → 6.0** recovery into report. |
| **E.4** | Mermaid (short names: Wound, Visit, Assess, ModelRun, ReportRev) | Re-export **SVG** or PNG at **2×** if labels clip. Add caption mapping short names to §6.1 entities. |

## SRS text must match E.3 (sync Google Doc prose if copied earlier)

- **FR-9.1:** preprocess → classify → segment → …
- **§4** opening note: §4.2 / §4.3 section numbers ≠ runtime order
- **§4.10:** classify before segmentation in stimulus/response (aligned with FR-9.1)
- **FR summary:** FR-2 and FR-3 depend on FR-1; severity (FR-4) uses both
- **§2.1** system context diagram shows classify → segment

## Export

1. E.1: plantuml.com → PNG/SVG  
2. E.2–E.4: mermaid.live → PNG/SVG  
3. Replace images in the [Google Doc](https://docs.google.com/document/d/1G1Cv823HUKXE1kXGOoNEGu1w34x44SbjGUhKejjk3ps/edit) Appendix E  