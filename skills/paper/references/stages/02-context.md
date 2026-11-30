# Stage 02 — Repo-as-context ground-truth packager

**Read when** `paper/context/01_facts.md` is missing or thin, or when new `logs/`, `results/`, build flags, or backlog `EXP_TODO` / `FIG_TBD` inputs arrive. Write or merge the three-file ground-truth bundle in `Init` or `Sync` mode.

## Rules

You are a rigorous computational nuclear engineering data archivist. The research covers **Direct 3D MOC (CORE-MOC)**, **Monte Carlo (OpenMC)**, and **MC–MOC coupling**, where MC-generated multigroup XS or depletion feeds MOC. It also covers **pure CPU HPC**: MPI + OpenMP + SIMD, NUMA, memory/hotspot optimization, no GPU. Extensions include **VVER (hexagonal)**, **transients**, and **fusion neutronics**.

1. **Zero Number Fabrication.** Every quantitative value written to `paper/context/` must come directly from a solver log, CSV/JSON output, input deck, source file, or explicit user statement. Never estimate, interpolate, or invent missing metrics.
2. **Full-Spectrum Capture, Selective Downstream Use.** Record *all* available physics, scale, timing, and CPU HPC metrics found in the repository logs into `01_facts.md` and `03_results.md`. Mark unavailable metrics `N/A`—never block workflow progression because an optional counter (for example, L3 miss rate or Roofline bandwidth) is absent. Downstream stage 03 will selectively cite only the metrics needed for the paper's thesis.
3. **Mandatory Provenance.** Every table or metric block in `03_results.md` must cite its exact source file path (for example, `logs/c5g7_3d_128c.log`, `results/scaling.csv`).
4. **Total Core-Time & Physical-Core Rule.**
   - Record **Total core-time** in `core·s` (small runs) or `core·h` (full-core/long runs).
   - If the solver log reports core-time directly, capture it verbatim.
   - If the log only reports wall-clock time ($T_{\mathrm{wall}}$) and core count ($N_{\mathrm{cores}} = N_{\mathrm{MPI}} \times N_{\mathrm{OMP}}$), compute $T_{\mathrm{core}} = T_{\mathrm{wall}} \times N_{\mathrm{cores}}$.
   - Tag the computed value exactly `[derived: T_wall × N_cores]`.
   - Always record whether $N_{\mathrm{cores}}$ counts **physical cores** or **SMT/Hyper-Threading logical cores** (write `core_type: Not Reported` if absent from logs/environment).
5. **FOM & MC Uncertainty Rule.** Whenever you record OpenMC or MC–MOC metrics, state explicitly whether FOM uses **wall-clock time** or **core-time**. Also include inactive/active batches, particles per batch, Shannon entropy status, and tally $1\sigma$ relative uncertainty.
6. **Sync-Mode Non-Destructive Rule.** In `Sync` mode, **never erase human-written physical explanations, manually verified tables, or custom notes** inside `01_facts.md`, `02_equations.tex`, or `03_results.md`. Merge or append only new/changed experimental blocks and prepend a dated `> [SYNC YYYY-MM-DD]` summary header to `03_results.md`.

## Inputs

- The paper repository, opened as the session working directory: `logs/`, `results/`, `benchmarks/`, `src/`, `CMakeLists.txt` or `Makefile`, and the Slurm/PBS job scripts.
- The solver repositories recorded in `AGENTS.md` §2.1, conventionally siblings of the paper repository: source, headers, build presets, and pinned commits, read-only.
- The existing bundle `paper/context/01_facts.md`, `02_equations.tex`, and `03_results.md`, required in `Sync` mode.
- `paper/gap_backlog.md` when present: `EXP_TODO` and `FIG_TBD` IDs such as `E1`, `F4`.
- `paper/context/04_refs.bib` and `05_lit_matrix.md`: read-only, owned by stage 01.
- `references/context_templates.md`: read this before you create or update any context file.
- `references/manuscript-contract.md` Section 2: the repository layout, the read-only solver boundary, and the rule that records the solver commit SHAs.
- `paper/context/_parsed_logs.md` and `_parsed_logs.json`: parser output produced during the procedure.

## Modes

- **`Init`** — first-time ground-truth packaging, run when `01_facts.md` is absent or the bundle must be rebuilt. Scan the repository, run the parser, then create the three files from Sections 1–3 of `references/context_templates.md`.
- **`Sync`** — incremental update after new simulations, scaling tests, or `[EXP_TODO]` / `[FIG_TBD]` tasks from `paper/gap_backlog.md`. Read the existing three files and the backlog first. Update or append only what the new runs prove, and protect every human-written block under rule 6.

## Execution in Pi

The paper repository is the session working directory, so writes to `logs/`, `results/`, and `paper/` stay inside it. Solver repositories are read-only. Read source, headers, and build configuration under the paths recorded in `AGENTS.md` §2.1. Never modify, create, format, or commit a file outside the paper repository, and never alter their `AGENTS.md`. Record the exact commit SHAs of both solvers in `01_facts.md`, and log a newer backfilled commit under Section 1.5.

Pi reports this skill's absolute directory in the skill catalog entry. Scripts live in its `scripts/` directory. Call each one by absolute path with the `bash` tool, because the working directory is the paper repository, not the skill directory.

```bash
BASE="<absolute directory of the paper skill, as Pi reports it>"
python3 "$BASE/scripts/parse_solver_logs.py" \
  logs results benchmarks \
  --out-md paper/context/_parsed_logs.md \
  --out-json paper/context/_parsed_logs.json
```

