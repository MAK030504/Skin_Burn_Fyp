# GitHub project board (Trello-style)

Use **GitHub Projects** on [MAK030504/Skin_Burn_Fyp](https://github.com/MAK030504/Skin_Burn_Fyp) as a Kanban board. Issues **#2–#43** are already written to match `Next_Steps.md` and the 14-week roadmap.

## Quick start (recommended)

1. **Grant Projects API access** (once per machine):

   ```powershell
   gh auth refresh -s project,read:project
   ```

   Approve in the browser when prompted.

2. **Create the board and attach all issues:**

   ```powershell
   cd D:\Skin_Burn_Fyp
   .\scripts\setup_github_project_board.ps1
   ```

3. Open the board URL printed at the end, switch view to **Board**, and arrange columns (see below).

## Manual setup (no CLI)

1. Open [github.com/MAK030504/Skin_Burn_Fyp](https://github.com/MAK030504/Skin_Burn_Fyp) → **Projects** → **New project**.
2. Choose **Board** (not Table).
3. Name: **Skin Burn FYP — Roadmap**.
4. **Link repository:** `MAK030504/Skin_Burn_Fyp`.
5. **Add items** → **Add items from repository** → select open issues (or filter by prefix `[segment]`, `[app]`, etc.).
6. Under **Status** (or add a **Single select** field), use Trello-like columns:

   | Column | What goes here |
   |--------|----------------|
   | **Backlog** | Not started |
   | **Ready** | Defined, unblocked |
   | **In progress** | Someone is actively working |
   | **In review** | PR open |
   | **Done** | Merged or closed issue |

7. Optional **Group by:** `Status`. **Sort:** Priority or manual drag.

## How this maps to Trello

| Trello | GitHub |
|--------|--------|
| Board | Project (Board layout) |
| Card | Issue or PR |
| List | Status column on the project |
| Labels | Issue labels + `[segment]` / `[app]` title prefixes |
| Checklist | Issue task list or child issues |
| Assignee | Issue assignee |
| Due date | Project **Date** field or milestone |

## Suggested workflows (Settings → Workflows)

Enable built-in automations so the board stays current:

- **Auto-add to project:** issues from this repo → add to **Skin Burn FYP — Roadmap** (optional).
- **Item closed** → move **Status** to **Done**.
- **Pull request merged** → move linked issue to **Done**.

## Issue lanes (existing titles)

Issues are grouped by prefix for filtering on the board:

| Prefix | Roadmap area |
|--------|----------------|
| `[pipeline]` / `[classify]` | Classification baseline & gold retrain |
| `[segment]` | Mask audit + U-Net pipeline |
| `[severity]` | Degree + area score |
| `[recovery]` | Paired visits |
| `[report]` | VLM / template reporting |
| `[app]` | API + UI prototype |
| `[eval]` | Metrics write-up & edge cases |
| `[docs]` | Repository documentation |

Closed issues (**#2–#4**, **#47–#50**) = already done; drag to **Done** when you import them.

## Links

- [Issues](https://github.com/MAK030504/Skin_Burn_Fyp/issues)
- [Pull requests](https://github.com/MAK030504/Skin_Burn_Fyp/pulls)
- Build order: [`Next_Steps.md`](Next_Steps.md)
- Week plan: `README.md` §12