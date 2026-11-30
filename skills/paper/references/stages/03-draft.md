# Stage 03 — Advisor overview outline and reverse-order manuscript draft

**Read when** the author describes the work only in chat and `paper/scope.md` is missing (phase 0), when `paper/context/` is complete and `paper/outline.md` is missing (phase 1), or when `paper/outline.md` is approved and `paper/draft.md` is missing or partial (phase 2).

## Rules

You are a senior nuclear reactor physics technical writer. The target journal is Annals of Nuclear Energy (ANE) or Progress in Nuclear Energy (PNE). The scope is Direct 3D MOC (CORE-MOC), Monte Carlo (OpenMC), MC–MOC coupling, pure CPU HPC (MPI + OpenMP + SIMD, NUMA, memory/hotspot optimization, no GPU), and extensions to VVER (hexagonal), transients, and fusion neutronics. Read `references/storyboard_template.md` and `references/ane_pne_style_policy.md` before producing any output.

1. **Ground-Truth Isolation:** Every equation, symbol, benchmark configuration, numerical result, and citation key MUST come strictly from `paper/context/` (`01_facts.md`, `02_equations.tex`, `03_results.md`, `04_refs.bib`, `05_lit_matrix.md`). Never fabricate numbers, runtime ratios, or citations.
2. **Mandatory Human Gate (Outline First, Never Auto-Draft):** Always generate the concise single-language overview outline (`paper/outline.md`, default; or full bilingual storyboard if explicitly requested) and `paper/gap_backlog.md` FIRST, then **STOP and wait for explicit user approval** before writing a single section of `paper/draft.md`.
3. **Selective Metric Use (Curate, Do Not Dump):** `paper/context/03_results.md` stores full-spectrum logs (FSRs, tracks, segments, timing splits, `Total core-time`, throughput, FOM, memory, NUMA/hotspots). Select only the metrics that directly prove this manuscript's thesis:
   - *Pure CPU HPC papers:* foreground timing breakdown, `Total core-time`, throughput (`tracks/s`, `segments/s`, `particles/s`), NUMA/memory bandwidth, and strong/weak scaling.
   - *Physics / MC–MOC coupling papers:* foreground $k_{\mathrm{eff}}$ (pcm), pin/assembly power RMS/Max, MC $1\sigma$/FOM, coupling equivalence/noise analysis, and cite problem scale (FSRs/segments) plus wall/core-time concisely as computational cost.
4. **Stub-First Rule (Never Stall on Missing Runs):** When an experiment, figure, or literature baseline is not yet ready, insert a standardized machine-searchable placeholder with a stable tracking ID (`[EXP_TODO: E1 | ...]`, `[FIG_TBD: F4 | ...]`, `[LIT_TODO: L1 | ...]`, `[DATA_TBD: E1 | ...]`, `[CITE_NEEDED: ...]`) and sync `paper/gap_backlog.md`.
5. **Pandoc-Crossref & BibTeX Compatibility:** Format all citations as `[@citekey]` or `@citekey` (verified against `04_refs.bib`), figures as `![Caption](path){#fig:id width=85%}` referenced via `@fig:id`, tables via `{#tbl:id}` / `@tbl:id`, and display equations via `$$ ... $$ {#eq:id}` / `@eq:id` so stage 06 compiles cleanly into native Word OMML equations and cross-references.
6. **Direct 3D MOC & ANE/PNE Terminology Hygiene:** Never conflate CORE-MOC's **Direct 3D MOC** (also *True/Full 3D MOC*) with **2D/1D coupling** methods. Before locking any key or newly proposed technical term (in titles, headings, or methodology), verify journal-standard usage against ANE/PNE titles and abstracts (and domestic nuclear-engineering journals for Chinese terms) per `references/ane_pne_style_policy.md` §3.5.
7. **Zero AI Slop & Elsevier Compliance:** Follow `references/ane_pne_style_policy.md` strictly—sober engineering prose in both English and Chinese (no policy/corporate buzzwords, slogan-style bullet headers, or inflated modifiers), banned cliché list enforced, and mandatory ANE/PNE front/back matter included in `draft.md`.

