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

## Workflows (automation)

**Board URL:** [Skin Burn FYP — Roadmap (project #2)](https://github.com/users/MAK030504/projects/2)

GitHub does **not** expose an API or `gh` command to turn workflows on or off — only the project **⋯ → Workflows** UI. Below is the live state for this board (checked via GitHub API).

### Already enabled (no action needed)

| Workflow | Effect |
|----------|--------|
| **Item closed** | Card **Status** → **Done** when the issue/PR is closed |
| **Pull request merged** | Card → **Done** when a PR in the project is merged |
| **Pull request linked to issue** | Keeps PR ↔ issue links in sync on the board |
| **Item added to project** | New card → **Todo** (or your default) when added |
| **Auto-close issue** | Moving card to **Done** can close the issue |
| **Auto-add sub-issues to project** | Child issues added under a project item appear on the board |

These cover **merge/close → Done** and **sub-issues** without extra setup.

### You should enable once (≈1 minute)

| Workflow | Why |
|----------|-----|
| **Auto-add to project** | New issues/PRs in `MAK030504/Skin_Burn_Fyp` appear on the board automatically |

Steps:

1. Open [project #2](https://github.com/users/MAK030504/projects/2) → **⋯** (top right) → **Workflows**.
2. Click **Auto-add to project** (under default or auto-add list) → **Edit**.
3. **Repository:** `MAK030504/Skin_Burn_Fyp`.
4. **Filter:** `is:issue,is:open` (issues only) — or leave empty to add all new issues and PRs.
5. **Save and turn on workflow**.

*Note: GitHub Free allows **one** auto-add workflow per project.*

### Optional workflows

- **Auto-archive** — hide old **Done** cards after N days (keeps the board tidy).
- Duplicate **Auto-add** with filter `is:pr` if you want PRs on the board separately (Pro/Team: more auto-add slots).

### Team habits (required for automation to help)

1. **Collaborators** on the repo: **Settings → Collaborators** (Read = view board; Write = move cards).
2. PR description includes **`Closes #12`** (or `Fixes #N`) so merge closes the issue → **Item closed** / **PR merged** moves the card to **Done**.
3. Move cards to **In progress** / **In review** yourself (GitHub does not auto-detect “PR opened” for every template).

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