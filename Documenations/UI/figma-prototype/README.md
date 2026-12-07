# UI prototype → Figma

This folder is a **clickable 10-screen prototype** aligned with SRS **FR-1…FR-9** (see labels on screen). Use it as source material for Figma (HTML import or Figma MCP canvas writes).

## Run locally

From repo root:

```powershell
cd Documenations\UI\figma-prototype
python -m http.server 8765
```

Open **http://localhost:8765/** (use a local server so sample images load).

- Left sidebar jumps between all frames.
- Add `?export=1` to hide the sidebar when screenshotting: `http://localhost:8765/?export=1#results`
- **Mobile mock (390×844):** `?export=1&mobile=1#results` — see [`Mobile_layout_notes.md`](Mobile_layout_notes.md)

## Import into Figma

1. **html.to.design** (Chrome extension): capture each screen at 1440px width; paste into Figma as editable layers.
2. **Screenshots**: `?export=1#login`, `#disclaimer`, … `#errors` — place on 1200×720 frames named like the SRS table.
3. **Handoff**: use this HTML as the single source for copy, FR IDs, and layout.

## Screen list

| Hash | Frame name |
|------|------------|
| `login` | 01 — Login |
| `disclaimer` | 02 — Disclaimer |
| `dashboard` | 03 — Dashboard |
| `new-assessment` | 04 — New assessment |
| `processing` | 05 — Processing |
| `results` | 06 — Results |
| `recovery` | 07 — Recovery compare |
| `report` | 08 — Report review |
| `history` | 09 — History |
| `errors` | 10 — Errors & edge cases |

## Figma MCP (Cursor)

1. **Settings → Tools & MCP** → **Connect** next to **Figma** → **Allow access**.
2. If the marketplace plugin fails to install, ensure `~/.cursor/mcp.json` includes `"figma": { "url": "https://mcp.figma.com/mcp" }`, then reload Cursor.
3. In chat, share your **Figma file URL** (or ask the agent to create a new file) and reference this prototype for the 10 frames.