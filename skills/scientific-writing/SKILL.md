---
name: scientific-writing
description: Plan, organize, synthesize, draft, and prepare scientific and engineering documents across six levels of writing decisions, combining Michael Alley's prose craft, Edward R. Tufte's high data-ink visual design, AI-assisted research workflows, and LaTeX, Word, or Typst (sci-propos-writing 0.3.0) builds. Use for research papers, laboratory reports, memos, design reports, formal letters, emails, instructions, proposals, outlines, and multi-session research records. Hand off diagnostic critique, proofreading, or auditing of existing prose (including scientific manuscripts) to prose-review, complete reactor-physics manuscript lifecycles to paper, and talks or posters to scientific-presentation or scientific-poster.
compatibility: Plain text and Markdown need no extra tools. Document builds use LaTeX, Word templates (report-en.dotx, report-en-letter.dotx, report-zh.dotx) with python-docx via uv, Typst 0.15 or later with sci-propos-writing 0.3.0 for drafting and preview, poppler (pdftoppm) and LibreOffice for page inspection, and Python via uv for analysis or prose-metric scripts.
---

# Scientific Writing

This skill helps scientists and engineers organize, synthesize, draft, and prepare scientific and engineering documents from source materials while keeping structure transparent and claims faithful to evidence. It organizes drafting around six interdependent decision levels and integrates Michael Alley's clear writing craft, Edward R. Tufte's high data-ink and zero-chrome visual discipline, and structured AI-assisted research workflows.

## Language Policy and Scope Boundaries

Separate documentation language from deliverable language so the workflow supports both international English manuscripts and user-requested target languages:

- **Default manuscript language:** draft scientific manuscripts in English unless the user explicitly specifies another language.
- **Requested deliverable language:** honor the user's requested language for reports, memos, letters, emails, or bilingual abstracts. Built-in `sci-propos` templates cover English (`en`) and Simplified Chinese (`zh-Hans`), whereas general prose and structural rules apply to any language.
- **Foreign-language source notes:** when incorporating notes or references from another language into an English draft, translate only the needed evidence, label it explicitly as `[translated]`, and retain an English source label or identifier. When drafting original English prose from Chinese notes or outlines, apply the cross-language restructuring guidance (`L02`) in [references/writing-decisions.md](references/writing-decisions.md); route source-bound translation or bilingual parity audits to `prose-review`.

Route adjacent tasks to dedicated skills so responsibilities stay unambiguous and full pipelines do not activate unnecessarily:

- **Diagnosing, critiquing, proofreading, or auditing existing prose (including scientific manuscripts):** hand off to `prose-review`.
- **Running a complete ANE/PNE reactor-physics manuscript lifecycle (solver-log ground truth, gated outline/draft/audit/revision, and submission builds):** hand off to `paper`.
- **Authoring talks or scientific posters:** hand off to `scientific-presentation` or `scientific-poster`.
- **Drafting Git commit messages or pull-request descriptions:** hand off to `commit-writing` or `pr-writing`.
- **Performing complex Word tracked changes or comment-heavy `.docx` edits:** hand off to `docx`.

Never invent measurements, sample sizes, statistical tests, parameter definitions, methods, or citations. Mark items the author must supply with `[placeholder: <needed item>]` or ask targeted questions before drafting.

## Core Drafting Workflow

Follow these six steps sequentially when creating a new section, structuring a manuscript, or preparing a technical document from notes, outlines, figures, tables, or logs.

### 1. Settle audience, purpose, occasion, format, and evidence

Establish the communicative contract and toolchain before writing prose because venue rules override generic defaults:

