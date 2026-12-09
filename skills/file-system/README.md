# file-system skill

Agent entry point: `SKILL.md`. Full rules: `references/rules.md`. Everything is plain Markdown and scripts, so you can read and edit it.

The skill applies the four-zone file system to projects, records, names, and backups. It is advisory by default: it proposes paths and plans, and only moves or deletes files when the user approves the exact paths.

## Where it lives

```text
~/dev/personal/agentic/skills/file-system/
```

This repository is loaded directly in place by both Pi (`~/.pi/agent/settings.json` under `packages`) and Antigravity CLI (`~/.gemini/config/skills.json` pointing to `~/dev/personal/agentic/skills`). There is no copy step and no install script.

Do not copy this folder into `~/.pi/agent/skills/file-system`, `~/.agents/skills/file-system`, or `~/.gemini/config/skills/file-system`: a second copy collides with the same skill name.

- **Pi:** edit the files here and run `/reload`; force with `/skill:file-system <request>`; confirm the catalog entry with `/skill`.
- **Antigravity CLI:** edit the files here and start a new turn or session; invoke naturally or ask to apply `file-system`.
- A directory with a missing or malformed `description` is skipped by skill discovery.

## Edit

- Rule text: `references/rules.md`.
- Quick reference: `references/cheatsheet.md`; printable copy: `assets/cheatsheet.pdf`.
- Naming: `references/naming.md`.
- Tool guides: `references/zotero.md`, `references/syncthing.md`, `references/restic.md`, `references/smb.md`.
- Agent-facing workflow: `SKILL.md`.
- Templates: `templates/`.
- Scripts: `scripts/fs-audit.py`, `scripts/slug.py`.

Change the source (run `/reload` in Pi if active), then re-test with the prompts below. Rule changes follow the rule set itself: four-week freeze, one change at a time, failure point recorded in `journal/YYYY-MM-DD/friday-review.md` section 7. Update `references/rules.md` and `references/cheatsheet.md` together.

## Map

| File | Purpose |
| --- | --- |
| `SKILL.md` | Agent-facing trigger, paths, boundaries, workflow |
| `references/rules.md` | Full rule set |
| `references/cheatsheet.md` | One-page summary |
| `references/naming.md` | Names, case, character replacement |
| `references/zotero.md` | Metadata and notes sync, linked PDFs, iPad |
| `references/syncthing.md` | `files` and `inbox` sync |
| `references/restic.md` | Backup, retention, restore |
| `references/smb.md` | Read-only access to hub shares |
| `templates/` | Project README, AGENTS, archive, gitignore, Friday review |
| `scripts/fs-audit.py` | Read-only weekly audit |
| `scripts/slug.py` | Title-to-safe-path helper |
| `assets/cheatsheet.pdf` | Printable one-pager |

## Test

Static checks, from any directory:

```bash
SKILL=~/dev/personal/agentic/skills/file-system
python3 "$SKILL/scripts/fs-audit.py" --root "$HOME"      # read-only, human dashboard
python3 "$SKILL/scripts/fs-audit.py" --root "$HOME" --json
python3 "$SKILL/scripts/slug.py" "[Lux, 2001] Monte Carlo Particle Transport Methods.pdf"
```

Exercise the audit without touching home with a throwaway fixture:

```bash
mkdir -p tmp/fsfx/{inbox,dev/academic/demo,files/reference,private}
printf -- '---\nstatus: active\nnext: 2026-12-01 revise rod positions\n---\n' > tmp/fsfx/dev/academic/demo/README.md
python3 "$SKILL/scripts/fs-audit.py" --root tmp/fsfx
```

Suggested prompts for a new session:

1. “会议论文和会议 PPT 放哪？给我完整路径。”
2. “这门课的备课材料和成绩分别放哪？”
3. “帮我归档 `~/dev/academic/paper-1/`，先给计划，不要动手。”
4. Near miss: “改一下这个 Python 函数。” The skill should not load.

## Limits

- The skill does not move, delete, or sync files on its own.
- `archive`, `private`, and `data` are hub-only; not every device has them.
- `migration.md` is a machine-specific appendix and is not bundled here.
- The audit is a dashboard, not a backup verifier. Check restic separately.
- `scripts/fs-audit.py` reads `status` and `next` from YAML front matter only; a plain-line `next:` in prose counts as missing.
