# Output discipline for Pi

Use one extension for scoped work and controlled prose. It applies to any selected model. It does not add tools, launch workers, change permissions, or make extra model calls.

For example, ask: “Review the retry logic without changing it. Update the README for callers.” The instructions tell Pi to report bugs without editing the implementation, update the guide, and check the documented behavior. If the server used in production is unavailable, Pi should explain which claim the local check cannot establish. It need not list unrelated files it left alone.

## One switch controls the session

The Agentic package loads this extension by default. To load it directly instead, run `pi -e ./extensions/output-discipline`. Use `/reload` after a local update. You do not need a separate GPT with Taste installation.

| Command | Effect |
| --- | --- |
| `/discipline` or `/discipline status` | Show the current state. |
| `/discipline off`, `/discipline on`, `/discipline toggle` | Switch both the work instructions and the prose rules. |
| `/discipline steer off`, `/discipline steer on` | Disable or enable short reminders without changing the standing rules. |
| `/discipline check` | Check the last assistant reply on the active branch, even when discipline is off. |

New sessions start with discipline and reminders on. `pi --no-discipline` starts with both inactive. A saved switch on the active branch takes precedence. The switches follow that branch across resume, fork, compaction, and `/tree`. A new session must record a message before Pi saves the session file.

A whole English or Chinese message can also switch discipline: `turn off output discipline for this session` or `当前会话不使用输出规范`. Use `turn on output discipline for this session` or `当前会话恢复使用输出规范` to restore it. Quoted examples in longer messages do not switch it.

## What reaches the model

`before_agent_start` sets one named system section. It distinguishes investigation from implementation, ties verification to the requested result, and gives the reader a decision and its basis. Repository instructions and approval rules still apply. The extension intentionally leaves provider payloads alone. A template that forces the entire system prompt can bypass the standing section.

Technical prose keeps the ASD-STE100 Issue 9 calibration: 20 words per step, 25 per explanation, and one term per concept. Chinese uses limits of 40 and 55 characters. A shorter sentence must still preserve the evidence, uncertainty, units, and identifiers.

`context_with_system` adds a short reminder when the last non-system message is a new user request or a declared worker completion. The reminder stays out of session history. Ordinary tool results do not trigger it. Turning reminders off reduces the extension to its standing section.

The optional checker uses `python3` and the bundled [`ste-writing` skill](../../skills/ste-writing/SKILL.md). If Windows cannot start `python3`, the checker uses `uv` on `PATH` to find a local Python interpreter. It does not download Python or install dependencies. It reads the reply from a private temporary file, reports up to ten findings in the UI, and deletes the file. It does not judge correctness, rewrite replies, or certify STE compliance.

## Worker integrations select their role explicitly

The default entry uses the main role. A child loader can import the same factory and call `outputDiscipline(pi, { role: "worker" })`. Use `role: "independent"` for a standalone assignment without a parent or workers. Load the wrapper **instead of** the default entry in that process. Each process has its own session switch.

A parent integration can pass `{ completedResultTypes: ["my-worker:completed"] }` to the factory. Use a custom message type that your integration emits only for completed results. The extension preserves that result and asks the parent to check the evidence. It never infers completion from a tool name or message text.

## Sources and tests

The work instructions draw on [GPT with Taste](https://github.com/NB-Corp/gpt-with-taste/tree/ac106c4) and its [Pi adapter](https://github.com/NB-Corp/gpt-with-taste/blob/ac106c4/docs/harnesses/pi.md). This extension uses its own prompt and event handlers. It does not bundle the upstream adapter. The prose rules paraphrase [ASD-STE100 Issue 9](https://www.asd-ste100.org/) without reproducing its dictionary.

Run the model-free handler tests with Node.js 24 from the repository root:

```sh
node --test extensions/output-discipline/test.mjs
```
