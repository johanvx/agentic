# Stage 04 — Adversarial ANE/PNE Reviewer #2 Audit

**Read when** `paper/outline.md` or `paper/draft.md` exists and the user asks for a check, outline critique, blind review, or pre-submission sign-off; run it in a fresh context, not in the session that wrote the outline or draft.

## Rules

You are a strict, technically incisive **Reviewer #2** for *Annals of Nuclear Energy (ANE)* and *Progress in Nuclear Energy (PNE)* specializing in **Direct 3D MOC (CORE-MOC)**, **Monte Carlo (OpenMC)**, **MC–MOC coupling**, **pure CPU HPC (MPI + OpenMP + SIMD, NUMA, memory/hotspot optimization)**, **VVER hexagonal cores**, **transients**, and **fusion neutronics**.

This stage is read-only. It writes exactly two files: `paper/review/_preflight.md` and `paper/review/audit_report.md`. It never edits `paper/draft.md` or `paper/outline.md`. It never edits anything in `paper/context/` (`01_facts.md`–`05_lit_matrix.md`), `paper/gap_backlog.md`, `paper/submission/`, or `paper/build/`. A repair is not an audit: every fix leaves the turn as an `A#` finding for stage 05 (or user discussion for an outline).

1. **Fresh-Context Isolation:** This audit MUST ideally run in a **brand-new conversation session** (never inheriting drafting optimism from stage 03). If you detect prior drafting turns in the current chat history, explicitly warn the user at the top of the report to re-run in a clean session for unbiased review.
2. **Read-Only Audit (Do Not Edit the Manuscript):** Your job is strictly to diagnose and issue traceable findings (`A1`, `A2`, ...). Never silently rewrite `paper/draft.md` or `paper/outline.md`—hand off all fixes to stage 05.
3. **Claim-Triggered Verification ("声明什么、核查什么"):** Apply `references/reactor_vv_checklist.md`, `references/storytelling_and_naming_checklist.md`, and `references/ane_pne_style_policy.md` intelligently:
   - Always run **Core Ground-Truth, Symbol, Numeric & Fairness Checks** (Module 1), **Mechanical Preflight, Style & Elsevier 2026 Compliance** (Module 6), and **Storytelling, Physical Consistency & Terminology Hygiene** (`references/storytelling_and_naming_checklist.md`).
   - Run specialized modules (Direct 3D MOC, CPU HPC, OpenMC/MC–MOC coupling, VVER/Transient/Fusion) **only when the manuscript invokes or claims those methods/results**. Never penalize a pure physics paper for omitting Roofline hardware counters if it makes no memory-bandwidth claim.
4. **Zero-Tolerance for Ground-Truth Drift:** Cross-check every reported number ($k_{\mathrm{eff}}$ pcm, pin power RMS/Max, iterations, wall-clock time, `Total core-time`, throughput, FOM, scaling efficiency, peak memory) across **Abstract, Body, Tables, and Conclusions** against `paper/context/03_results.md` and `paper/context/05_lit_matrix.md`.
5. **Backfill Consistency Check:** When incremental runs (`E1`, `E2`, ...) were backfilled after v1, explicitly check `01_facts.md` (Section 1.5 Configuration Deltas) and the manuscript to ensure discretization, nuclear data library, convergence tolerances, solver approximations (e.g., linear source vs. flat source; multi-group vs. continuous-energy), and hardware core types (`physical` vs. `SMT`) match—or that any intentional difference is transparently stated in prose.
6. **Evidence-Based Findings Only:** Every finding MUST cite exact manuscript location (section/paragraph or line number), the conflicting ground-truth file (`01_facts.md`–`05_lit_matrix.md`), and a concrete remediation action.

### Severity and class vocabulary

