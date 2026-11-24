# Stage 05 — Surgical minimal-diff revision, backfill and ANE/PNE submission pack

**Read when** `paper/review/audit_report.md`, `paper/review/comments.md`, inline `<!-- AI: ... -->` directives, or open `gap_backlog.md` IDs need a conservative revision of `paper/draft.md` — the single source of truth (SSOT) — for an ANE or PNE manuscript on Direct 3D MOC (CORE-MOC), Monte Carlo (OpenMC), MC–MOC coupling, or pure CPU HPC.

## Rules

1. **Minimal-diff discipline (能不动就不动).** Never rewrite untouched paragraphs or rephrase author-verified sentences outside the exact feedback scope. Every edit must trace back to a specific tracking ID: `D#` inline directive, `C#`/`TC#` advisor comment or tracked change, `A#` audit finding, or `E#`/`F#`/`T#`/`L#` backlog stub.
2. **Ground truth and priority hierarchy.** When feedback sources conflict, enforce this strict order:
   1. Explicit author hand-edits or inline directives in `paper/draft.md`;
   2. Verified repository ground truth in `paper/context/` (`01_facts.md`–`05_lit_matrix.md`);
   3. Advisor comments (`paper/review/comments.md`);
   4. Reviewer #2 audit findings (`paper/review/audit_report.md`).

   An advisor comment that contradicts verified `paper/context/` numbers, or that requires new physics or new runs, is **Class B**. Do not fabricate numbers. Escalate it to the author.
3. **Class A versus Class B triage.**
   - **Class A (execute now):** editorial, logic, structural, citation or symbol consistency, and backfill edits backed by already verified `paper/context/` files.
   - **Class B (escalate, do not guess):** missing simulations or logs, unverified `[UNVERIFIED]` literature rows, changes to physical assumptions, and contradictory numbers. Leave the manuscript untouched at that spot, and record an actionable item in the **Class B Author Decision Queue**.
4. **Strict pass freeze rules.** Respect the freeze boundary of the active mode (see `references/revision_protocols.md`). In particular, `--pass 3` enforces a **hard freeze** on all numbers, signs, units, equations, symbols, physical conclusions, and BibTeX citekeys.
5. **Mandatory six-surface Cross-Section Ripple Sync.** When any numerical value, benchmark setup, or core finding changes, especially during `--backfill` or `--pass 1`/`--pass 2`, audit and synchronize all six surfaces: `Abstract`, `Introduction (Contributions)`, `Results (Prose + Tables + Captions)`, `Discussion`, `Conclusions`, and `Highlights`.
6. **Clean directive hygiene.** When an author inline comment `<!-- AI: ... -->` is resolved as Class A, remove that comment tag cleanly from `paper/draft.md`. When a directive stays unresolved as Class B, replace the tag with `<!-- AI-PENDING-CLASS-B: [reason] -->`, so nothing is silently lost.

## Inputs

Read `references/revision_protocols.md` before any revision. Read `references/submission_pack_templates.md` before `--pass 3`.

| Input | Role | Required |
| :--- | :--- | :--- |
| `paper/draft.md` (or `paper/outline.md`) | SSOT manuscript (or bilingual outline after an `outline`-mode audit), edited in place | yes |
| `paper/review/_inline_directives.md` | `D#` worklist from the extractor below | yes |
| `paper/context/` (`01_facts.md`–`05_lit_matrix.md`) | sole number, equation and citation ground truth | yes |
| `paper/review/comments.md` | `C#` / `TC#` advisor feedback, written by stage 06 | if present |
| `paper/review/audit_report.md` | `A#` Reviewer #2 findings, written by stage 04 | if present |
| `paper/gap_backlog.md` | `E#`/`F#`/`T#`/`L#` stub tracker | if present |
| `references/ane_pne_style_policy.md` | Lexical & structural Anti-AI-Slop cleanup and journal tone | `--pass 3` / outline polish |
| `references/storytelling_and_naming_checklist.md` | Cross-section consistency, storytelling closure, and terminology hygiene | `--pass 1`, `--pass 3`, outline revision |

