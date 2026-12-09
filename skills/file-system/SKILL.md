---
name: file-system
description: "Apply the four-zone file system (inbox, dev, files, archive) plus a private vault to organize projects, records, file names, and backups. Use when the user asks where a file, folder, or project belongs (放哪, 归档, 命名, 路径), how to name or structure folders, how to create or archive a project, how to run the weekly Friday file audit, or how to set up Syncthing, restic, SMB, or Zotero for this system. Bundles the full rules, a naming guide, templates, and a read-only audit script."
---

# File System

Apply this rule set; do not invent a new layout. The four zones are `~/inbox`, `~/dev`, `~/files`, plus `~/archive` and `~/private`, which exist on the hub only.

## Resolve bundled files

The agent's skill catalog reports the absolute path of this skill. Call its directory `$SKILL`. The working directory is the user's project, not the skill directory, so pass `$SKILL` as an absolute path in every command:

```bash
SKILL="<the absolute directory reported for file-system>"
python3 "$SKILL/scripts/fs-audit.py" --root "$HOME"
```

Read `$SKILL/references/rules.md` before a structural change. Read `$SKILL/references/cheatsheet.md` for a quick lookup. Copy templates from `$SKILL/templates/`. Never invent a rule that is not in these files. In sandboxed shells (such as Antigravity CLI), reading paths outside the active workspace—including scanning `$HOME` with `fs-audit.py`—may require running outside the sandbox with user approval.

## Boundaries

- Inspect first. Do not move, rename, delete, archive, or sync files without explicit approval.
- Never write to `~/files`, `~/archive`, `~/private`, or another project's repository without permission.
- Do not run `restic`, Syncthing, SMB, or Zotero changes, and do not print private file contents, without approval.
- Do not edit the rule set, `references/`, or `scripts/` unless the user asks to change the system. Rule changes follow the four-week freeze and one-change-per-week rule in `references/rules.md`.
- If the user asks for a plan, return a plan with exact paths. If they ask to execute, restate the paths, get confirmation, then act.

## Workflow

1. **Inspect the actual tree.** Use the shell and file-read tools. Determine OS, `$HOME`, whether `~/inbox`, `~/dev`, `~/files` exist, and which projects are present. Do not assume paths and do not infer structure from a template.
2. **Classify.**
   - Active, editable, has a next action → `~/dev/<area>/<project>/`
   - Record or reference, no next action → `~/files/<purpose>/<collection>/`
   - Unclassified → `~/inbox`
   - Done or no next action → `archive` (hub only)
   - Sensitive records or student data → `private` (hub only)
3. **Name.** Read `$SKILL/references/naming.md`. Lowercase ASCII, hyphens, ISO dates; no spaces, brackets, Chinese, or status words. Conferences: `~/files/academic/conferences/<year>-<acronym>/`, with the city only as a qualifier. Teaching: `~/dev/academic/course-<id>/` for material and `~/files/academic/courses/<year>-<season>-<id>-<name>/` for records; student data goes to `private`. To convert a title to a path, run `python3 "$SKILL/scripts/slug.py" "<title>"`.
4. **Create only what is needed.** One file: no folder. Several files for one event, course, or project: one folder. `~/files` stops at three levels; add a prefix instead of a fourth level. No empty folders.
5. **Use the templates.** New project: `$SKILL/templates/project-README.md`, `$SKILL/templates/AGENTS.md`, `$SKILL/templates/gitignore.txt`. Archive: `$SKILL/templates/ARCHIVED.md`. Weekly review: `$SKILL/templates/friday-files.md`. Copy a template, fill the copy, and leave the template unchanged.
6. **Audit.** Run `python3 "$SKILL/scripts/fs-audit.py" --root "$HOME"` for the human dashboard, or add `--json` to read fields in code. It is read-only, uses only the Python 3 standard library, and needs no setup; use `uv run python` instead when the user prefers `uv`. It reports inbox age, missing README or `next`, dirty, unpushed, or behind repositories, `scratch/` age, sync conflicts, and disk. Propose the smallest set of fixes, not all of them.
7. **Tool-specific work.** Read only the guide you need:
   - `$SKILL/references/zotero.md` — metadata and notes, linked PDFs, iPad promote and demote
   - `$SKILL/references/syncthing.md` — `files` and `inbox` sync
   - `$SKILL/references/restic.md` — backup and restore
   - `$SKILL/references/smb.md` — read-only access to `archive`, `private`, `data`

## Core rules

- One canonical copy; other locations are pointers or read-only exports.
- `~/dev/<area>/<project>` is a Git repository whose `README.md` carries `status` and `next`.
- `~/files` holds records and reference, not active drafts.
- `~/inbox` is flat and cleared within 7 days.
- Archive whole projects, never individual files.
- Leave every device clean: commit, push, sync.
- Names: lowercase ASCII, hyphens, `YYYY-MM-DD`; no `final`, `new`, `old`, `copy`, `v2`, `(1)`.

## Output

State what you inspected, the proposed paths, and what you did not change. If you changed files, list each move, create, or delete with its verification. If you only planned, say so. Do not claim a run, a commit, or a backup unless it happened.