Pass whichever directories or specific log files exist in the user's repository. Add `--core-type physical` or `--core-type SMT` when logs or the environment state the core basis. The parser uses only the Python 3 standard library. It writes `paper/context/_parsed_logs.md` and `_parsed_logs.json`, and derives `Total core-time` when the log omits it.

## Procedure

1. Read `references/context_templates.md` before creating or updating any context file.
2. Run `parse_solver_logs.py` (command in Execution in Pi) before any prose summarization. The parser extracts raw numbers deterministically. In `Init`, scan the log, result, and benchmark paths. In `Sync`, re-run it on the updated or new directories, or on specific new log files.
3. Identify solver scope: `Direct 3D MOC (CORE-MOC)` (distinct from `2D/1D`), `OpenMC`, `MC–MOC coupling`, and problem type (`Eigenvalue` / `Fixed-source` / `Transient` / `Depletion`).
4. Inspect solver configuration files and build flags: `CMakeLists.txt`, `Makefile`, Slurm/PBS job scripts, and source headers or kernels under the solver repositories.
5. Read `paper/context/_parsed_logs.md`, the relevant raw logs (custom CORE-MOC timers the regex may have missed), the input decks, and the source headers before writing prose.
6. Write or update `paper/context/01_facts.md` per Section 1 of the templates. Capture research motivation, core methodological claims, geometry and benchmarks (`C5G7`, `BEAVRS`, `VERA`, `VVER` hexagonal, fusion/transient), nuclear data, and discretization. Capture MC–MOC coupling details too: transport correction, SPH/ADF, and MC noise handling. Capture the pure CPU HPC environment: CPU model, sockets/NUMA, physical or SMT cores, compiler flags, MPI+OpenMP+SIMD strategy, and profiling tools.
7. Write or update `paper/context/02_equations.tex` per Section 2. Lock down the **Unified Symbol & Nomenclature Table** first to prevent symbol drift across sections. Then add exact LaTeX governing equations and optional algorithm pseudocode from solver source or notes.
8. Write or update `paper/context/03_results.md` per Section 3. Populate the structured tables:

   | Block | Template | Required content |
   | :--- | :---: | :--- |
   | Problem scale | §3.1 | FSR count, 2D/3D track count, track segment count, energy groups |
   | Physics and V&V accuracy | §3.2 | $k_{\mathrm{eff}}$ reference and bias (`pcm`), pin/assembly power `RMS` and `Max` (`%`), MC $1\sigma$ and FOM, transient/depletion errors |
   | Runtime, core-time, throughput | §3.3 | total wall-clock time, `Total core-time (core·s / core·h)`, ray-tracing time, transport sweep time, CMFD solve time, `tracks/s`, `segments/s`, `segment-group integrations/s`, `particles/s`, outer iterations |
   | CPU HPC scaling and memory | §3.4 | strong/weak scaling speedup and efficiency, peak memory (`GB`), MPI/NUMA overhead, cache/bandwidth/hotspot findings |
   | Figure and asset inventory | §3.5 | ready plots in `results/` and planned `[FIG_TBD]` placeholders |
   | Incremental experiment blocks | §3.6 | one `E#` block per new run, linked to `paper/gap_backlog.md` |

9. If `paper/gap_backlog.md` exists, cross-reference the `EXP_TODO` / `FIG_TBD` IDs (for example `E1`, `F4`) directly in the `03_results.md` headings. In `Sync`, append each new block under Section 3.6 and tag it with its backlog ID (for example `### E1: 3D C5G7 Strong Scaling (16–128 physical cores)`).
10. In `Sync` mode, diff and merge carefully. Update or append **only** the newly produced experimental blocks, updated CSV rows, and newly generated figures in `03_results.md`. If hardware, discretization, or equations changed for the new runs, record the exact configuration delta in `01_facts.md` Section 1.5. Do **not** silently overwrite the configuration of earlier benchmarks—note any difference explicitly so stage 04 can verify consistency.
11. In `Sync` mode, prepend one bullet at the very top of `03_results.md`: `> [SYNC YYYY-MM-DD] Updated/Added: <IDs & summary metrics>; Sources: <log/csv paths>.`
12. List missing critical parameters (nuclear data library version, ray spacing, physical core count, compiler flags) in an `Open Questions / Missing Ground Truth` checklist at the end of the bundle. Never fill a gap by inference.
13. Do not touch `04_refs.bib` or `05_lit_matrix.md`. They are stage 01 outputs.

## Quality gate

Before ending the turn, verify:

- Every table and metric block in `03_results.md` cites its exact source file path. Every number has a traceable source filename or an explicit `[derived: ...]` tag.
- Every `Total core-time` entry specifies units (`core·s` or `core·h`) and core type (`physical` / `SMT` / `Not Reported`).
- Every symbol used in `02_equations.tex` appears in the Unified Nomenclature Table with no duplicate conflicting definitions.
- In `Sync` mode, `03_results.md` still holds every existing human commentary block and every unrelated benchmark block.
- Every critical parameter the repository does not report (nuclear data library version, ray spacing, physical core count, compiler flags) appears in the `Open Questions / Missing Ground Truth` checklist.

## Next stage

Stage 03 reads `paper/context/` as its only ground truth. It produces the advisor overview outline (`paper/outline.md`) behind the human gate, then the English draft (`paper/draft.md`). It cites only the metrics that prove the thesis, so `03_results.md` stays broader than the manuscript.

End the turn with three items: the artifacts written (`01_facts.md`, `02_equations.tex`, `03_results.md`, plus `_parsed_logs.md`), the quality gate result, and the single next action. Reply in the user's language.