Tracking IDs, the freeze matrix, the six-surface checklist, and the change log template are in `references/revision_protocols.md`.

## Modes

Select the mode explicitly from the user's words. Ask only when two modes are equally plausible.

### `--backfill [IDs]`

Run after stage 02 (`Sync`) and stage 01 (`Append`) to resolve `E#`, `F#`, `T#`, `L#`, `DATA_TBD`, or `CITE_NEEDED`.

- **Verify first.** For `E#`/`F#`/`T#`: the exact numbers, units, physical versus SMT core count, `Total core-time`, and figure paths exist in `03_results.md`. Check `01_facts.md` Sec. 1.5 for a configuration delta against earlier runs, and disclose the delta explicitly in prose. For `L#`: the row in `05_lit_matrix.md` is marked `[VERIFIED]` and its citekey exists in `04_refs.bib`. A row still `[UNVERIFIED]` is Class B; refuse the backfill until a human verifies it, unless the user explicitly overrides.
- **Allowed.** Replacement of the targeted stub paragraphs and slots only, plus the six-surface Cross-Section Ripple Sync.
- **Frozen.** Untouched sections. Unverified `[UNVERIFIED]` literature rows.
- **Exit gate.** Every requested stub ID is cleared and consistent across all six surfaces. `paper/gap_backlog.md` is updated and `paper/review/changelog_vN.md` is written.

### `--pass 1`

- **Allowed.** Section and paragraph restructuring, physics derivations, V&V benchmark discussion, MC–MOC coupling explanations, advisor macro feedback (`C#`), `P0` and `P1` physics audit items (`A#`), and author inline directives (`D#`).
- **Frozen.** English style polish and rewording of untouched paragraphs.
- **Exit gate.** All major physics objections and experimental gaps are resolved, or logged cleanly as Class B or as tracked stubs.

### `--pass 2`

- **Allowed.** Symbol unification against `02_equations.tex`; Direct 3D MOC versus 2D/1D terminology; locking of discretization and hardware premises (`physical` versus `SMT` cores, `Total core-time`, the FOM $T$ definition, MC $1\sigma$); alignment of every table, caption and prose number; trimming of repetitive padding.
- **Frozen.** Major section reorganization.
- **Exit gate.** All physics, equations, figures, tables, numbers and BibTeX keys are locked.

### `--pass 3`

- **Allowed.** Sentence clarity, active and passive balance, strict Anti-AI-Slop cleanup to `references/ane_pne_style_policy.md`, and generation of the ANE/PNE submission pack to `references/submission_pack_templates.md`:
  - `paper/submission/highlights.md`: 3 to 5 bullets, each `<= 85` characters including spaces, with exact character counts verified;
  - `paper/submission/cover_letter.md`: tailored to ANE or PNE;
  - `paper/submission/elsevier_statements.md`: CRediT, Competing Interest, Data Availability, and the Elsevier 2026 GenAI Declaration, also synced into `paper/draft.md`;
  - `paper/submission/submission_checklist.md`.
- **Frozen.** **Hard freeze**: zero changes to any number, sign, unit, equation, symbol, physical claim, or citekey. A numeric error found in Pass 3 becomes an alert, never a silent mutation.
- **Measure before and after.** Run the prose metrics in `references/ane_pne_style_policy.md` §5 on an untouched copy and on the polished draft. Report the four numbers in `changelog_vN.md`, and treat a metric that moves the wrong way as a reason to look at the sentences, not to rewrite a correct one.
- **Exit gate.** Clean prose and a compliant pack, ready for stage 04 (`submission` mode). Mandatory next step: remind the user to run a fresh-session stage 04 audit in `submission` mode (Zero-TBD Gate) before stage 06 compiles.

## Execution in Pi

The paper repository is the working directory, so `paper/...` paths resolve as written. Pi reports this skill's absolute directory in the skill catalog entry. Call the scripts by that absolute path with the `bash` tool.

Extract the author directives first, in every mode:

```sh
BASE="<absolute directory of the paper skill, as Pi reports it>"
python3 "$BASE/scripts/extract_inline_directives.py" paper/draft.md \
  --out paper/review/_inline_directives.md
```

