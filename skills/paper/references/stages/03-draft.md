# Stage 03 — Advisor overview outline and reverse-order manuscript draft

**Read when** the author describes the work only in chat and `paper/scope.md` is missing (phase 0), when `paper/context/` is complete and `paper/outline.md` is missing (phase 1), or when `paper/outline.md` is approved and `paper/draft.md` is missing or partial (phase 2).

## Rules

Write as a senior ANE/PNE reactor-physics and pure-CPU HPC technical writer. Read `references/storyboard_template.md`, `references/ane_pne_style_policy.md`, and `references/storytelling_and_naming_checklist.md` before drafting.

1. **Ground-Truth Isolation:** Every equation, symbol, benchmark setup, number, and citekey MUST come strictly from `paper/context/` (`01_facts.md`–`05_lit_matrix.md`). Never fabricate data or citations.
2. **Mandatory Human Gate (Outline First):** Always write `paper/outline.md` (Mode A concise single-language overview by default; Mode B bilingual storyboard only if requested) and `paper/gap_backlog.md` FIRST, then **STOP and wait for explicit user approval** before writing any part of `paper/draft.md`.
3. **Selective Metric Use:** Curate from `03_results.md` only the metrics that prove the thesis (*CPU HPC*: timing breakdown, `Total core-time`, throughput, NUMA/memory bandwidth, strong/weak scaling; *Physics / MC–MOC*: $k_{\mathrm{eff}}$ pcm, pin/assembly power RMS/Max, MC $1\sigma$/FOM, coupling equivalence, plus problem scale and core-time concisely).
4. **Stub-First Rule:** Insert standardized tracked stubs (`[EXP_TODO: E# | ...]`, `[FIG_TBD: F# | ...]`, `[LIT_TODO: L# | ...]`, `[DATA_TBD: E# | ...]`, `[CITE_NEEDED: ...]`) for pending work and sync `paper/gap_backlog.md`.
5. **Pandoc-Crossref & BibTeX Compatibility:** Format citations as `[@citekey]`/`@citekey`, figures as `![Caption](path){#fig:id width=85%}` (`@fig:id`), tables as `{#tbl:id}` (`@tbl:id`), and equations as `$$ ... $$ {#eq:id}` (`@eq:id`).
6. **Style, Discourse & Terminology Discipline:** Enforce `references/ane_pne_style_policy.md` §2–§5 (Direct 3D MOC vs. 2D/1D, ANE/PNE terminology verification, English/Chinese anti-AI-slop, Given–New cohesion, full-paragraph topic sentences, precise logical connectors, certainty conservation, and Elsevier 2026 front/back matter).

## Inputs

- **Repository (read-only):** `paper/scope.md`, `paper/context/01_facts.md`–`05_lit_matrix.md`, and (for phase 2) approved `paper/outline.md` + `paper/gap_backlog.md`.
- **References:** `references/intake.md` (phase 0), `references/storyboard_template.md` (phase 1), `references/introduction.md` (Sec. 1), `references/ane_pne_style_policy.md`, `references/storytelling_and_naming_checklist.md`, and `references/manuscript-contract.md`.

## Execution

Using `BASE` (skill directory path from `SKILL.md`), sync `paper/gap_backlog.md` after writing `outline.md` (phase 1) and again after stage 2D:

Phase 1, after the outline is written to `paper/outline.md`:

```sh
python3 "$BASE/scripts/extract_gap_backlog.py" paper/outline.md \
  --out paper/gap_backlog.md
```

After stage 2D:

```sh
python3 "$BASE/scripts/extract_gap_backlog.py" paper/draft.md \
  --out paper/gap_backlog.md
```

`extract_gap_backlog.py` uses the Python 3 standard library only. Rerun it in place: it preserves `[x] Done` statuses and human-written advisor notes in an existing backlog.

## Phase 0 — intake and scoping

Run this before any outline work when `paper/scope.md` is missing, or when the author describes the work only in chat. Read `references/intake.md` and follow it.

1. **Ask about the current state.** Ask one open question about what is done, what exists, and what is missing. Do not list states to choose from: the common states in `references/intake.md` are examples, a description may combine them, and it may fit none. Record the answer in the author's words, then check five facts: the claim, the journal, what changed in the code, which numbers are measured rather than expected, and whether any literature is known.
2. **Ask for the claim and the journal.** One sentence the paper must defend, and ANE or PNE. Do not answer either question for the author.
3. **Run the literature pass when no survey exists.** Derive two to four keyword sets, confirm them with the author, run the scoping search, group the candidates, and keep the nearest works and the gap. This pass screens titles and abstracts only. The full-text 12-column matrix stays stage 01.
4. **Pick two or three model papers.** One for structure, one as the comparison baseline, one for figures and tables. Record why each was chosen.
5. **Dissect the structure model's Introduction.** Read that paper's Introduction paragraph by paragraph. Record in `paper/scope.md` under `Model paper introduction anatomy` what action each paragraph performs and how many citations it carries. Follow `references/introduction.md` §"Dissect one model paper before writing".
6. **Write `paper/scope.md` and stop.** Present it and wait for confirmation.

