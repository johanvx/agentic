# tandem

Deterministic guardrails for the `tandem` skill's phases: `explore`, `header`, `code`, and `off`.

## Commands

| Command | Effect |
|---|---|
| `/tandem explore` | Exploration lock. Blocks `write`, `edit`, and non-read-only `subagent` calls. File-writing or destructive `bash` prompts for confirmation (blocked when no UI is available). |
| `/tandem header [globs...]` | Contract lock. Only workspace files matching the globs may be modified. Defaults to `*.h`, `*.hpp`, `*.hh`, `*.hxx`. Extra globs replace the defaults; a bare pattern like `*.h` matches at any directory depth, patterns with `/` anchor to the workspace root. Paths escaping `cwd` are blocked. |
| `/tandem code [maxLines]` | Micro-slice mode. Default limit 250 lines per agent run. `write` counts `content` lines and `edit` counts all `newText` lines. Calls that push the cumulative total over `maxLines` trigger a `confirm` dialog. Approving allows only that call; declining blocks it so the agent can split the slice. Without UI the call is blocked. |
| `/tandem off` | Disables all guardrails and clears the diff widget. |
| `/tandem status` (or `/tandem`) | Shows the active mode, limits, and slice usage. |

`explore` and `header` also restrict the `subagent` tool to explicit read-only `tools` lists (`read,grep,find,ls`), because subagent child processes execute outside the parent's `tool_call` hooks.

User-typed `!` / `!!` shell commands are intentional human input and are not intercepted.

## Text triggers

The `input` hook recognizes `tandem:` messages (ignoring extension-injected messages):

- `tandem:` or `tandem: explore` switches to `explore` without calling the model.
- `tandem: header`, `tandem: code [maxLines]`, `tandem: off`, `tandem: status` switch mode directly.
- `tandem: <task>` switches to `explore` and passes `<task>` to the agent.
- `tandem: explore|header|code|off <task>` switches to that phase and passes `<task>` to the agent. `tandem: header <task>` keeps the active header globs; use `/tandem header [globs...]` to set globs. `tandem: code -5` or `tandem: code 0` is rejected without changing mode.

## Markers and prompt rules

When a lock is active, a `tandem` section in the system prompt states the lock rules and the marker protocol from `skills/tandem/SKILL.md`:

- `@???` (for example `// @???`, `# @???`, `% @???`): answer the question only, do not edit.
- `@!!!`: propose and verify first; edit and remove the marker only after user confirmation.

There is no bare `???` or `!!!` marker support; the `@` is required by the skill.

## State, persistence, and diff widget

- Mode, `maxLines`, and `headerGlobs` persist via `pi.appendEntry("tandem-state", ...)` and restore from the active branch on `session_start` and `session_tree`. Like other session entries, Pi writes the session file once the session has a user or assistant message.
- The footer status shows `tandem:explore`, `tandem:header`, or `tandem:code(250)` while a lock is active.
- On `agent_end` and `agent_settled` (while a lock is active), the extension runs `git diff --stat` and `git status --porcelain` and shows a compact `tandem-diff` widget above the editor, including untracked-file counts and a reminder to review hunks in Neovim.

## Testing

```sh
node --test extensions/tandem/test.mjs
pi -e ./extensions/tandem
```