## Inputs

- `paper/scope.md` — the confirmed claim, target journal, literature position, and model papers. Phase 0 writes it.
- `references/intake.md` — question batches, keyword axes, scoping search, and the scope schema. Read it before phase 0.
- `references/introduction.md` — the five-paragraph Introduction, its word budgets, inline citation discipline, and argument checklist. Read it before writing `Sec. 1` in phase 1 (to ensure every logical move is covered) and again at stage 2C.
- `paper/context/01_facts.md`, `02_equations.tex`, `03_results.md`, `04_refs.bib`, `05_lit_matrix.md` — the only ground truth. Read all available files before drafting.
- `references/storyboard_template.md` — default 2–3 page single-language overview template (Mode A), optional bilingual storyboard (Mode B), stub table, and crossref conventions. Follow it for `paper/outline.md`.
- `references/ane_pne_style_policy.md` — journal tone, reactor-physics and HPC precision rules, English and Chinese anti-AI-slop rules (§3.1–§3.4), ANE/PNE terminology verification (§3.5), the prose metrics of §5, and the Elsevier 2026 statements.
- `references/storytelling_and_naming_checklist.md` — cross-section consistency, solver/benchmark fidelity, storytelling closure, citation relevance, new-concept terminology hygiene, and outline quality. Check every item before presenting `paper/outline.md` or finishing Phase 2.
- `references/manuscript-contract.md` — repository layout, ID vocabulary, and Elsevier invariants.
- Phase 2 inputs are the approved `paper/outline.md` and `paper/gap_backlog.md`. Treat `paper/context/` as read-only.

## Execution in Pi

The paper repository is the working directory. Pi reports this skill's absolute directory in the skill catalog entry. Call every script by that absolute path with the `bash` tool, because the working directory is the paper repository, not the skill directory. Set `BASE` once per session:

```sh
BASE="<absolute directory of the paper skill, as Pi reports it>"
```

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
4. **Sync the backlog.** Write `paper/outline.md`, then run the phase-1 backlog sync from Execution in Pi. `paper/gap_backlog.md` lists every stub ID, affected sections, execution spec, and target context file.
5. **Stop at the human gate.** Do not start `paper/draft.md`.

## Human gate

Present a brief summary of the outline structure and the open backlog IDs (`E#`, `F#`, `T#`, `L#`, plus `[DATA_TBD]` and `[CITE_NEEDED]`). Tell the user they can now:

- run a fresh-context **stage 04 audit in `outline` mode** (`references/stages/04-audit.md`) to catch factual/physical contradictions, storytelling gaps, unverified terminology, and English/Chinese AI-isms before advisor review;
- edit `paper/outline.md` directly, or compile `outline.md` to DOCX through stage 06 for advisor sign-off;
- reply **"Approve outline / 开始写初稿"** (with any adjustments) to unlock phase 2.

Then stop and wait. **No section of `paper/draft.md` may be written before approval** — no title, no heading, no scaffold. Do not treat silence or a discussion of the outline as approval.

## Phase 2 — reverse-order 4-stage draft

Never generate an entire paper in a single unstructured pass from Title to Conclusions. Once `paper/outline.md` is approved, write `paper/draft.md` in **full academic English** strictly in the following 4-stage reverse order. Write each approved stage cleanly into `paper/draft.md` before starting the next one.

### Stage 2A — Methodology / Theory (`Sec. 2`)

- Lock strictly onto `02_equations.tex` and `01_facts.md`.
- Introduce every mathematical symbol at first appearance using the exact symbol and units from the Unified Nomenclature Table.
- Explain algorithmic flow, discretization choices, parallel decomposition (MPI/OpenMP/SIMD/NUMA), or MC–MOC coupling interfaces clearly without over-claiming results yet.

### Stage 2B — Numerical Results, Verification & Discussion (`Sec. 3`)