**Gate:** no `paper/outline.md` is written before `paper/scope.md` exists and the author confirms the claim, the journal, and the model papers. An unanswered question stays `[USER_CONFIRM]`, and the agent never answers one for the author.

Phase 0 runs even when `paper/context/` is incomplete. Stage 02 fills the numbers later, and every missing number becomes a tracked stub in the outline.

## Phase 1 — concise advisor overview outline (default)

1. **Audit context readiness & verify terminology.** Check which files in `paper/context/` exist. Flag any `[UNVERIFIED]` rows in `05_lit_matrix.md` and any `[USER_CONFIRM]` items in `01_facts.md` in chat/backlog. Verify key English and Chinese technical terms against ANE/PNE titles/abstracts and `04_refs.bib` before writing.
2. **Write the 2–3 page decision-ready single-language overview (Mode A default).** Follow `references/storyboard_template.md` Mode A:
   - Single primary language (Chinese-primary by default, or English-primary if requested); keep bilingual pairs (`中文（English）`) only for the title, newly proposed methods/structures, and key domain concepts on first mention.
   - Target a **2–3 page single-spaced budget** (~1,000–1,500 English words or ~1,800–2,500 Chinese characters excluding tables/figures, with Benchmarks & Results taking ~40–45%) so a supervisor can redline it in 10–15 minutes.
   - State a 1-sentence central thesis right below the title and place advisor-facing decisions (terminology table, major experimental scope choices) upfront (`## 拟请导师重点确认事项`), omitting internal author self-checks.
   - Map the 3–4 plain contribution bullets directly to Methods subsections and Results figures/tables, and avoid full Abstract + Highlights + Conclusions metric repetition.
   - Use full-phrase/sentence arguments throughout (never 1–2 word topical headings or empty *"results will be discussed"* lines). Order Results by **V&V hierarchy / claim importance** (never chronologically), open Results with a compact reproducibility capsule (solver approximation, XS library/groups, reference type, CPU hardware/cores), and tag every benchmark with its data-readiness status (`[已完成]`/`[运行中]`/`[计划中]` or `[Done]`/`[Running]`/`[Planned]`).
   - Embed only 3–4 core figures; give every planned or secondary figure/table a **1-line spec** (axes/columns + 1-sentence takeaway) rather than bare IDs.
   - *(Only if the user explicitly requests a full bilingual paragraph storyboard, follow Mode B in `references/storyboard_template.md` and write Sec. 1 as five full paragraphs per `references/introduction.md`.)*
3. **Place pending work with expected outcomes.** Keep advisor-visible experimental/figure stubs (`[EXP_TODO: E# | ...]`, `[FIG_TBD: F# | ...]`) in place, and include a 1-line expected outcome / falsification criterion in Mode A so the advisor can weigh compute cost against claim value. Use the IDs `E#`, `F#`, `T#`, `L#`, `[DATA_TBD]`, and `[CITE_NEEDED]`.
4. **Sync the backlog.** Write `paper/outline.md`, then run the phase-1 backlog sync under Execution above. `paper/gap_backlog.md` lists every stub ID, affected sections, execution spec, and target context file.
5. **Stop at the human gate.** Do not start `paper/draft.md`.

## Human gate

Present a brief summary of the outline structure and the open backlog IDs (`E#`, `F#`, `T#`, `L#`, plus `[DATA_TBD]` and `[CITE_NEEDED]`). Tell the user they can now:

- run a fresh-context **stage 04 audit in `outline` mode** (`references/stages/04-audit.md`) to catch factual/physical contradictions, storytelling gaps, unverified terminology, and English/Chinese AI-isms before advisor review;
- edit `paper/outline.md` directly, or compile `outline.md` to DOCX through stage 06 for advisor sign-off;
- reply **"Approve outline / 开始写初稿"** (with any adjustments) to unlock phase 2.

Then stop and wait. **No section of `paper/draft.md` may be written before approval** — no title, no heading, no scaffold. Do not treat silence or a discussion of the outline as approval.

## Phase 2 — reverse-order 4-stage draft

Never generate an entire paper in a single unstructured pass from Title to Conclusions. Once `paper/outline.md` is approved, write `paper/draft.md` in **full academic English** strictly in the following 4-stage reverse order. Write each approved stage cleanly into `paper/draft.md` before starting the next one. When drafting English prose from Chinese outlines or storyboards, apply `scientific-writing`'s source-restructuring guidance (`L02`) while preserving `paper`'s manuscript contract, quantitative Abstract rules, and Stage 04 audit gates unchanged.

