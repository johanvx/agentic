---
name: subagent
description: Delegate independent investigations, reviews, parallel searches, or verbose build/test runs to isolated child Pi sessions using the `subagent` tool. Use when work benefits from parallel fan-out, a fresh unbiased context, or keeping noisy output out of the main conversation; skip for simple single-file lookups or tightly coupled edits.
---

# Delegating work with `subagent`

The `subagent` tool spawns isolated child `pi` instances with their own context windows, persists full JSONL transcripts on disk, and returns a compact summary with the log path. Children cannot spawn further subagents (`PI_SUBAGENT_CHILD=1`).

## Decide whether to delegate

Delegate when isolation or parallelism pays off:
- **Parallel exploration:** investigating 2+ independent modules, bugs, or hypotheses at once with `tasks` (default `maxConcurrency: 4`).
- **Independent review:** reviewing a diff, plan, or spec in a fresh context without anchoring on the main session's reasoning.
- **Noisy or long commands:** running large test suites, builds, or log analysis whose raw output would crowd the main context.
- **Scoped parallel edits:** modifying genuinely disjoint files or packages where each child owns separate paths.

Do the work directly instead when it is a quick 1–2 file read/grep, depends heavily on subtle back-and-forth from the main conversation, or touches overlapping files.

## Craft a self-contained task

Each child starts with **zero** memory of the parent conversation unless resuming a named `session`.

- State the exact question or deliverable, repository context, constraints, and expected response format in `prompt`.
- Pass relevant paths in `files` (forwarded as `@file` arguments) instead of pasting large file bodies into `prompt`.
- Set `cwd` when the task belongs in a subdirectory or separate repository.

## Choose parameters deliberately

| Parameter | Guidance |
| --- | --- |
| `tools` | Restrict read-only research and reviews with `tools: "read,grep,find,ls"`. Omit or include `edit,write,bash` only when modifications or commands are actually needed. |
| `tasks` & `maxConcurrency` | Batch independent tasks into one `tasks` call rather than serial single calls. Never let two concurrent tasks edit the same file. |
| `agent` | Optional profile from `.pi/agents/<name>.md` or `~/.pi/agent/agents/<name>.md`. Omit for a general-purpose child. Explicit `model`, `thinking`, `tools`, and `noExtensions` always override frontmatter defaults. |
| `model` / `thinking` | Omit `model` by default to inherit the parent session's active model (or an agent profile's frontmatter). When overriding yourself (e.g., faster/cheaper model with `low` thinking for broad search, or a stronger model with `high` thinking for an independent review), pick **only** from the models listed in the `Subagent models` prompt section—preferring **Scoped models** when configured. Never guess an unlisted model ID; if no listed model clearly fits, ask the user or inherit the current model. |
| `session` | Omit for one-shot isolated runs. Provide a logical name (e.g. `session: "auth-audit"`) only when you expect follow-up turns that reuse the child's prior context. |
| `backend` | Leave default `"process"` for normal runs. Use `"tmux"` when the run is long or the user wants to inspect it live via `/subagent`. |
| `noExtensions` | Set `true` to prevent children from loading parent-only extensions (such as advisory or meta-orchestration extensions). |
| `inactivityTimeoutSec` | Default `600` seconds of `stdout` inactivity (there is no fixed wall-clock cap while output keeps streaming). Lower for quick probes; raise only for silent long steps. |

## Handle results

- Treat child output as a report, not unquestioned truth: synthesize findings across parallel runs and verify critical code claims or edits directly before concluding.
- Responses exceeding the inline cap are truncated with a pointer to `log: <path>`. Use `read` on that JSONL transcript (or `stderr:` path) only when you need details that were omitted.
- If a child fails, times out, or is aborted, inspect its `error:` line and `stderr:`/`log:` path before retrying with a narrower prompt or adjusted timeout.