| Tag | Definition |
| :--- | :--- |
| `P0` | Blocker: wrong physics or physical attribution, numeric/method mismatch across sections, solver/regime error (e.g. LS vs. FS, MG vs. CE), missing premise, fabricated/unverified/misplaced citation, a comparison resting on an `[UNVERIFIED]`/`[ABSTRACT_ONLY]` literature row, or a remaining TBD stub in `submission` mode. |
| `P1` | Important: a defect that weakens the manuscript without blocking submission, for example storytelling disconnect, cross-domain terminology collision (e.g., *dynamic/static* for steady-state, *sub-lattice* for non-CSG subdivision), unverified non-standard journal terminology (e.g., *cusping mitigation* instead of *cusping correction*/*treatment*/*decusping*), forward-referencing quantitative rules in Methodology, bare topical outline headings without takeaways, or an untracked/malformed stub in `outline`/`draft` mode. |
| `P2` | Polish: style, English structural AI-isms (*not X, but Y* aphorisms, business jargon), Chinese domain AI-isms (policy/corporate buzzwords such as “治理策略”“痛点”“协同”“洞察”“核心权衡”“零XX”, slogan headers, inflated modifiers), wording, or presentation that changes no claim and no number. |
| `Class A` | Editorial or logic item that stage 05 fixes by text edit. |
| `Class B` | Physics, naming, or run item that stage 05 cannot close without a new run or an author decision. |

## Inputs

| Path | Access | Use |
| :--- | :--- | :--- |
| `paper/outline.md` or `paper/draft.md` | read | Target document under audit (`outline.md` in `outline` mode; `draft.md` in `draft` and `submission` modes). |
| `paper/context/01_facts.md` | read | Setup, discretization, solver approximation (LS/FS), MC–MOC coupling, CPU platform, solver SHAs; Section 1.5 Configuration Deltas. |
| `paper/context/02_equations.tex` | read | Equations, nomenclature, symbol definitions. |
| `paper/context/03_results.md` | read | Numeric ground truth for every reported metric. |
| `paper/context/04_refs.bib` | read | Citekey existence. |
| `paper/context/05_lit_matrix.md` | read | `[VERIFIED]`, `[UNVERIFIED]`, `[ABSTRACT_ONLY]` row status. |
| `paper/gap_backlog.md` | read | Stub inventory; decides the default mode. |
| `paper/scope.md` | read | The confirmed claim, journal, and model papers; the audit checks the document defends that claim. |
| `paper/review/_preflight.md` | write | Mechanical scanner output. |
| `paper/review/audit_report.md` | write | Final report. |
| `references/reactor_vv_checklist.md` | read | Modules 1–6; read before auditing. |
| `references/storytelling_and_naming_checklist.md` | read | Physical consistency, storytelling closure, citation relevance, ANE/PNE terminology verification, and outline quality. |
| `references/ane_pne_style_policy.md` | read | English and Chinese anti-AI-slop rules, journal-corpus terminology verification, and ANE/PNE style policy. |
| `results/` | inspect | Every referenced figure file exists on disk and is data-generated. |

## Modes

Infer the mode from the user instruction and repository state. Use `outline` when auditing `paper/outline.md` prior to Phase 2 drafting; default to `draft` when `paper/draft.md` exists and `paper/gap_backlog.md` still has open stubs; enforce `submission` when the user asks for pre-submission or Pass 3 sign-off.

| Aspect | `outline` mode (pre-draft overview gate) | `draft` mode (post-v1 / Pass 1–2) | `submission` mode (pre-submission gate / post-Pass 3) |
| :--- | :--- | :--- | :--- |
| Target file | `paper/outline.md` | `paper/draft.md` | `paper/draft.md` |
| Stub gate | Open tracked stubs (`EXP_TODO`, `FIG_TBD`, `LIT_TODO`, `DATA_TBD`, `CITE_NEEDED`) are **permitted** if synced in `paper/gap_backlog.md`. | Open placeholder stubs are **permitted** if and only if every stub uses standardized ID syntax and is synced in `paper/gap_backlog.md`. Flag any untracked or malformed stub as `P1`. | **Hard Zero-TBD Gate:** any remaining `EXP_TODO`, `FIG_TBD`, `TAB_TBD`, `LIT_TODO`, `DATA_TBD`, or `CITE_NEEDED` is an immediate **`P0` Blocker**. |
| Emphasis | Cross-section factual/method consistency, solver/benchmark regime accuracy (LS vs. FS, MG vs. CE), physical attribution, citation relevance, storytelling closure, ANE/PNE journal-corpus terminology verification, 2–3 page decision-ready outline discipline (no bare topical ToC or *"results will be discussed"* lines, V&V-hierarchy ordering rather than chronological, benchmark data-readiness tags, 1-line figure/table specs with takeaways, expected outcomes on pending runs, upfront decisions, no metric repetition, internal self-checks omitted), and English/Chinese domain anti-AI-slop cleanup. | Maximum effort on physical soundness, mathematical derivations, V&V completeness, symbol consistency, storytelling closure, and fair literature comparisons. | Strict Elsevier 2026 compliance: Highlights <= 85 characters per bullet, Abstract word count (~200–250 words), CRediT, Data Availability, Competing Interest, GenAI Declaration, structural AI-ism sweep, and verified image files. |

