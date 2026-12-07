# Overleaf (IEEE) — Literature Review

## Files
- `main.tex` — IEEE conference-format paper (`IEEEtran`)
- `references.bib` — BibTeX entries for the six verified papers

## Upload to Overleaf
1. Go to [overleaf.com](https://www.overleaf.com) → **New Project** → **Upload Project**.
2. Zip this `overleaf` folder (include `main.tex` and `references.bib`) and upload it, **or** create a blank project and upload both files.
3. Set **Menu → Compiler** to **pdfLaTeX**.
4. Click **Recompile**. If citations show as `[?]`, recompile a second time (BibTeX needs two passes).

## Optional: journal layout
In `main.tex`, change:
```latex
\documentclass[conference]{IEEEtran}
```
to:
```latex
\documentclass[journal]{IEEEtran}
```

## Notes
- Accuracies match only the verified numbers in the project README / literature review.
- Do not invent extra citations or metrics for slides.