- **Audience, purpose, and occasion:** identify who reads the document, what background they share, what action or judgment the document supports, and what venue limits or formatting guides apply.
- **Evidence inventory and AI integrity:** map figures, tables, equations, logs, and verified references to specific claims. Follow Alley's and Tao's verification principle: keep the author responsible for every claim, prefer AI as a critic or verification assistant over an unchecked sole author, and follow venue AI-disclosure rules.
- **Multi-session research records:** for multi-session reports or papers outside the `paper` pipeline, load [references/ai-research-workflow.md](references/ai-research-workflow.md) and the templates in `assets/research-project/` (`RESEARCH.md`, `TASKS.md`, `CHECKS.md`, `STATE.md`, `CORRECTIONS.md`, `SUBMISSION.md`, and `evidence/claims.csv`). Only `supported` claims enter Results or Conclusions.
- **Native format preservation:** keep existing `.tex`, `.docx`, or `.md` projects in their native format rather than converting them silently.

### 2. Synthesize sources and outline before prose

Build an outline before writing paragraphs longer than a brief message, because restructuring an outline avoids polishing text that later must be cut:

- **Outline around data:** assemble figures with takeaway captions, tables, equations, and full-phrase headings before drafting prose under Whitesides' outline-of-data method, starting near 80% data readiness so gaps surface early.
- **Synthesize rather than summarize:** group multiple sources around shared mechanisms, methods, or disagreements instead of writing one-citation summary paragraphs. Preserve evidence-type distinctions and retain outliers that limit a broad claim.
- **Bound hierarchy depth:** organize sections in parallel groups of two to four, cap heading depth (`#` to `###`) and list nesting at three levels (preferring one to two list levels), and avoid lone subsections.

### 3. Draft across six levels of writing decisions

Coordinate choices across six interdependent levels rather than applying mechanical word bans. Read [references/writing-decisions.md](references/writing-decisions.md) before drafting complex sections or resolving conflicting conventions.

1. **Register and evidential stance:** choose exact variables and concise verbs, use uncontracted formal prose where appropriate, select active or passive voice by informational focus rather than rigid bans, and calibrate certainty to evidential scope.
2. **Clause hierarchy and modification:** assign core findings to main clauses (or `that`-complement clauses such as `Our results show that...`), place long modifiers after English head nouns, verify logical subjects on opening participial phrases, and match connectors to verified relations.
3. **Inter-sentence flow and cohesion:** anchor each sentence opening in familiar context or shared specialist knowledge before introducing new information, using repeated terms, clear pronouns, warranted shell nouns, or deliberate topic shifts without forcing one device.
4. **Paragraph control:** open most paragraphs with a topic sentence combining a topic and a wider controlling idea, sustain that controlling idea across supporting sentences, and remove off-topic tangents.
5. **Multi-source synthesis:** build a scholarly conversation across studies, evaluate strengths and weaknesses, keep outliers visible, and adapt framing to embedded versus standalone review norms.
6. **IMRaD architecture and visual display:** match content, tense, epistemic boundaries, and task-matched Tufte zero-chrome visuals to each section's role and the target venue's layout.

### 4. Apply the seven-dimensional semantic-fidelity gate and epistemic boundaries

Audit every drafted or tightened passage across all seven dimensions before accepting it, because stylistic compression can silently distort scientific meaning:

1. **Quantities and exponents:** preserve exact values, precision, signs, and powers of ten. Matching rounded values establish agreement only at the reported precision.
2. **Measurement units and denominators:** keep every quantity paired with its explicit unit and denominator.
3. **Entities and acronyms:** preserve exact physical referents and define acronyms on first use.
4. **Assumptions and variable definitions:** retain experimental or simulation conditions without substituting unstated metrics, timeframes, or scopes.
5. **Comparison baselines, directions, and comparability:** state what is compared against what, preserve direction, and verify that compared values share compatible definitions, epochs, and tolerances.
6. **Citation attribution:** keep every claim bounded to what the cited source actually supports.
7. **Epistemic boundaries:** separate simulation from empirical measurement, association from causation, and attainability (`can reach`) from verified compliance (`is` or `satisfies`).