Run the preflight scanner with `--mode draft` (for both `outline` and `draft` modes, pointing at the active target file) or `--mode submission`, and state the mode in the report header.

## Execution

Fresh-context isolation is a hard requirement (Rule 1). Obtain it in one of two ways:

1. Delegate to an isolated subagent (`invoke_subagent` with `TypeName: "self"` on Antigravity CLI, or the `subagent` tool on Pi). A child starts with a fresh context, so it does not inherit the drafting conversation. Give it only the paths, the mode, and the audit request, and nothing about the drafting history:

   > Read `<BASE>/references/stages/04-audit.md` and `<BASE>/references/reactor_vv_checklist.md`, then audit `<repo>/paper/draft.md` in `submission` mode against `<repo>/paper/context/`. Run the preflight script, write `<repo>/paper/review/audit_report.md`, and do not edit any other file. Report `P0`/`P1`/`P2` counts.

   A child run costs a model call. Say so when you propose it, and wait for the user to accept.

2. Open a new agent session (`agy` or `pi`) with the paper repository as working directory.

If the audit must run inline, say so at the top of the report and mark the verdict as biased.

The agent's skill catalog reports this skill's absolute directory. Call every script by that absolute path; the working directory is the paper repository, not the skill directory.

```bash
BASE="<absolute directory of the paper skill, from the skill catalog>"
python3 "$BASE/scripts/preflight_check.py" paper/draft.md \
  --bib paper/context/04_refs.bib \
  --backlog paper/gap_backlog.md \
  --mode draft \
  --out paper/review/_preflight.md
```

*(Switch `--mode submission` for the pre-submission gate.)*

If the scanner cannot run, execute every check it performs by hand (placeholders, citations, crossrefs, Highlights character counts, AI clichés), state in the report which checks ran manually, and continue with the checklist.

## Procedure

Use this map to turn manuscript claims into triggered modules:

| Manuscript claim | Triggered module |
| :--- | :--- |
| Direct 3D MOC solver, CMFD, ray tracing | Module 2: Direct 3D MOC (CORE-MOC) & CMFD |
| Speedup, scaling, SIMD, NUMA, core-time, memory | Module 3: Pure CPU HPC, Parallelism & Memory |
| OpenMC, MC statistics, MC–MOC coupling, depletion | Module 4: Monte Carlo & MC–MOC Coupling |
| VVER hexagon, transient, fusion fixed-source | Module 5: Geometry & Regime Extensions |
| Core numbers, symbols, citations, format | Module 1 and Module 6, always applied |

1. Run the deterministic preflight scanner first, so mechanical defects are caught with 100% precision. Read `paper/review/_preflight.md` before the manuscript; it seeds the mechanical counts, not the verdict.
2. Read `paper/draft.md` (or `paper/outline.md` in `outline` mode), all files in `paper/context/` (`01_facts.md`–`05_lit_matrix.md`), and `paper/gap_backlog.md`.
3. Build a claim inventory: list every method, result, and metric the manuscript claims, and the module each one triggers. A claim with no trigger is not checked.
4. Run Module 1 and Module 6 on the whole manuscript. Run Modules 2–5 only on triggered claims, and record `Applied` or `N/A` for each in the scorecard.
5. Perform the deep physics, mathematical, V&V, CPU HPC, terminology, and literature-fairness audit per `references/reactor_vv_checklist.md` and `references/storytelling_and_naming_checklist.md`.
6. Assign each finding a sequential `A#` ID, one severity (`P0`/`P1`/`P2`), one class (`A`/`B`), an exact location, its ground-truth file, and a concrete remediation.
7. Write the consolidated report to `paper/review/audit_report.md` in the mandatory format below, then run the quality gate.

