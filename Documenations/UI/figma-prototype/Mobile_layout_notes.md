# Mobile layout (390×844)

Evaluator **web** UI adapted for phone-sized viewports. SRS v1.0 primary target remains desktop (≥1280px); mobile frames support demos, responsive behaviour, and optional Figma exports.

## Preview in browser

```powershell
cd Documenations\UI\figma-prototype
python -m http.server 8765
```

| Mode | URL |
|------|-----|
| Responsive (resize window or DevTools **390×844**) | `http://127.0.0.1:8765/?export=1#results` |
| Fixed mobile frame (Figma capture) | `http://127.0.0.1:8765/?export=1&mobile=1#login` |

Replace hash: `login`, `disclaimer`, `dashboard`, `new-assessment`, `processing`, `results`, `recovery`, `report`, `history`, `errors`.

## Screen-by-screen (mobile)

| # | Screen | Mobile layout |
|---|--------|----------------|
| 01 | Login | Full-height gradient; card full width with 16px margin |
| 02 | Disclaimer | Single column modal; full-width actions stacked |
| 03 | Dashboard | CTAs stacked; stat cards 1 column |
| 04 | New assessment | Upload zone then form stack |
| 05 | Processing | Stepper + full-width button |
| 06 | Results | Image then metric cards stack |
| 07 | Recovery | Visit A → delta/trend → Visit B (vertical) |
| 08 | Report | Field list then editable narrative |
| 09 | History | Horizontally scrollable table (compact text) |
| 10 | Errors | Alert cards 1 column |

## Figma

1. Create page **Mobile 390×844**.
2. Capture each URL with `?export=1&mobile=1&screen=<id>` (or hash) via html.to.design / Figma MCP.
3. Name frames `M01 — Login` … `M10 — Errors`.

## CSS

- Breakpoints: `900px` (stack grids), `480px` (touch-friendly spacing, full bleed).
- `body.mobile-preview`: fixed 390px canvas for exports.