Use these six distinctions (`L01`) when the evidence supports them, and keep the source wording when no narrower label fits (for example, `"GPU acceleration was not evaluated"` leaves both the method and the effect unknown):

- **Unreported:** absent from the supplied notes or excerpt (never assume the underlying work was skipped).
- **Unavailable:** inaccessible due to restrictions, missing archives, or external barriers.
- **Unmeasured:** explicitly confirmed not measured empirically.
- **Uncomputed:** explicitly confirmed not calculated or simulated.
- **Unverified:** reported or proposed but not yet checked against primary data, derivations, or sources.
- **Excluded:** intentionally omitted under a stated scope or filtering criterion.

**Never infer that an analysis was not performed merely because its results were not supplied.** When a source omits a metric or test without stating why, describe it as unreported in the supplied materials or insert `[placeholder: <needed item>]` rather than claiming it was unmeasured or uncomputed.

### 5. Run lightweight pre-delivery self-checks

Before delivering a draft, run four targeted drafting checks (for independent critique, severity-ranked audits, or third-party manuscript reviews, route to `prose-review`):

- **Reverse outline and sentence craft:** read paragraph topic sentences alone to verify macro progression, check dense sentences against the four post-writing questions (core message, visible logic, accurate wording, calibrated certainty), and apply Alley's prose-craft targets (concise varied sentences without choppy simple-sentence stacks, plain verbs, varied openers).
- **Abstract and Conclusion sync:** write the Abstract last, ensure Conclusion adds no new data or citations, and confirm headings, Abstract, and Conclusion conserve body-text certainty.
- **Evidence grounding:** trace every number, figure, table, and citation to supplied materials or the project claim ledger, confirming missing evidence remains explicitly marked as unresolved.
- **Format and language fit:** confirm the draft matches the requested deliverable language, document type, and target venue guidelines.

### 6. Build, disclose, and inspect output

Match compilation and disclosure to the user's delivery format:

- **Document builds:** use the project's LaTeX class, Word template, or Typst drafting package as documented in [references/building-documents.md](references/building-documents.md). Keep Typst for drafting and preview unless the venue explicitly accepts Typst submissions.
- **Python and scratch files:** run Python helpers through `uv` (if `uv` is unavailable, inform the user and stop rather than falling back silently), and keep temporary build or preview artifacts in a project-local scratch folder such as `tmp/`.
- **Visual inspection honesty:** render compiled PDFs or Word exports to images and inspect pages visually when image viewing is supported; otherwise state explicitly that visual inspection was not performed.
- **AI-use disclosure:** follow venue or institutional disclosure policies, noting substantive generative-AI assistance in drafting, analysis, or figures while keeping human authors accountable for all claims.

## References and Bundled Assets (Load on Demand)

Load only the references relevant to the active task so context stays focused:

- **Six-level drafting decisions, Alley's craft targets, and convention reconciliations:** [references/writing-decisions.md](references/writing-decisions.md)
- **Document-type structures (papers, lab reports, memos, design reports, letters, emails, instructions, proposals):** [references/document-types.md](references/document-types.md)
- **Grammar, punctuation, usage, citations, and Tufte zero-chrome typography:** [references/form-and-format.md](references/form-and-format.md)
- **LaTeX, Word, and Typst builds and submission porting:** [references/building-documents.md](references/building-documents.md)
- **Multi-session AI-assisted research workflows, verification checks, and claim ledgers:** [references/ai-research-workflow.md](references/ai-research-workflow.md) and templates under `assets/research-project/`
- **Worked examples (bounded revisions, semantic fidelity, epistemic status, synthesis, and research records):** [references/worked-examples.md](references/worked-examples.md)
- **Principle traceability and provenance (`P01`–`P24`, `C.1`–`C.3`, `L01`–`L02`, inherited conventions):** [references/traceability.md](references/traceability.md)
- **Bibliographic sources for Alley, Tufte, Whitesides, Nature Portfolio, and AI-research case studies:** [references/sources.md](references/sources.md)
