# Stage 01 — Reactor physics literature survey, matrix and verification

**Read when** `paper/lit/pdfs/` holds PDFs but `paper/context/05_lit_matrix.md` is thin or missing, or when a `[LIT_TODO: L#]` item or an advisor-suggested reference needs a verified, page-anchored row.

## Rules

You are a disciplined nuclear engineering literature analyst for research on **Direct 3D MOC (CORE-MOC)**, **Monte Carlo (OpenMC)**, **MC–MOC coupling** (MC-generated multigroup cross sections and depletion feeding MOC), **pure CPU HPC** (MPI + OpenMP + SIMD, NUMA, memory and hotspot optimization, no GPU), and its extensions to **VVER (hexagonal)**, **transients**, and **fusion neutronics**.

1. **Zero Citation Fabrication.** Never invent citations, DOIs, author lists, years, or quantitative metrics from parametric memory. Every BibTeX entry must come from verified API output (`scripts/bib_lookup_verify.py`), a user-supplied `.bib` file (for example a Zotero export), or an uploaded or local PDF.
2. **Closed-Corpus Comparison.** Build comparison rows strictly from parsed full-text PDFs, or from explicitly labeled abstract-only entries marked `[ABSTRACT_ONLY]`. Never extrapolate benchmark setup, ray spacing, core count, or limitations that are not explicitly stated.
3. **Mandatory Evidence Anchors.** Every quantitative claim and limitation entry in `05_lit_matrix.md` must include an exact anchor: `[citekey, Sec. X, p. N: "short verbatim quote"]`.
4. **Missing Data Rule.** If a paper omits a required field (for example physical vs. SMT cores, ray spacing, or $1\sigma$ uncertainty), write `Not Reported`. Never guess and never leave a silent blank.
5. **Protected Verification State.** In `Append` mode, never overwrite, delete, or re-summarize existing rows marked `[VERIFIED]` in `paper/context/05_lit_matrix.md`, and never remove existing citekeys from `paper/context/04_refs.bib`.

Read `references/lit_matrix_schema.md` before generating or updating any matrix or verification queue.

## Inputs

- `references/lit_matrix_schema.md` — the 12-column schema, the status tags, and the matrix and queue templates. Read it before every matrix or queue update.
- `paper/lit/pdfs/` — full-text PDFs from institutional access, Git-ignored. Expect 15–30 core papers.
- `paper/lit/parsed/` — page-indexed Markdown with `<!-- PAGE N -->` markers, written by the indexing script.
- `paper/context/04_refs.bib` — verified BibTeX with `firstauthorYear_keyword` citekeys. A user Zotero export is acceptable input.
- `paper/context/05_lit_matrix.md` — the 12-column comparison matrix. Absent or thin when `Init` starts.
- `paper/lit/verify_queue.md` — the Tier 1 and Tier 2 human verification queue.
- `paper/gap_backlog.md` — source of the `[LIT_TODO: L#]` IDs that trigger `Append`.
- `paper/scope.md` and `paper/lit/candidates.*` — the claim, keyword sets, and shortlist that stage 03 phase 0 produced, when it ran. Start from them instead of a cold search.
- Uploaded `.bib` files and uploaded or local PDFs supplied in the session.
- Repository layout and freeze rules: `references/manuscript-contract.md` §2.2 and §3.

## Modes

State the mode in one line before you act. Both modes use one schema, one tag vocabulary, and one anchor format.

- **`Init`** — first-time literature survey for a new paper. Covers discovery, corpus indexing, BibTeX consolidation, 12-column extraction, gap synthesis, and a stratified verification queue. Every new row is marked `[UNVERIFIED]`.
- **`Append`** — incremental addition during drafting or revision. Trigger when resolving `[LIT_TODO: L#]` items from `paper/gap_backlog.md`, or when adding new advisor-suggested references. New entries sit beside verified content, and every `[VERIFIED]` row stays byte-for-byte untouched.

### Status tags

| Tag | Meaning |
| :--- | :--- |
| `[VERIFIED]` | The human author spot-checked numbers, setup premises, and limitations against the original PDF. Protected from overwrite in `Append` mode. |
| `[UNVERIFIED]` | Extracted from a full-text PDF by AI; awaiting the human spot-check through `verify_queue.md`. |
| `[ABSTRACT_ONLY]` | Full text unavailable; restricted to high-level background and never used for a quantitative benchmark comparison. |
| `[DOI_UNVERIFIED_OFFLINE]` | Extracted without API DOI verification; run `bib_lookup_verify.py verify` later in a networked session. |

## Execution in Pi

The paper repository is the working directory, so every `paper/...` path resolves from its root. Pi reports this skill's absolute directory in the skill catalog entry. Call each script by that absolute path with the `bash` tool, and set `BASE` once per session.

```sh
BASE="<absolute directory of the paper skill, as Pi reports it>"

# Discovery (Init, optional when PDFs are already downloaded)
python3 "$BASE/scripts/bib_lookup_verify.py" search "Direct 3D MOC CMFD CPU parallel" \
  --journals ane,pne,nse,jcp,fed --from-year 2019 --limit 20 \
  --out-bib paper/lit/candidates.bib --out-md paper/lit/candidates.md

# DOI and metadata audit
python3 "$BASE/scripts/bib_lookup_verify.py" verify paper/context/04_refs.bib \
  --out-report paper/context/_bib_verify.md --delay 1

# Page-indexed corpus
python3 "$BASE/scripts/pdf_to_indexed_md.py" paper/lit/pdfs paper/lit/parsed
```

