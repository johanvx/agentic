---
name: prose-review
description: Diagnose and revise English or Simplified Chinese prose for clarity, structure, cohesion, and certainty conservation using prioritized findings and Before -> After diffs. Use for READMEs, technical docs, design notes, proposals, emails, essays, or general drafts when the user asks to review, critique, tighten, polish, or rewrite text. Do NOT use for reactor physics manuscripts (paper), formal scientific papers or reports (scientific-writing), slides (scientific-presentation), posters (scientific-poster), Git commits (commit-writing), or PR descriptions (pr-writing).
---

# Prose Review

This skill diagnoses and revises English and Simplified Chinese prose so
readers can follow the logic on the first pass without losing technical
accuracy or author voice.

## When to Use

Use this skill for general technical and professional writing that falls
outside specialized formats:

- READMEs, design notes, architecture docs, and runbooks
- Proposals, memos, blog posts, and explanatory essays
- Emails, messages, and general English or Chinese drafts

Hand off specialized formats to their dedicated skills so format-specific
invariants stay intact:

- Journal manuscripts in reactor physics -> `paper`
- Formal scientific papers, lab reports, and Typst/LaTeX academic docs -> `scientific-writing`
- Presentations and speaker scripts -> `scientific-presentation`
- Scientific posters -> `scientific-poster`
- Git commit messages -> `commit-writing`
- Pull or merge request descriptions -> `pr-writing`

## Workflow

### 1. Settle mode and boundaries

Match the output mode to the request before touching any text:

- **Review mode (default for critique or audit requests):** return prioritized
  findings and concise `Before -> After` rewrites without editing files on
  disk.
- **Revision mode (default for polish or rewrite requests):** deliver one
  clean, ready-to-use revision in the same language and register, followed by
  a short summary of substantive edits.
- **File-edit mode:** edit local files only when the user explicitly asks to
  update them, keeping diffs minimal so unchanged passages stay intact.

Identify what must stay untouched before rewriting: numbers, units, version
strings, code blocks, CLI flags, file paths, identifiers, and verbatim quotes.

### 2. Diagnose in priority order

Check the draft from highest reader cost down to surface mechanics. Fixing
structure first prevents wasting effort polishing sentences that should be
cut or moved.

1. **Macro structure (General -> Specific -> Takeaway):** Verify that the
   whole document, each section, and each subsection open with their scope or
   claim, unpack details below, and close with the consequence or takeaway.
   Inside individual paragraphs, open with the scope or claim before details
   (General -> Specific), and add a closing takeaway only when it adds real
   synthesis rather than restating the opener. Keep heading depth (`#` to
   `###`) and list nesting each at 3 levels or fewer, preferring 1 to 2 list
   levels.
2. **Cohesion and flow (Given -> New):** Check that each sentence anchors to
   established context before introducing new information. Replace bare
   `this`, `these`, or vague `the same` across sentence boundaries with
   concrete nouns (for example, `this retry loop` instead of `this`).
3. **Lists, prose separation, and parentheticals:** Convert 3 or more parallel
   items into a bullet list (`-`) and ordered steps into a numbered list
   (`1.`, `2.`) rather than packing them into semicolon-separated sentences.
   Keep item lists crisp (one concrete item per line) and place root-cause
   explanations in plain paragraphs below instead of bold-prefixed
   parenthetical bullet walls. Keep at most one brief `(...)` per sentence,
   with no semicolons inside parentheses.
4. **Main-clause focus and connectors:** Place the core claim or root cause
   in the main clause instead of burying it in a trailing subordinate clause.
   Match connectors to the actual relation: `because` for a verified cause,
   `to ...` for design intent, and `although` or `whereas` for trade-offs.
5. **Rationale for non-obvious rules:** Whenever the draft states an
   unfamiliar rule, workaround, or constraint, check that it explains *why*
   the rule is needed and where it breaks. Bare assertions invite future
   readers to remove or misapply the safeguard.
6. **Certainty conservation, terminology, and restraint:** Confirm that
   headings, summaries, and conclusions match the hedging level of the
   supporting evidence. Never upgrade tentative findings into unqualified
   claims. Check domain-accurate terminology (such as distinguishing software
   tests from scientific validation and avoiding `snapshot test` misnomers for
   golden-output regression tests), and cut throat-clearing, filler phrases,
   and decorative AI chrome in both English and Chinese while keeping every
   substantive detail. In Chinese drafts, replace corporate/LLM buzzwords
   (`收口`, `兜底`, `闭环`, `链路`, `门控`, `治理`, `验证矩阵`, `抓手`,
   `赋能`, `痛点`, `零XX` slogans, and vague `端到端`), flag mixed
   Chinese/English headings in the same document, and split bold-prefixed
   bullets that stack multiple parenthetical qualifiers.

### 3. Deliver actionable output

Structure the response so the author can accept or reject changes quickly:

- **In review mode:** open with a one-sentence overall assessment and note
  what already works well. Group findings from structural and factual issues
  down to sentence craft, and attach short `Before -> After` rewrites for the
  highest-impact fixes.
- **In revision mode:** present one complete revised draft rather than
  multiple competing variants. Add a compact bullet list (at most 5 items)
  summarizing key structural edits and flagging any missing evidence or
  ambiguous claims that only the author can supply.

## Gotchas

- **Never invent missing facts or rationales.** If a non-obvious rule lacks a
  reason or a claim lacks a number, flag the gap for the author instead of
  guessing.
- **Avoid robotic short-sentence stacks.** Tightening prose means cutting
  dead weight and clarifying syntax, not chopping every sentence to the same
  length. Preserve natural rhythm and the author's register.
- **Respect Chinese and English mechanics separately.** In Chinese prose,
  avoid long English-style stacked modifiers before nouns, keep punctuation
  full-width in running text, and preserve exact English technical terms when
  standard in the field.
- **Leave non-prose artifacts alone.** Never rewrite code blocks, commands,
  file paths, data tables' verified values, or verbatim quotes for style.
