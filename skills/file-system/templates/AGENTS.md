# Agent instructions

## Start here

1. Read `README.md` (or `PROJECT.md`).
2. Read `journal/INDEX.md` and the latest journal entry.
3. Read this file.

## Workspace

- Work only inside this repository.
- Do not change directory to a parent or to another project.
- One agent per repository. For parallel work, use a git worktree under `.worktrees/`.

## Agent sessions

- Antigravity CLI (`agy`) and Pi both load this file as project instructions when the working directory is this repository. Keep it short and current.
- Use the `file-system` skill (in Pi: `/skill:file-system`) before deciding where a file belongs, naming a file, or archiving a project.
- In Pi, run `/reload` after editing a skill or this file; in Antigravity CLI, start a new turn or session to pick up rule and skill changes.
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
