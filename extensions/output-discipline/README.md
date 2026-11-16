# Output discipline

Keep every reply edited and controlled. The extension adds one section to the
system prompt of every run. It asks for an edited reply: answer first, prose over
decorative lists, measured claims. It applies ASD-STE100 Issue 9 sentence limits
at the strength research writing needs. The extension is on by default.

The section is the last word on presentation. The full 53-rule set, the
computer-science and paper exceptions, and a checker live in the
[`ste-writing`](../../skills/ste-writing/SKILL.md) skill.

## Turn it off and on

```text
/discipline                show the state
/discipline off            turn the rules off for this session
/discipline on             turn them on again
/discipline toggle         switch the other way
/discipline check          run the checker on the last reply
```

Two sentences also work, but only as the whole message:

- Chinese: `当前会话不使用输出规范` turns it off. `当前会话恢复使用输出规范` turns it on.
- English: `turn off output discipline for this session` turns it off.
  `turn on output discipline for this session` turns it on.

A longer message that quotes or discusses one of these sentences does not change
the switch. That is why the sentence is safe to document in this README.

Start a session with the rules off:

```sh
pi --no-discipline
```

The footer shows `discipline: off` while the switch is off. A clean footer means
the rules are on.

## Check the last reply

`/discipline check` runs the skill's advisory checker on the last assistant reply
in the current branch. It shows a summary notification and up to ten findings in
a widget above the editor. The check works whether the rules are on or off.

The check needs `python3` on `PATH` and the `ste-writing` skill. The reply goes to
a private temporary file, which the extension deletes after the check. The
checker names candidates. It does not rewrite the reply.

## What the section does

The first half controls the reply as a document:

- The first sentence carries the result, recommendation, or verdict.
- Length follows the question. A factual answer takes one to three sentences.
- Prose is the default. Lists are for a real set, sequence, or comparison.
- A heading states its claim. Delete hype and empty evaluation.
- Keep one hedge where the doubt is real. Never invent a specific.
- Use the smallest structure that shows the message: a table or a diagram, not a
  web page or a video.

The second half controls the sentence:

- One idea per sentence. 20 words in a step, 25 in an explanation.
- Actor before verb, active voice, and a verb for the action.
- Three words maximum in a multi-word noun.
- One term per concept.
- No semicolons and no Latin abbreviations in running prose.
- One topic per paragraph, six sentences maximum.

Academic honesty outranks compliance. A hedge that states a real limit stays.
Citations, formulas, identifiers, commands, quoted text, and reported numbers
stay exactly as given. The rules simplify around them, never in them.

Chinese carries the sentence shape, not the English dictionary. Use one idea per
sentence. A step takes 40 characters and an explanation takes 55. Put the actor
before the verb, use fewer 被 sentences, remove shell verbs and 的 chains, and
use full-width punctuation. The same shape transfers to other languages. See the
skill's language-porting reference.

## Customize

For a standing instruction that applies whether the rules are on or off, use
`--append-system-prompt` or a project `AGENTS.md`. For example, "Reply in
Chinese, but keep code comments in English." The switch controls only this
section.

## State

The switch is a custom session entry. It survives resume, fork, and compaction
because it travels with the session file, and it applies only to that session. A
new session starts on. Subagents are separate sessions, so they start on unless
you start them with `--no-discipline`.

The current branch wins. An abandoned branch cannot restore an old setting, and
`/tree` navigation re-reads the active branch.

Pi writes a session file after the first user or assistant message. A toggle made
in a brand-new session before any message lives in memory only. Send one message
first when you need the setting to survive a restart.

## Cost

The section is about 575 words, roughly 750 tokens per run. That is the price of
being always on. The off-state note is about 45 words. The rules are not injected
while the switch is off.

## Install

The Agentic package discovers `extensions/` automatically, so this extension
loads when the package loads. In a Pi instance that does not load the package,
load this extension directly:

```sh
pi -e ~/dev/personal/agentic/extensions/output-discipline
```

Run `/reload` after editing the extension. The skill loads from
`skills/ste-writing/` and is available as `/skill:ste-writing`.

## Limits

The extension conditions generation. It does not intercept, rewrite, or score the
reply. `/discipline check` reports findings after the fact, and the checker is
advisory. It reports long sentences, semicolons, Latin abbreviations,
nominalizations, and the common Chinese failure modes. It does not know a
technical noun from a common noun.

A forced system prompt (`forceSystemPrompt`, used by some custom templates)
bypasses the named-section patch, because the caller replaced the whole prompt.
The switch still works when the normal prompt is in use.

## Source

The rules paraphrase ASD-STE100 Simplified Technical English, Issue 9
(15 January 2025), https://www.asd-ste100.org/. Copyright protects the standard's
controlled dictionary. This package does not reproduce it. The checker is
advisory and does not certify compliance.
