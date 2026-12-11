# Agent instructions

## Start here

1. Read `README.md` (or `PROJECT.md` for an upstream fork).
2. Read this file and check `git status` / current branch.
3. For cross-project history, query the centralized log by project tag (`fs.py log query "#<slug>"`).

## Workspace & Git isolation

- Work inside this repository or a dedicated git worktree under `.worktrees/<task>/`.
- Do not change directory to a parent or modify unrelated repositories.
- For large, risky, or parallel changes, create a dedicated branch or worktree so the human reviews via `git diff`.
- Antigravity CLI (`agy`) and Pi load this file automatically when started at the repository root. Keep it concise and current.
- If the project uses `SESSION.md` for handoff notes, keep it untracked (listed in `.gitignore`).

## Write boundaries

- **Direct edit in repo (`src/`, `assets/`, tests, docs):** Allowed when the user assigns a task in this repository. Use Git branches/worktrees and `git diff` as the review gate.
- **Ephemeral (`scratch/`, `output/`):** `scratch/` is for throwaway notes/probes (7d TTL); `output/` is strictly for rebuildable compiled/exported deliverables (PDFs, submission bundles).
- **Ask before editing:** The `next:` decision field in `README.md`/`PROJECT.md`, structural renames/moves, or archiving the repository.
- **Never without explicit approval:** `~/files`, `~/private`, `archive/`, other projects, or silent writes to the centralized daily log (draft entries via `fs.py log draft` for human confirmation instead).

## File governance

- Invoke the `file-system` skill (in Pi: `/skill:file-system`) before deciding where files belong, naming new artifacts, triaging `~/inbox`, or archiving projects.

## Build and test

- Install:
- Build:
- Test:
- Format:
- Lint:

## Security

- Never commit secrets, keys, tokens, or student/private data.
- Do not read or print `~/private` without explicit approval.
- Do not send repository contents to external services unless required by the task.
