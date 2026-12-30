---
name: prose-review
description: Diagnose, critique, proofread, and—when explicitly requested—revise existing prose across scientific manuscripts, STEM drafts, READMEs, design notes, proposals, memos, reports, emails, and English or Simplified Chinese technical writing. Default to located, evidence-based findings ordered by impact without unsolicited rewriting; apply seven-dimensional semantic-fidelity checks, missing-information epistemic distinctions, engineering terminology and benchmark provenance checks, and justified non-intervention for effective prose. Hand off drafting from notes or LaTeX/Word/Typst builds to scientific-writing, complete reactor-physics manuscript lifecycles and gated stage 04 audits to paper, and talks, posters, commits, or PR descriptions to their dedicated skills.
---

# Prose Review

This skill diagnoses, proofreads, and—when requested—revises existing scientific manuscripts and English or Simplified Chinese technical prose so readers can follow claims, evidence, and logical links on the first pass without losing factual accuracy, source language, or author voice. By default, it reports located findings in order of impact and leaves effective prose untouched.

## Language Policy and Scope Boundaries

Separate documentation language from operational language so both international English manuscripts and Chinese technical prose receive accurate reviews:

- **Skill documentation:** all instructions, references, and worked examples in this skill are written in English.
- **Draft language preservation:** keep the draft in its original language (English, Simplified Chinese, or another requested language) during review and revision unless the user asks for translation. Never translate Chinese technical prose into English gratuitously. When the user requests Chinese-to-English academic translation or journal adaptation, apply the two-contract rules (`L02`) in [references/review-decisions.md](references/review-decisions.md) without weakening the seven-dimensional semantic-fidelity gate.
- **Explanation language:** deliver review findings and explanations in the user's language (defaulting to English when unspecified). When citing source material from another language inside a review or revised text, label translated excerpts explicitly as `[translated]` and retain an English source label or identifier.

Route adjacent tasks to dedicated skills so workflows stay non-overlapping and full manuscript pipelines do not activate unnecessarily:

- **Drafting from notes or data, synthesizing outlines from scratch, multi-session research records, or LaTeX/Word/Typst builds:** hand off to `scientific-writing`.
- **Complete ANE/PNE reactor-physics manuscript lifecycles, evidence management, and stage 04 fresh-context gated audits:** hand off to `paper`. Inside an active `paper` repository, never bypass stage 04's fresh-context, read-only, and `A#` tracking contracts.
- **Presentations, scientific posters, Git commits, or pull-request descriptions:** hand off to `scientific-presentation`, `scientific-poster`, `commit-writing`, or `pr-writing`.
- **Complex Word tracked changes or comment-heavy `.docx` manipulation:** hand off to `docx`.

## Operating Modes

Match the output mode to the user's explicit request before modifying any text:

- **Review mode (default):** report located, evidence-based findings across four impact tiers, supplying brief `Before -> After` illustrations only for high-impact fixes. Do not provide an unsolicited full rewrite or modify files on disk.
- **Revision mode (when explicitly requested):** deliver one complete revised text in the draft's language and register, a compact summary of substantive edits, and a before/after seven-dimensional semantic-fidelity verification. Flag missing evidence for the author instead of inventing details.
- **File-edit or in-format review mode (when explicitly requested):** apply minimal targeted edits or return in-format review comments (Word comments anchored to target runs in `.docx`, `// REVIEW:` in Typst, `% REVIEW:` in LaTeX, or `<!-- REVIEW: -->` in Markdown) while leaving sound passages unchanged.

## Core Review Workflow

Follow these five steps on every supplied manuscript, section, document, or paragraph. Read [references/review-decisions.md](references/review-decisions.md) when judging six-level structural trade-offs, technical benchmarks, engineering terminology, Chinese technical prose, or non-intervention cases.

### 1. Identify scope, preserved invariants, and what works well

Read the full supplied passage before diagnosing defects to identify its section role, readership, language, and core claims. Mark invariants that must stay untouched unless demonstrably erroneous: verified numbers, units, equations, code blocks, CLI flags, file paths, API identifiers, citation scope, and verbatim quotes. Note strengths and effective passages explicitly so working prose is not altered unnecessarily.

### 2. Classify located findings in impact order

Anchor every finding to exact quoted wording or sentence/paragraph locations, explain reader impact and the underlying rule, and assign one of four explicit tiers:

