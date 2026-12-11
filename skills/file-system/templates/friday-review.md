## Weekly Files Check (5–10 min)

Paste into today's centralized log (`<log_dir>/YYYY/YYYY-MM-DD.md`) on Friday.

### 1. Audit & Triage
- [ ] Run `uv run --no-project "$SKILL/scripts/fs.py" doctor`
- [ ] Run `fs.py triage` (with Agent manifest if busy) to clear `~/inbox`, Downloads, and Desktop
- [ ] Resolve any `*sync-conflict*` files in `~/inbox` or `~/files`

### 2. Projects & Labs
- [ ] Archive projects with `status: done`, missing `next`, or `next` overdue >30d via `fs.py archive`
- [ ] Delete or promote expired `~/dev/labs/` (30d TTL; `ws-*` 14d TTL) and `scratch/` (>7d)
- [ ] Run `fs.py leave` to confirm clean & pushed repositories

### 3. Backup & Drives
- [ ] Confirm latest restic snapshot is <48h old and disk free space >15%
- [ ] Sync secondary / travel external drive when back home (`restic copy` + `fs.py catalog rebuild` if needed)

### Notes
- Adjustments to make (update `references/rules.md`, `references/cheatsheet.md`, and `assets/cheatsheet.typ` together when changing rules):
