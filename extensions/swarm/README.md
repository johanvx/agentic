# swarm

Read-only multi-perspective review and code reconnaissance for Pi v1. Runs in-process `AgentSession` workers that share a message board, cross-examine each other's findings with bounded debate, and finish with one synthesis pass.

## Safety model (v1)

- Every worker session gets **only** read-only built-in tools (`read`, `grep`, `find`, `ls`). Requested role `tools` lists are intersected with that allowlist; an intersection that would leave zero tools falls back to `["read"]`.
- Worker `ResourceLoader` is minimal and isolated: zero file extensions, skills, or prompt templates are loaded inside workers, so workers cannot trigger `swarm`/`subagent` recursively or trip `tandem` locks.
- Workers use `SessionManager.inMemory()` and shared `SettingsManager.inMemory` (`compaction.enabled: false`, `cacheWarming: "off"`, other user settings preserved), so no worker session files or background cache-warming timers run.
- `worktree` and `allowWrite` fields exist on `RoleSpec` only as reserved extension points. v1 ignores them and never grants write tools.
- One swarm run at a time per extension runtime. All worker and synthesis sessions are aborted on abort/shutdown and disposed once in a single `finally` block, followed by disposing the shared `ModelRuntime`.

## Commands and tool

| Entry | Use |
|---|---|
| `/swarm review [focus]` | Runs `@physics`, `@cpp`, `@bdfl` with 2 debate rounds, then outputs a consensus-graded issue list and 3–5 defense questions. |
| `/swarm recon <topic>` | Runs `@map`, `@flow`, `@data` to produce a reading map (core files and lines, call chains, data ownership, reading order, self-check questions). |
| `/swarm abort` | Aborts an active swarm immediately. In TUI mode `/swarm` runs detached so this command is never queued behind the run. |
| `swarm` tool | LLM-callable tool. Parameters: `preset` (`review` / `recon` / `custom`), `topic`, `maxRounds` (default 2, hard cap 4), `model`, `thinkingLevel`, `roles` (custom role definitions for `preset: "custom"`). |

- Models default to the parent session's current `ctx.model` and `thinkingLevel`. `provider/modelId` and bare `modelId` overrides are supported. Extension-registered providers from `pi.registerProvider` are bridged into the swarm `ModelRuntime`. A virtual `ctx.model` without a catalog entry requires an explicit `model` override.
- Output delivery: the tool returns the report as its text result. Slash commands append the report to chat and session context via `pi.sendMessage({ customType: "swarm-report", display: true }, { triggerTurn: false })` (no extra LLM turn is started). Aborted runs skip the report card and post a notification instead.
- Token and cost usage from every worker and synthesis assistant message is recorded via `pi.appendUsage({ kind: "swarm", ... })`, so `/session` and footer stats include swarm spend.

## Board, rounds, and `@mention` routing

- All messages are appended to memory and to `tmp/swarm/<runId>/board.jsonl` under the workspace. The final report is also saved as `tmp/swarm/<runId>/report.md`. (`tmp/` is gitignored in this repo.)
- Round 1: all roles run initial read-only investigation in parallel on their own persistent in-process `AgentSession`.
- Round 2: every role sees peers' latest findings plus any direct `@mentions` and cross-examines them (verify/refute with `path:line`, retract weak claims, or reply `NO_OBJECTION`).
- Rounds 3..`maxRounds`: wake only roles `@mentioned` by other roles in round `r-1`. Self-mentions, failed-turn placeholders, and mentions of unknown handles never schedule a turn.
- Early stop: debate stops before a scheduled round if all valid previous-round replies were `NO_OBJECTION`, or if a round ≥ 3 has no `@mention` targets. Single-role custom swarms skip peer debate rounds entirely.
- After aborting or if every role failed in round 1, no synthesis LLM call is made. Worker sessions are reused across rounds, and each round's output is computed strictly from `session.messages` added by that round's `prompt()` so failed rounds never recycle stale text.

## UI indicators

- Footer status `swarm:<preset> r<current>/<max>` (then `synthesis`, then cleared).
- Widget `swarm` lists each role with live state: `working` / `waiting` / `done`.

## Layout and tests

- `presets.ts` — role personas, prompt templates, synthesis contracts, JSON schema. Pure data, no Pi imports.
- `core.ts` — orchestration, board persistence, routing, `registerSwarm` (tool + command + lifecycle). `import type` from Pi only.
- `index.ts` — real SDK wiring (`createAgentSession`, `ModelRuntime`, `SettingsManager`, `SessionManager`, `createExtensionRuntime`).

```sh
node --test extensions/swarm/test.mjs
pi -e ./extensions/swarm
```
