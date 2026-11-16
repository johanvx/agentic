---
description: Port an approved draft into the venue's LaTeX or Word template
argument-hint: "[draft path] [template path]"
---
Load the `scientific-writing` skill first. Read its `SKILL.md` §9.5 and
`references/ai-research-workflow.md` before acting.

Prepare ${1:-the approved draft} for submission using
${2:-the venue template in `SUBMISSION.md`}. Ask me for the venue's LaTeX class or
Word template, bibliography style, and submission checklist if they are missing.
Do not invent a template.

Freeze the claims, numbers, equations, figures, captions, citations, and author
order. Port the draft into the venue template. Do not trust a lossy conversion.
Rebuild the structure in the template and preserve the content.

Build and render every page. Compare the final PDF with the approved draft. Report
differences in equations, figures, tables, references, page limits, anonymization,
and required statements. Update `SUBMISSION.md`.

Do not submit. The output is a ready-to-submit package for my review.