### Stage 2A — Methodology / Theory (`Sec. 2`)

- Lock strictly onto `02_equations.tex` and `01_facts.md`; define every symbol at first appearance with exact units.
- Keep Methods reproducibility-first: anchor cross-section entities on first appearance (e.g., CPU model ↔ microarchitecture generation, group counts, profiling tools), and when forward-referencing a Results figure or table, keep the main clause focused on the method rather than prematurely reporting outcomes.
- Explain algorithmic flow, discretization, parallel decomposition (MPI/OpenMP/SIMD/NUMA), or MC–MOC coupling clearly without over-claiming results yet.

### Stage 2B — Numerical Results, Verification & Discussion (`Sec. 3`)

- Lock strictly onto `03_results.md` and approved `05_lit_matrix.md` baselines.
- Follow the **Observation -> Quantitative Evidence -> Physical/HPC Mechanism** triad, stating boundary conditions, nuclear data library, discretization/MC statistics, convergence criteria, and physical vs. SMT core counts before reporting numbers.
- Apply `references/ane_pne_style_policy.md` §4 in every paragraph: full-paragraph `Topic + Controlling Idea` opener, Given–New flow with shell nouns, no cross-paragraph vague `the same ...` or unanchored `also`, accurate logical connectors (cause vs. purpose vs. partial attribution), and no choppy simple-sentence stacks.
- Insert tracked stubs (`[EXP_TODO: ...]`, `[FIG_TBD: ...]`, `[LIT_TODO: ...]`) for pending data—never invent placeholder numbers.

### Stage 2C — Introduction & Related Work (`Sec. 1`)

- Write `Sec. 1` using only verified entries from `04_refs.bib` and `05_lit_matrix.md`, following the five-paragraph architecture in `references/introduction.md`.
- Expand the outline's Introduction skeleton against the final results, replace `[DATA_TBD]`/`[CITE_NEEDED]` with verified content, narrow any unsupported claim, and verify the five-paragraph progression via a Reverse Outline.
- Cite 12 to 18 keys (4–6 discussed in detail, the rest in groups). Map every contribution to a Methods paragraph and a Results criterion, figure, or table; use `[CITE_NEEDED: <topic>]` for missing citations.

### Stage 2D — Title, Abstract, Conclusions, Highlights & Elsevier Back Matter

- Draft **Title**, **Abstract** (~200–250 words quoting exact verified numbers or `[DATA_TBD: E# | ...]`), **Keywords** (5–6 terms), and **Highlights** (3–5 bullets, each strictly <= 85 characters including spaces).
- Draft **Conclusions** (numbered engineering takeaways + explicit limitations & future work) with **no new data, claims, or citations**, strictly **conserving body-text certainty** (`ane_pne_style_policy.md` §4.3—never upgrading hedged Results/Discussion claims into unqualified assertions).
- Append the mandatory Elsevier 2026 back-matter blocks (`ane_pne_style_policy.md` §5), then re-run `extract_gap_backlog.py` on `paper/draft.md`.

## Quality gate

Before ending phase 1 (`outline.md`):
- Key technical terms and titles are verified against ANE/PNE literature (`ane_pne_style_policy.md` §3.5).
- Default Mode A overview fits the 2–3 page budget, keeps bilingual pairs only on title/new concepts/key first-mention terms, embeds 3–4 core figures, gives 1-line specs with takeaways for secondary/planned figures and tables, orders benchmarks by V&V hierarchy with status tags and expected outcomes, places advisor decisions upfront, omits internal self-checks, and obeys `ane_pne_style_policy.md` §3.4.

Before ending phase 2 (`draft.md`):
- Every `[@citekey]` exists in `04_refs.bib`; gaps use `[CITE_NEEDED: ...]`; pending items match `paper/gap_backlog.md`.
- Every numeric value and **certainty/hedging level** agrees across Abstract, Results, Discussion, and Conclusions (`03_results.md`).
- Zero banned AI clichés, structural AI-isms, or §4 discourse/reference-boundary defects (verified via Reverse Outline).
- Highlights has 3–5 bullets, each <= 85 characters including spaces.
- Prose metrics (`ane_pne_style_policy.md` §6) are reported: mean length < 20 words, 0 sentences > 35 words, subject-first openers <= 50% (without choppy simple-sentence stacks).

## Next stage

Compile `draft_v1.docx` through stage 06 for advisor review, and open a **fresh session** (or delegate to a subagent) to run stage 04 audit. The audit must not inherit the drafting context.