Then:

1. Read the inputs listed above.
2. Apply surgical, minimal-diff edits in place to `paper/draft.md`. Never rewrite the whole file when a patch will do.
3. Write the point-by-point record to `paper/review/changelog_vN.md`, incrementing `vN` from the existing files in `paper/review/`.
4. On `--backfill`, mark resolved IDs `[x] Done` in `paper/gap_backlog.md`. Re-run `"$BASE/scripts/extract_gap_backlog.py" paper/draft.md --out paper/gap_backlog.md` only when the backlog needs a re-sync.
5. On `--pass 3`, generate the four deliverables under `paper/submission/`.
6. Verify with `git diff paper/draft.md`. The diff must hold only in-scope edits.
7. Remind the user to commit the approved edits and compile through stage 06.
8. Report the artifacts written, the gate result, and the single next action.

### Proposal-first mode

Use this mode when the user asks to approve edits before they land. Do not dump a full rewritten manuscript on the first turn.

**Step 1, proposal turn.** Present three items: a numbered Before/After surgical patch table keyed by tracking ID, the ripple sync checklist, and the Class B Author Decision Queue.

| Patch # | Tracking ID | Location | Before (exact anchor quote) | After (proposed edit) | Rationale and ground truth |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | `C1` | Sec. 3.2, Para 3 | "...yielding 81.4% parallel efficiency." | "...yielding 81.4% parallel efficiency. The efficiency loss at 128 physical cores is driven mainly by coarse-mesh MPI `Allreduce` communication, 11.2% of runtime." | Addresses advisor comment `C1` with `03_results.md` (`E1`). |

**Step 2, commit turn.** After the user approves or adjusts specific patch numbers, for example "Approve #1, #2, #4; edit #3 as ...", output only the cleanly updated sections, or the full `draft.md` when the user explicitly asks, plus `changelog_vN.md`. In `--pass 3`, add the `paper/submission/` blocks.

## Change log

Produce `paper/review/changelog_vN.md` on every run, in every mode. The advisor-ready template is section 4 of `references/revision_protocols.md`. It has three blocks, in this order:

1. **Applied revisions (Class A).** One table row per tracking ID: tracking ID, source, status `Done`, location in `draft.md`, and a concise summary with the ground-truth source file.
2. **Cross-section ripple sync verification.** One checkbox per surface, including the `<= 85` character check on the Highlights bullets.
3. **Pending author decisions (Class B).** One row per blocked ID: blocking issue and suggested next action.

The user attaches this log beside `draft_vN.docx` when replying to the advisor. Never list a Class A edit that is absent from the diff, and never omit a Class B item that the run touched.

## Quality gate

The stage is complete only when every item holds:

- [ ] Every edit in `git diff paper/draft.md` carries a tracking ID and lies inside the active mode's allowed scope.
- [ ] No number, unit, symbol, or citekey appears without a matching line in `paper/context/`.
- [ ] Every changed number or finding was synced to all six surfaces.
- [ ] `paper/review/changelog_vN.md` exists and separates Class A from Class B.
- [ ] Resolved `<!-- AI: ... -->` tags are gone; unresolved ones read `<!-- AI-PENDING-CLASS-B: [reason] -->`.
- [ ] `--backfill`: resolved backlog IDs read `[x] Done`.
- [ ] `--pass 3`: the four `paper/submission/` files exist, `highlights.md` holds 3 to 5 bullets at `<= 85` characters including spaces, and the Elsevier statements are synced into `paper/draft.md`.
- [ ] `--pass 3`: the hard freeze holds, and any numeric error found is reported as an alert.

## Next stage

- After `--backfill`, `--pass 1`, or `--pass 2`: commit the approved diff, then run stage 06 build (`references/stages/06-docx.md`).
- After `--pass 3`: run stage 04 audit in `submission` mode in a fresh session or a `subagent`, then stage 06 build, with `--line-numbers` toggled as the portal needs.
- Stage 06 writes new advisor comments to `paper/review/comments.md`. Those `C#` items re-enter this stage. Revision starts only on an explicit user request.
