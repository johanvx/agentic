# Subagent

Minimal Pi extension for delegating single or parallel tasks to isolated child
Pi processes with a pluggable `process` (default) or `tmux` backend.

## Features

- **`subagent` tool**: Run a single task (`prompt`) or parallel tasks (`tasks`,
  default `maxConcurrency: 4`).
- **Optional agent profiles**: Load Markdown with YAML frontmatter from
  `.pi/agents/<name>.md` (project-local) or `~/.pi/agent/agents/<name>.md`
  (user-global). Explicit `model`, `thinking`, `tools`, and `noExtensions`
  parameters always override frontmatter defaults.
- **Named sessions**: Pass `session: "<name>"` to persist and resume the child's
  JSONL session under `~/.pi/agent/subagents/sessions/`. Omit `session` for an
  isolated ephemeral run.
- **Pluggable backends**:
  - `process` (default): Spawns `pi` in its own process group (`detached: true`),
    continuously drains `stdout`/`stderr`, enforces a `stdout`-only inactivity
    watchdog (default `600s`, no wall-clock cap), and kills the entire process
    group on abort or parent exit.
  - `tmux` (opt-in): Launches a detached sibling `tmux` session writing a
    durable JSONL session file and live transcript, inspectable with `/subagent`.
- **`/subagent` command**: Lists active `tmux`-backed child runs and attaches
  via `tmux switch-client` (inside `tmux`) or `tmux attach-session` (outside).
- **Guardrails**: Sets `PI_SUBAGENT_CHILD=1` on every child and skips tool,
  command, and bundled skill registration when set. Persists full JSONL
  transcripts, `stderr`, and metadata under `~/.pi/agent/subagents/<run-id>/`
  while returning compact truncated summaries to the parent model.
- **Bundled `subagent` skill**: Registered dynamically via `resources_discover`
  (from `skills/subagent/SKILL.md`) alongside lightweight `promptGuidelines` on
  the tool, so parent sessions learn when and how to delegate while child
  sessions never see the skill.

## Loading

```sh
pi -e ./extensions/subagent
```

Or reload an active session after installing this repository as a Pi package:

```text
/reload
```

## Testing

```sh
node --test extensions/subagent/test.mjs
```
