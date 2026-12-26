# file-system skill

Agent entry point: `SKILL.md`. Full rules: `references/rules.md`. Unified CLI: `scripts/fs.py` (stdlib-only Python 3.11+, invoked via `uv`).

This skill implements a modern four-zone file system built around **infrastructure boundaries**, **centralized chronological logs**, **multi-drive / travel-drive backups**, and **Git-first AI Agent collaboration**:

- `inbox` — unsorted staging and short-lived drops
- `dev` — formal Git projects and lightweight `labs/`
- `files` — personal library and offline archive `_catalog/`
- `private` — sensitive vault

It is advisory by default: it inspects first, proposes exact paths or `--dry-run` plans, and only creates, moves, deletes, or archives files after explicit user confirmation.

## Where it lives

```text
~/dev/personal/agentic/skills/file-system/
```

Loaded directly in place by Pi via `~/.pi/agent/settings.json` under `packages` and by Antigravity CLI via `~/.gemini/config/skills.json`. Do not copy this directory into `~/.pi/agent/skills/file-system`, `~/.agents/skills/file-system`, or `~/.gemini/config/skills/file-system`.

- **Pi:** edit here and run `/reload`; invoke with `/skill:file-system <request>`.
- **Antigravity CLI:** edit here and start a new turn or session.

## Map

| File | Purpose |
| --- | --- |
| `SKILL.md` | Agent trigger, boundaries, CLI routing, workflow |
| `references/rules.md` | Full rule set |
| `references/cheatsheet.md` | One-page summary |
| `references/naming.md` | Naming rules, character replacement table (synced with `fs.py slug`) |
| `references/zotero.md` | Metadata/notes sync, ZotMoov linked PDFs, iPad promote/demote |
| `references/syncthing.md` | `files` and `inbox` sync, versioning, conflicts |
| `references/restic.md` | Multi-external-drive & travel-drive backup, restore, optional cloud |
| `references/storage-and-vault.md` | External/travel drives, Cryptomator/gocryptfs vault, optional SMB |
| `templates/` | `project-README.md`, `AGENTS.md`, `ARCHIVED.md`, `daily-log.md`, `friday-review.md`, `gitignore.txt`, `config.example.json` |
| `scripts/fs.py` | Unified stdlib-only CLI (`doctor`, `leave`, `new`, `slug`, `triage`, `archive`, `catalog`, `log`) |
| `scripts/test_fs.py` | Automated `unittest` suite for `scripts/fs.py` |
| `assets/cheatsheet.typ` | Typst source for the printable one-pager |
| `assets/cheatsheet.pdf` | Compiled printable one-pager |

## Optional per-device config

Copy `templates/config.example.json` to `~/.config/file-system/config.json` to configure per-device `role` (`hub`, `personal`, or `office`), `archive_root`, `log_dir`, and `restic_log`. All CLI subcommands still work without a config file.

## Test & Verify

Requires `uv` on `PATH`:

```bash
SKILL="$HOME/dev/personal/agentic/skills/file-system"

# Run automated unit tests (hermetic, uses temp directories)
uv run --no-project "$SKILL/scripts/test_fs.py" -v

# Syntax check without bytecode
uv run --no-project python -m ast "$SKILL/scripts/fs.py" >/dev/null

# Read-only smoke checks against $HOME
uv run --no-project "$SKILL/scripts/fs.py" doctor
uv run --no-project "$SKILL/scripts/fs.py" leave
uv run --no-project "$SKILL/scripts/fs.py" slug "[Lux, 2001] O'Brien & Müller C++ #3.pdf"
```

Rebuild the printable cheatsheet PDF whenever `references/cheatsheet.md` changes (requires `typst`):

```bash
typst compile "$SKILL/assets/cheatsheet.typ" "$SKILL/assets/cheatsheet.pdf"
```

Suggested prompts for a new session:

1. “帮我跑一下 `fs doctor` 和 `fs triage`，整理一下 `~/inbox`，先给清单不要动手。”
2. “这门课的备课源码、定稿课件和学生成绩分别放哪？”
3. “我要把 `~/dev/academic/paper-1` 归档到移动硬盘 `/Volumes/TravelDrive/archive`，先 dry-run 给我看。”
4. Near miss: “帮我重构一下这个 Python 排序函数。”（The skill should not load.）
