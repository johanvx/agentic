# Agent instructions

## Start here

1. Read `README.md` (or `PROJECT.md`).
2. Read `journal/INDEX.md` and the latest journal entry.
3. Read this file.

## Workspace

- Work only inside this repository.
- Do not change directory to a parent or to another project.
- One agent per repository. For parallel work, use a git worktree under `.worktrees/`.

## Pi

- Pi reads this file as project instructions when its working directory is this repository. Keep it short and current.
- Run `/skill:file-system` before you decide where a file belongs, name a file, or archive a project.
- Run `/reload` after you edit a skill or this file; the current session does not pick up catalog changes.
- If this project opts in, `SESSION.md` holds unresolved handoff notes. Do not commit it.

## Write boundaries

- Free: `scratch/`, `output/`.
- Ask first: `src/`, `assets/`, `README.md`.
- Never: `journal/`, `~/files`, `~/archive`, `~/private`, other projects.

`journal/` is written by the human. Do not edit it; propose an entry in your summary instead. Do not edit the `next` field in `README.md`.

## Deliverables

- Put drafts and generated files in `output/`.
- Do not promote your own output to `src/` or `assets/`.
- End with five lines: task, result, files changed, open questions, suggested next action.

## Build and test

- Install:
- Build:
- Test:
- Format:
- Lint:

## Security

- No secrets, keys, or tokens in the repository.
- Do not read or write `~/private`.
- Do not send repository content to an external service unless the task requires it.
