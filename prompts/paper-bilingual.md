---
description: Check an English and Chinese abstract pair for consistency
argument-hint: "[paper or section]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md`,
`references/ai-research-workflow.md`, and `references/worked-examples.md` before
acting.

Check ${1:-the English and Chinese abstracts} against `evidence/claims.csv` and
`CHECKS.md`.

Report any mismatch in number, unit, confidence interval, scope, condition, or term.
Check that the Chinese text uses full-width punctuation and defines the English term
on first use. Check that neither version says "significant" or "显著" without a
test.

Do not change the numbers. Return a table of mismatches and a corrected version only
if I ask.