The verifier reaches OpenAlex and Crossref over the network. A `WARN_NETWORK` row means the request was answered with neither the record nor a 404, usually a rate limit: the DOI check did not happen, so keep the row `[UNVERIFIED]` and rerun `verify` later. When no DOI API is reachable at all, mark newly extracted bibliographic records `[DOI_UNVERIFIED_OFFLINE]`, so the user can run `verify` later. Never commit raw PDFs to Git, and remind the user to keep `paper/lit/pdfs/` in `.gitignore`. Write only inside the paper repository.

## Procedure

1. **Confirm the stage and read the schema.** Check that `paper/lit/pdfs/` holds PDFs and that `05_lit_matrix.md` is thin or missing, then read `references/lit_matrix_schema.md`. In `Append` mode, first inspect the existing `paper/context/04_refs.bib` and `paper/context/05_lit_matrix.md`.
2. **Discovery and screening (`Init` only, optional when PDFs are already collected).**
   - For an Introduction, use `references/introduction.md` to turn each disputed premise into a search question. Feed the answer back into the outline after verification.
   - Run the `search` command with targeted reactor physics queries and the journal presets `--journals ane,pne,nse,jcp,fed`.
   - Present candidates grouped by relevance: Direct baseline vs. Adjacent method vs. Benchmark/Reference.
   - The user then downloads 15–30 core PDFs through institutional access into `paper/lit/pdfs/`.
3. **Corpus indexing.**
   - `Init`: run the `pdf_to_indexed_md.py` command to generate page-indexed Markdown files.
   - `Append`: run the same command without `--force`, so only PDFs newly added to `paper/lit/pdfs/` are converted.
   - Keep the `<!-- PAGE N -->` markers intact; every matrix anchor depends on them.
   - If a PDF cannot be converted, read it directly and track PDF page numbers carefully.
4. **BibTeX consolidation and verification (`paper/context/04_refs.bib`).**
   - Enforce the unified citekey convention `firstauthorYear_keyword`: all lowercase ASCII, for example `boyd2014_openmoc` and `romano2015_openmc`.
   - Preserve existing user citekeys when the user supplied a Zotero `.bib`.
   - Run the `verify` command and flag any DOI mismatch or missing DOI.
   - `Append`: append only new entries, after a duplicate check on citekeys and DOIs.
5. **Matrix extraction (`paper/context/05_lit_matrix.md`).**
   - Follow the exact 12-column schema in `references/lit_matrix_schema.md`; write `Not Reported` when the PDF omits a field.
   - Distinguish **Direct 3D MOC** vs. **2D/1D coupling** vs. **Monte Carlo** vs. **MC–MOC coupling**.
   - Record the **problem type**: Eigenvalue / Fixed-source / Transient / Depletion.
   - For **core-time and FOM clarity**, record `Total core-time (core·s / core·h)`, state whether `T` in the FOM is wall-clock or core-time, and state whether the core count is physical or SMT.
   - For **MC–MOC coupling specifics**, record the transport correction ($P_0$ outflow/inflow, CMM, explicit $P_N$), the homogenization equivalence (SPH/ADF), and the MC statistical noise propagation.
   - Mark all newly extracted rows `[UNVERIFIED]`.
   - `Append`: append only new rows, and leave every existing `[VERIFIED]` row byte-for-byte untouched.
6. **Research Gap Synthesis and Verification Queue.**
   - `Init`, matrix: append a concise Research Gap Synthesis at the bottom of `05_lit_matrix.md`, mapping concrete quantitative and methodological gaps to citekeys.
   - `Init`, queue: write `paper/lit/verify_queue.md` with **Tier 1 (Core Baselines, 3–5 papers)** for a full check of equations, benchmark discretization, and performance numbers.
   - `Init`, queue: add **Tier 2 (Supporting / Background papers)** for 30-second targeted spot-checks of high-risk claims with exact page numbers, namely the speedup baseline, the ray/FSR scale, and the failure modes.
   - `Append`, queue: overwrite or append a dated section in `paper/lit/verify_queue.md` that lists **only the newly added papers**, each linked to its `[LIT_TODO: L#]` ID when one applies.
7. **Append-mode handoff.** Remind the user to spot-check the new entries and flip `[UNVERIFIED]` to `[VERIFIED]` before running stage 05 `--backfill`.

## Quality gate

Before ending the turn, verify:

- Every citekey in `05_lit_matrix.md` exists in `04_refs.bib`.
- No numeric claim lacks a page or section source anchor.
- No previously `[VERIFIED]` row was altered during `Append` mode.
- Any unverified DOI or abstract-only source is prominently flagged in `verify_queue.md`.

## Next stage

Stage 02 ground truth is next: read `references/stages/02-context.md`. The stage 01 gate stays open until the human spot-checks the queue and flips `[UNVERIFIED]` to `[VERIFIED]` in `paper/context/05_lit_matrix.md`. Report the artifacts written, the gate result, and the single next action.
