---
description: Build a lab, design, or memo report from data and figures
argument-hint: "[report type or path]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md` and
`references/ai-research-workflow.md` before acting.

Build ${1:-the report} from the data, figures, and `evidence/claims.csv`. Follow the
report order in `SKILL.md` §6.3 or §6.4. Use only supported claims. Give every
number a unit, an uncertainty, and an evidence path. Refer to every figure and table
before it appears. State the objective and whether the result met it. Do not hide a
failed or negative result.

Flag every sentence that needs a citation, a check, or a missing measurement. Do
not invent content.

If the target is a Word report, use the project's template and keep its styles. If
it is LaTeX, use the project's class and keep its build command. If it is Typst,
use `sci-propos-writing` and mark it as an internal draft unless the venue accepts
Typst.
