---
description: Review a paper draft against its evidence ledger
argument-hint: "[draft path] [focus]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md`,
`references/ai-research-workflow.md`, and `references/worked-examples.md` before
acting.

Review ${1:-the current draft}. ${2:-Focus on evidence, scope, and clarity.}

Check every number, citation, figure, and claim against `evidence/claims.csv` and
`CHECKS.md`. Report blocking, major, and minor findings in that order, each with the
line, page, or comment anchor and a specific fix.

Look for: wrong or untraceable numbers; fabricated or mismatched citations;
ad-hoc patches; invalid limits; reverted assumptions; dropped uncertainty;
removed runs; moved thresholds; zombie sections; inconsistent notation; overclaim;
fabricated narrative; lost voice.

Do not rewrite the draft silently. Use line comments for a LaTeX, Typst, or Markdown
file. Use Word comments for a `.docx`. Do not convert the draft to another format.

If the draft is Typst and the venue requires LaTeX or Word, add a porting-risk
section: equations, figures, references, page limits, and anonymization. Compare
the final PDF with the approved draft, not with the Typst preview.
