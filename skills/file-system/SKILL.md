---
name: file-system
description: "Apply the four-zone file system (inbox, dev projects & labs, files library with offline archive catalog, private vault) plus multi-drive backups and centralized daily logs. Use when the user asks where a file, folder, or project belongs (放哪, 归档, 命名, 路径), how to name or triage files, how to create or archive a project or lab, how to run health/pre-leave checks, how to draft or query centralized daily logs, or how to configure Syncthing, restic multi-drive backups, Zotero, encrypted vaults, or SMB. Bundles rules, templates, and a unified uv-runnable CLI (scripts/fs.py)."
compatibility: Requires uv on PATH to run scripts/fs.py (stdlib-only Python 3.11+); stop and ask the user before any fallback if uv is missing.
---

# File System

Apply this rule set; do not invent a competing taxonomy. The four active zones follow **sync, versioning, and security boundaries**:

- `~/inbox` — unsorted staging and short-lived drops.
- `~/dev` — formal Git projects and lightweight `labs/`.
- `~/files` — personal reference library and auto-generated `_catalog/`.
- `~/private` — sensitive vault on hub, encrypted travel drive, or encrypted container.

Cold `archive/` and `data/` live on the hub or external drives.

## Resolve bundled files & CLI

The skill catalog reports the absolute path of this skill; call its directory `$SKILL`. Run all CLI commands with `uv` using `$SKILL` as an absolute path without `cd`ing into the skill directory. Check `command -v uv` first; if `uv` is absent, stop and ask the user before falling back:

```bash
SKILL="<absolute directory reported for file-system>"
uv run --no-project "$SKILL/scripts/fs.py" doctor
```

Read `$SKILL/references/cheatsheet.md` for a quick lookup and `$SKILL/references/rules.md` before any structural decision. In sandboxed shells (such as Antigravity CLI), inspecting `$HOME` or external drives outside the active workspace may require running outside the sandbox with user approval.

## Boundaries

- **Inspect first, act on approval.** Do not move, rename, delete, archive, or sync files without explicit approval of the exact paths or manifest.
- **Agent red lines:**
  - Never write to `~/files`, `~/private`, `archive/`, or another project's repository without permission.
  - Never print `~/private` file contents.
  - Never run `restic`, Syncthing, SMB, or Zotero mutations without approval.
- **Coding/writing workflow (Git-first):** Inside an active `~/dev/<area>/<project>/` where the user assigned a task, edit `src/`, `assets/`, and tests directly on a Git branch or `.worktrees/<task>/` so the human reviews via `git diff`. Reserve `output/` for rebuildable deliverables (PDFs, submission bundles).
- **Governance clerk role:** Propose batch JSON manifests for `triage --apply`, draft centralized daily log snippets via `log draft`, and preview archives via `archive --dry-run`. Do not silently overwrite `next:` or write directly into centralized logs without confirmation.

## Workflow

1. **Inspect the actual tree.** Check OS, `$HOME`, `~/.config/file-system/config.json` (if present), and existing folders. Never assume unmigrated directories already exist.
2. **Classify.**
   - Sensitive personal, financial, legal, or student data → `private` (never Git, `~/files`, or office devices).
   - Active code, paper, or course needing Git history → `~/dev/<area>/<project>/`.
   - Quick script, short experiment, or multi-repo workspace → `~/dev/labs/` (no Git/README ceremony).
   - Reference, event/course bundle, template, or slow-changing non-code doc → `~/files/<purpose>/<collection>/` (≤ 3 levels).
   - Unsure → `~/inbox`.
3. **Name & slug.** Read `$SKILL/references/naming.md` when needed. Use lowercase ASCII, hyphens, and ISO dates (`YYYY-MM-DD`). Avoid spaces, non-ASCII characters, and status words such as `final`, `v2`, or `(1)`. Run `uv run --no-project "$SKILL/scripts/fs.py" slug "<title>"`.
4. **Use the unified CLI (`scripts/fs.py`).**
   - **Health & naming check:** `fs.py doctor` (add `--json`, `--check-naming`, or `--role office`).
   - **Pre-leave gate:** `fs.py leave`.
   - **Create:** `fs.py new project <area> "<title>" --dry-run` or `fs.py new lab "<title>" [--ws] --dry-run`.
   - **Batch inbox triage:** `fs.py triage --json` (read-only) → propose plan → after approval, `fs.py triage --apply <manifest.json> [--dry-run]`.
   - **Archive + hot catalog:** `fs.py archive <project> --target <archive_root> --reason done --outcome "..." --clean-ephemeral --dry-run`.
   - **Offline archive search:** `fs.py catalog search "<query>"` or `fs.py catalog rebuild --archive-root <path>`.
   - **Centralized daily log:** `fs.py log draft` (git commit summary) or `fs.py log query "#<slug>"`.
5. **Tool-specific guides (read only what applies).**
   - `$SKILL/references/zotero.md` — metadata/notes sync, ZotMoov linked PDFs, iPad promote/demote
   - `$SKILL/references/syncthing.md` — `files` and `inbox` sync, `.stignore`, versioning & conflicts
   - `$SKILL/references/restic.md` — multi-external-drive & travel-drive backup, restore, optional future cloud
   - `$SKILL/references/storage-and-vault.md` — travel drive layout, Cryptomator/gocryptfs vault, optional read-only SMB

## Five Red Lines

Apply these non-negotiable governance rules across every device:

1. New paths use lowercase ASCII, hyphens, and `YYYY-MM-DD`. Keep readable or Chinese display names inside file content or READMEs.
2. Never put `~/dev` or `~/Zotero` inside Syncthing, because concurrent sync corrupts `.git` repositories and Zotero's SQLite database.
3. Never put `~/private` or student grades inside Git, `~/files`, or office machines.
4. Sync is not backup: sync propagates accidental deletions and corruption immediately, so protect core data with multi-drive `restic` snapshots.
5. Keep one canonical copy, use pointers or read-only exports elsewhere, and rename intentional forks.

## Output

Report what was inspected, the exact proposed paths/commands (or `--dry-run` preview), and what was not changed. If changes were approved and executed, list each create/move/archive/delete with verification. Never claim a backup, push, or archive unless it actually ran.