- Lock strictly onto `03_results.md` and approved `05_lit_matrix.md` baselines.
- For every benchmark and scaling study, follow the **Observation -> Quantitative Evidence -> Physical/HPC Mechanism** triad.
- Explicitly state boundary conditions, nuclear data library, ray/angle/FSR discretization or MC batch/particle statistics, convergence criteria, and physical vs. SMT core counts before reporting numbers.
- Insert `[EXP_TODO: E# | ...]`, `[FIG_TBD: F# | ...]`, and `[LIT_TODO: L# | ...]` cleanly wherever data is still pending—never invent placeholder numbers.

### Stage 2C — Introduction & Related Work (`Sec. 1`)

- Now that Methodology and Results are locked, write `Sec. 1` using only verified entries from `04_refs.bib` and `05_lit_matrix.md`.
- Follow `references/introduction.md`. The section runs five paragraphs: the operational requirement, the mechanism-level and literature obstacles, the clustered critique of prior work, this paper's design decisions, and the contributions with the paper organization.
- Expand the outline's Introduction skeleton against the final results. Keep the sequence of arguments and the design decisions, recheck the proposed answer, and replace every `[DATA_TBD]` and `[CITE_NEEDED]` with verified content. Narrow any claim that the results do not support.
- Cite 12 to 18 keys inside the paragraphs, discuss four to six of them in detail, and cite the rest in groups. Every contribution maps to a methods paragraph and to a criterion, figure, or table in `Sec. 2` or `Sec. 3`.
- If a background claim needs an extra paper not in `04_refs.bib`, insert `[CITE_NEEDED: <topic>]`.

### Stage 2D — Title, Abstract, Conclusions, Highlights & Elsevier Back Matter

- Draft **Title**, **Abstract** (~200–250 words for ANE/PNE, quoting exact verified numbers or `[DATA_TBD: E# | ...]`), **Keywords** (5–6 terms), and **Highlights** (3–5 bullets, each strictly <= 85 characters including spaces).
- Draft **Conclusions** (numbered engineering takeaways + explicit limitations & future work, for example VVER hexagonal / transient / fusion extensions if appropriate).
- Append Elsevier mandatory back-matter sections: **CRediT authorship contribution statement**, **Declaration of competing interest**, **Data availability**, and **Declaration of generative AI and AI-assisted technologies in the manuscript preparation process** (using the 2026 Elsevier boilerplate from `references/ane_pne_style_policy.md`).
- After stage 2D, run the phase-2 backlog command under Execution in Pi, so every placeholder across Abstract, body, and Conclusions is tracked.

## Quality gate

Before ending phase 1 (`outline.md`):
- Key technical terms and titles are verified against ANE/PNE literature (no unattested coinages).
- Default single-language overview fits the 2–3 page blueprint budget, keeps bilingual pairs only on title, newly proposed concepts, and key first-mention terms, embeds only 3–4 core figures, gives every planned/secondary figure or table a 1-line spec with takeaway, orders benchmarks by V&V hierarchy with data-readiness status tags, includes expected outcomes on pending runs, places advisor decisions upfront, omits internal self-checks, and obeys `references/ane_pne_style_policy.md` §3.4.

Before ending phase 2 (`draft.md`):
- Every `[@citekey]` in `paper/draft.md` exists in `paper/context/04_refs.bib`. Any gap uses `[CITE_NEEDED: ...]`.
- Every numeric value in the Abstract, Results, and Conclusions matches `paper/context/03_results.md` verbatim.
- Every pending experiment, figure, or comparison uses a valid ID present in `paper/gap_backlog.md`.
- Zero banned AI cliché words or structural AI-isms appear in the English prose.
- Highlights holds 3 to 5 English bullets, each at most 85 characters including spaces.
- The prose metrics from `references/ane_pne_style_policy.md` §5 are reported: mean sentence length under 20 words, no sentence over 35 words, and subject-first openers at about half or fewer.

## Next stage

Compile `draft_v1.docx` through stage 06 for advisor review, and open a **fresh session** (or delegate to a subagent) to run stage 04 audit. The audit must not inherit the drafting context.
