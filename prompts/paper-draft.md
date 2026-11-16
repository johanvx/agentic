---
description: Draft a paper section from supported claims only
argument-hint: "[section]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md` and the paper sections in
`references/ai-research-workflow.md` before acting.

Draft ${1:-the results section} from claims with status `supported` in
`evidence/claims.csv`. For each paragraph, name the claim ID, the figure or table,
the number with its unit and uncertainty, and the condition. Refer to each figure
or table before it appears. Do not describe a plot when the number is the point.
Do not hide a negative or weak result.

Flag every sentence that lacks an evidence path. Do not add a citation you cannot
verify. Keep the author's voice.

If the target is a `.docx`, edit a copy and preserve its styles. If it is LaTeX,
keep the project's macros, labels, and citation keys.

Typst is a drafting format. Do not present a Typst draft as a submission. If the
venue requires LaTeX or Word, stop at the approved draft and port it with
`/paper-finalize`.
