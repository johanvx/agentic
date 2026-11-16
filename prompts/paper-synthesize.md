---
description: Synthesize supported claims into matrices, a brief, and an outline
argument-hint: "[paper, section, or scope]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md`,
`references/ai-research-workflow.md`, and `references/worked-examples.md` before
acting.

Work on ${1:-the current paper}. Read `evidence/claims.csv`, `CHECKS.md`,
`STATE.md`, the figures, and the draft. Use only claims with status `supported`.

Produce:

1. a source matrix for the introduction and related work;
2. a result matrix with run, condition, metric, baseline, delta, uncertainty,
   figure or table, and claim;
3. a one-page research brief;
4. an outline of data with figure and table captions;
5. a consistency table for the abstract, results, and conclusion.

Mark missing evidence as `[placeholder]`. Do not add a claim without a ledger row.
Report the three weakest claims and the evidence that would settle them.
