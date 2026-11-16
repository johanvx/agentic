---
description: Freeze pre-registered checks and one task card before a run
argument-hint: "[question or task]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md`,
`references/ai-research-workflow.md`, and `references/worked-examples.md` before
acting.

For ${1:-the current task}, write or update `CHECKS.md` before any comparison run.
For each check give the ID, claim or question, reference, metric, threshold,
rationale, status, and evidence path. Mark an undetermined threshold as
`undetermined`.

Then write one task card in `TASKS.md` with the question, dependencies, allowed
paths, fixed items, one variable, run budget, acceptance check, output path, stop
condition, and status.

Do not start a run. Report the checks and the task card, and list any decision that
must be made first.