1. **Factual and evidential risk:** semantic drift, unsupported causal claims, non-like-for-like quantitative comparisons or mismatched baselines, simulation-versus-measurement confusion, certainty escalation across sections, distorted citation attribution, misclassified missing information, or missing variables and units.
2. **Structural and logical problem:** macro-coherence breakdowns concealed by surface transitions (cohesion without coherence), delayed or scope-mismatched topic sentences and controlling ideas, broken given-before-new information flow, buried main-clause claims, unstated logical leaps, IMRaD section-boundary errors, summary-only multi-source paragraphs, or tangled inline semicolon lists and nested headings.
3. **Wording and mechanics issue:** vague or colloquial phrasing that blurs technical meaning, domain-term collisions (such as confusing software tests with scientific validation), dangling modifiers, fragments or comma splices, ambiguous bare demonstratives (`this`, `these`), forced connectors, contractions in formal manuscripts, non-standard notation (such as `O(0)` for zero extra memory), or promotional/corporate buzzwords in English or Chinese prose.
4. **Optional preference:** stylistic polish where the original wording is grammatical, clear, and scientifically faithful. Label every item in this tier explicitly as optional and never present personal style preferences as mandatory fixes.

### 3. Defend unconventional choices that work

Never apply generic rules mechanically. Explicitly note when a valid non-default choice should remain untouched:

- A non-initial topic sentence preceded by a brief bridge, or existential `there` placing the controlling idea before the topic in an enumeration.
- A deliberate topic shift at a structural boundary, or an opening already anchored in shared specialist knowledge rather than a forced shell noun.
- A `that`-complement clause carrying a key finding (`Our results show that...`), or sequential `and` coordination reporting chronological steps in Methods.
- Active first-person clauses in Methods when researcher agency, ethics decisions, or study goals are focal, or journal-specific section layouts such as Methods after Discussion.
- Plain, accurate wording in an already effective passage: if no meaningful defects exist, state so directly and recommend leaving the text unchanged.

### 4. Audit scientific meaning across seven dimensions and epistemic boundaries

Compare original and proposed wording across all seven semantic-fidelity dimensions before proposing any `Before -> After` illustration or delivering a revision:

1. **Subjects, entities, and acronyms:** confirm physical referents stay exact and first-mention acronym definitions are preserved.
2. **Numerical quantities and exponents:** verify exact values, precision, signs, and powers of ten. Flag claims of exact equality based solely on rounded values.
3. **Measurement units and denominators:** keep units and denominators explicit and unchanged.
4. **Conditions, assumptions, and variable definitions:** preserve original variables and experimental or simulation conditions without inventing metrics, timeframes, or scopes.
5. **Comparison baselines, directions, and comparability:** confirm baselines stay explicit, directions are unchanged, and compared values share compatible definitions, epochs, and tolerances.
6. **Causality, association, and modality:** never convert correlation into causation, simulation into measurement, or attainability (`can reach`) into verified compliance (`is` or `satisfies`).
7. **Uncertainty and citation scope:** preserve hedging strength and keep every claim bounded to what the cited source actually supports.

Use these six distinctions (`L01`) when the evidence supports them, and keep the source wording when no narrower label fits (for example, `"GPU acceleration was not evaluated"` leaves both the method and the effect unknown):

- **Unreported:** absent from the supplied text without stating why (never assume the underlying work was skipped).
- **Unavailable:** inaccessible due to restrictions, missing archives, or external constraints.
- **Unmeasured:** explicitly confirmed not measured empirically.
- **Uncomputed:** explicitly confirmed not calculated or simulated.
- **Unverified:** reported or proposed but not yet checked against primary data, derivations, or sources.
- **Excluded:** intentionally omitted under a stated scope or filtering criterion.

**Never infer that an analysis was not performed merely because its results were not supplied.** If fixing a defect requires information absent from the draft, retain the author's bounded claim and ask the exact clarification question needed.

### 5. Deliver a clear, actionable review

Organize review-mode responses so the author can accept or reject each recommendation quickly:

1. **Overall assessment:** open with a concise summary (one to three sentences) naming the highest-impact issues and noting what already works well.
2. **Prioritized findings:** group located findings from **Factual and evidential risk** down to **Optional preference**. Cite exact wording or locations, diagnose the mechanism, explain the fix, and provide short `Before -> After` illustrations only where they clarify a high-impact repair without inventing facts.
3. **Retained choices and author questions:** list effective unconventional choices intentionally left unchanged and any missing evidence or epistemic status clarifications only the author can supply.
4. **Semantic-fidelity verification:** whenever proposing rewrites or delivering a requested revision, verify explicitly across all seven dimensions that scientific meaning and missing-information boundaries remain intact.

## References to Load on Demand

Load bundled references only when needed for the active review:

- **Six-level diagnostic decisions, technical benchmarks, engineering terminology, Chinese prose review, ZH-to-EN translation contracts (`L02`), and non-intervention criteria:** [references/review-decisions.md](references/review-decisions.md)
- **Worked review, semantic-audit, epistemic-status, and non-intervention examples:** [references/worked-examples.md](references/worked-examples.md)
- **Principle traceability and provenance (`P01`–`P24`, `C.1`–`C.3`, `L01`–`L02`, inherited diagnostics):** [references/traceability.md](references/traceability.md)