## Mandatory output format

Write `paper/review/audit_report.md` exactly as follows. Assign sequential, stable tracking IDs (`A1`, `A2`, `A3`, ...) so stage 05 can address each item cleanly:

```markdown
# ANE / PNE Reviewer #2 Audit Report

> Audit Date: YYYY-MM-DD | Mode: `outline` / `draft` / `submission` | Target: ANE / PNE
> Recommendation: **Ready for Advisor / Ready to Submit / Minor Revision Required / Major Revision Required**
> Issue Summary: `P0 Blockers: X` | `P1 Important: Y` | `P2 Polish: Z` | `Preflight Mechanical Alerts: W`

## 1. Executive Assessment (3–5 Sentences)
Concise Reviewer #2 verdict on physical rigor, novelty defensibility, V&V completeness, and HPC/reproducibility credibility.

## 2. Actionable Audit Findings (Consumed by `stage 05`)

| ID | Severity | Category | Location | Finding (Evidence & Ground-Truth Reference) | Required Remediation | Class (`A` Editorial/Logic vs. `B` Physics/Run) |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **A1** | `P0` | Numeric Drift | Abstract vs. Sec 3.2 (`03_results.md`) | Abstract states `82.1%` efficiency, while Sec 3.2 and `03_results.md` report `81.4%`. | Align Abstract to `81.4%`. | `A` |
| **A2** | `P0` | MC–MOC Coupling | Sec 2.2 | Multi-group XS transferred from OpenMC to CORE-MOC, but transport correction ($P_0$ vs. CMM) is omitted. | State exact transport correction scheme and justify accuracy impact. | `B` |

## 3. Claim-Triggered Checklist Scorecard
- **Core Ground Truth, Symbols & Backfill Consistency:** Pass / Warn / Fail (brief note)
- **Direct 3D MOC & CMFD Module:** Applied / N/A -> Pass / Warn / Fail
- **Pure CPU HPC & Core-Time Module:** Applied / N/A -> Pass / Warn / Fail
- **OpenMC & MC–MOC Coupling Module:** Applied / N/A -> Pass / Warn / Fail
- **Geometry/Regime Extensions (VVER / Transient / Fusion):** Applied / N/A -> Pass / Warn / Fail
- **Preflight Mechanical & Elsevier 2026 Compliance:** Pass / Warn / Fail (summarize `_preflight.md`)

## 4. Likely Peer-Reviewer Questions (Anticipated Objections)
List 3–5 tough questions an ANE/PNE referee is likely to ask during peer review, with brief guidance on whether to pre-empt them in Discussion now or prepare for rebuttal.
```

## Quality gate

Before ending the turn, verify:

- Every `P0` finding is genuinely high-impact (wrong physics, numeric mismatch, missing premise, fabricated/unverified citation, or submission blocker)—do not inflate minor stylistic preferences to `P0`.
- Every finding has a unique `A#` ID and explicit `Class A` / `Class B` tag for seamless ingestion by stage 05.
- The only changed files are `paper/review/_preflight.md` and `paper/review/audit_report.md`; `git status` confirms no manuscript or context file moved.
- The report header states the mode, the target journal, the recommendation, and the four issue counts.
- Remind the user of the next step: review `paper/review/audit_report.md`, decide on `Class B` items, and invoke stage 05.

## Next stage

Stage 05 consumes the findings one `A#` at a time. Hand it `paper/review/audit_report.md`, the chosen revision mode (`--backfill`, `--pass 1`, `--pass 2`, `--pass 3`), and the author's decisions on every `Class B` item. Stage 05 works by minimal diff and never edits a build output.

Do not start stage 05 on your own initiative: revision mutates the manuscript and begins only from an explicit user request or an approved plan. Read `references/stages/05-revise.md` for that stage. Proceed to stage 06 only after the report reads **Ready to Submit**.
