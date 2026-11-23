# Surgical Revision, Ripple Sync & Change Log Protocols

Use these rules during every stage 05 revision.

---

## 1. Unified Tracking ID Conventions Across the Six Stages

| ID Prefix | Source Skill / File | Meaning |
| :--- | :--- | :--- |
| **`E#`, `F#`, `T#`, `L#`** | stage 03 / `paper/gap_backlog.md` | Pending experiment (`EXP_TODO`), figure (`FIG_TBD`), table (`TAB_TBD`), or literature baseline (`LIT_TODO`). |
| **`A#`** | stage 04 / `paper/review/audit_report.md` | Adversarial Reviewer #2 finding (`P0` / `P1` / `P2`). |
| **`C#`, `TC#`** | stage 06 / `paper/review/comments.md` | Advisor Word Comment (`C#`) or Tracked Change (`TC#`). |
| **`D#`** | stage 05 / `paper/review/_inline_directives.md` | Author inline HTML comment (`<!-- AI: ... -->`) placed directly inside `paper/draft.md`. |

---

## 2. Three-Pass Convergence & Freeze Matrix

| Mode | Allowed Edits | Strictly Frozen (DO NOT TOUCH) | Exit Criterion |
| :--- | :--- | :--- | :--- |
| **`--backfill`** | Targeted stub replacement + Cross-Section Ripple Sync | Untouched sections; unverified `[UNVERIFIED]` literature rows | Requested stub IDs cleared and synced across all 6 surfaces |
| **`--pass 1`** | Structure, derivations, V&V/HPC logic, advisor macro feedback, `D#` directives | Cosmetic English polishing on untouched paragraphs | Core physics & advisor structural feedback resolved |
| **`--pass 2`** | Symbol consistency, setup premises (core type, core-time, FOM $T$, discretization), prose-table numeric alignment, conciseness | Major structural reorganization | Physics, equations, figures, tables & citations 100% locked |
| **`--pass 3`** | Prose flow, Anti-AI-Slop cleanup, ANE/PNE submission pack (`paper/submission/`) | **ALL** numbers, signs, units, equations, symbols, physical claims, and BibTeX citekeys | Clean prose + compliant submission pack ready for the stage 04 audit (`submission` mode) |

---

## 3. Mandatory 6-Surface Cross-Section Ripple Sync Checklist

Whenever a benchmark number, speedup, core-time, accuracy bias, or literature comparison is backfilled or modified, inspect and synchronize all six surfaces:

1. **Abstract:** Do reported `k_eff` (pcm), pin RMS/Max, speedup, `Total core-time`, and scaling efficiency match the updated Results verbatim?
2. **Highlights (`<= 85 chars`):** Does any Highlight bullet cite an outdated metric?
3. **Introduction (Contributions):** Do the promised contributions still match the actual benchmarks and gains delivered?
4. **Results (Prose + Tables + Figure Captions):** Are table values, inline text numbers, `@fig:` / `@tbl:` cross-references, and discretization deltas (from `01_facts.md` Sec. 1.5) 100% aligned?
5. **Discussion:** Do cross-paper comparisons reflect the newly added `[VERIFIED]` baseline and explicitly note any discretization/hardware differences?
6. **Conclusions:** Do numbered takeaway bullets match the final quantitative results without overclaiming?

---

## 4. Point-by-Point Change Log Template (`paper/review/changelog_vN.md`)

```markdown
# Revision Change Log (`v{N-1}` -> `v{N}`)

> Date: YYYY-MM-DD | Mode: `--backfill` / `--pass 1` / `--pass 2` / `--pass 3`
> Inputs Processed: `_inline_directives.md`, `comments.md`, `audit_report.md`, `gap_backlog.md`
> Summary: `Class A Applied: X` | `Class B Escalated: Y` | `Ripple-Synced Sections: ...`

## 1. Applied Revisions (Class A — Ready for `git diff` / Advisor Review)

| Tracking ID | Source | Status | Location in `draft.md` | Concise Summary of Change & Ground-Truth Source |
| :--- | :--- | :---: | :--- | :--- |
| **C1** | Advisor Comment | `Done` | Sec. 3.2 | Added explanation of 128-core coarse-mesh `MPI Allreduce` 11.2% overhead (`03_results.md`, E1). |
| **E1** | Gap Backlog | `Done` | Abstract, Sec. 3.2, Sec. 4 | Backfilled 3D C5G7 accuracy (+18 pcm, RMS 0.27%), 1.91× speedup, and 16–128 physical-core strong scaling (81.4% eff., 1.77 core·h). |
| **A1** | Audit Report | `Done` | Abstract | Fixed efficiency typo (`82.1%` -> `81.4%`) to match Sec. 3.2 and `03_results.md`. |
| **D1** | Author Inline | `Done` | Sec. 2.2 | Added physical rationale for local damping factor in optically thick coarse meshes (`@smith2023_cmfd`); preserved 74% iteration metric verbatim. |

## 2. Cross-Section Ripple Sync Verification
- [x] Abstract synced
- [x] Highlights synced (all bullets <= 85 chars)
- [x] Introduction contributions aligned
- [x] Results prose, tables & captions aligned
- [x] Discussion & Conclusions aligned

## 3. Pending Author Decisions (Class B — Requires Physics/Simulation Input)

| Tracking ID | Source | Blocking Issue | Suggested Next Action |
| :--- | :--- | :--- | :--- |
| **C7** | Advisor Comment | Requests sensitivity study on OpenMC tally statistical noise vs. CMFD convergence iterations. | Run 3 OpenMC batch-count cases, sync with stage 02, then backfill via `--backfill`. |
```

---

## 5. Proposal-First Before/After Patch Table (when the user reviews edits before they land)

In proposal-first mode, always output this table BEFORE outputting merged manuscript text:

```markdown
### Proposed Surgical Patches (Reply with Approved Patch Numbers)

| Patch # | Tracking ID | Location | Before (Exact Anchor Quote) | After (Proposed Edit) | Rationale & Ground Truth |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | `C1` | Sec. 3.2, Para 3 | "...yielding 81.4% parallel efficiency." | "...yielding 81.4% parallel efficiency. The efficiency loss at 128 physical cores is primarily driven by coarse-mesh MPI `Allreduce` communication (11.2% of runtime)." | Addresses advisor comment `C1` using `03_results.md` (`E1`). |
```
