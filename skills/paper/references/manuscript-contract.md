# Manuscript & Experiment Contract (template)

Copy this file to the root of each paper repository under `~/dev/<area>/`, for example `~/dev/academic/paper-control-rod-movement/AGENTS.md`, and fill in the bracketed `[...]` fields once per manuscript. Also copy `templates/paper-repo/README.md` to `README.md` and `templates/paper-repo/gitignore.txt` to `.gitignore`. Solver repositories normally sit beside it in the same area. Both Antigravity CLI and Pi load the repository `AGENTS.md` automatically for every session that works in that repository, so the contract reaches the agent without being repeated in chat.

## 1. Project Identity & Scientific Scope
- **Working Paper Title:** `[Working Title in English]`
- **Target Journal:** `[Annals of Nuclear Energy (ANE) | Progress in Nuclear Energy (PNE)]`
- **Primary Solvers:**
  - `CORE-MOC` — OpenMOC-derived **Direct 3D MOC** + CMFD solver (pure CPU: MPI + OpenMP + SIMD, NUMA & memory/hotspot optimization; **no GPU**).
  - `OpenMC` — Continuous-energy Monte Carlo transport / depletion / transient solver.
  - `MC–MOC Coupling` — OpenMC microscopic/depletion tallies providing multigroup cross sections to CORE-MOC (avoiding deterministic resonance self-shielding modules).
- **Problem Regime:** `[Eigenvalue | Fixed-source | Transient | Depletion | Multi-physics]`
- **Active Benchmarks:** `[e.g., 2D/3D C5G7, BEAVRS, VERA, VVER-1000 (Hexagonal), C5G7-TD, Fusion Shielding/Activation]`
- **Primary Reference Hardware:** `[CPU Model, Sockets, NUMA Nodes, Physical Cores/Node, SMT On/Off, Compiler & Flags]`

---

## 2. Workspace Layout & External Solver Repositories (Read-Only Code Context)

### 2.1 External Solver Repositories (READ-ONLY)
- **CORE-MOC Repository:** `[path, for example ../<moc-repo>]`
  - **Pinned Commit / Tag:** `[<git-sha-or-tag>]`
  - **Build / Compiler Preset:** `[e.g., Release / GCC 13 / -O3 -march=native -fopenmp]`
- **OpenMC Repository:** `[path, for example ../openmc]`
  - **Pinned Commit / Tag:** `[<git-sha-or-tag>]`
  - **Nuclear Data Library Path / Version:** `[e.g., ENDF/B-VIII.0]`

**Strict Boundary Rule for External Repositories:**
- During stage 02 (context) — or when checking equations, CMake flags, ray-tracing kernels, and MC–MOC interfaces — agents **MAY read** source files, headers, and build configs under the solver repositories recorded above.
- Agents **MUST NEVER modify, create, format, or commit any file outside this standalone paper repository**, and **MUST NOT** alter the solver repositories' own `AGENTS.md`.
- Always record the exact commit SHAs of `CORE-MOC` and `OpenMC` in `paper/context/01_facts.md` for full reproducibility. If a later backfilled run uses a newer solver commit, log it under `01_facts.md` Section 1.5 (`Configuration Deltas`).

### 2.2 Standalone Paper Repository Layout

```text
~/dev/<area>/
├── <moc-repo>/                   # Solver repo (READ-ONLY; keeps its own dev AGENTS.md)
├── <mc-repo>/                    # Solver repo (READ-ONLY; keeps its own dev AGENTS.md)
└── paper-<topic>/                # This repo, for example paper-control-rod-movement
    ├── AGENTS.md                 # This contract (auto-loaded by the agent)
    ├── README.md                 # status and next, per the file-system project template
    ├── .gitignore                # Ignores raw PDFs, parsed cache, temp audit artifacts
    ├── benchmarks/               # Paper-specific input decks, Slurm/PBS job scripts
    ├── logs/                     # Raw CORE-MOC & OpenMC stdout/stderr run logs
    ├── results/                  # Post-processed CSVs, plotting scripts, figures (>=300 dpi/PDF)
    └── paper/
        ├── lit/
        │   ├── pdfs/             # Git-ignored full-text PDFs (institutional download)
        │   ├── parsed/           # Git-ignored page-indexed Markdown (<!-- PAGE N -->)
        │   └── verify_queue.md   # Stratified Tier-1/Tier-2 human verification queue
        ├── context/              # Sole Ground-Truth Bundle (read-only during drafting/auditing)
        │   ├── 01_facts.md       # Setup, discretization, MC-MOC coupling, CPU platform, SHAs
        │   ├── 02_equations.tex  # Unified Nomenclature Table + exact LaTeX equations
        │   ├── 03_results.md     # Full-spectrum log metrics, core-time, scaling, figure inventory
        │   ├── 04_refs.bib       # Verified BibTeX (firstauthorYear_keyword)
        │   └── 05_lit_matrix.md  # 12-column page-anchored literature comparison matrix
        ├── scope.md              # Claim, journal, literature position, model papers
        ├── outline.md            # Concise single-language advisor overview (default) or bilingual storyboard
        ├── draft.md              # Single Source of Truth (SSOT) English manuscript
        ├── gap_backlog.md        # Machine-synced EXP_TODO / FIG_TBD / TAB_TBD / LIT_TODO tracker
        ├── review/               # audit_report.md, comments.md, changelog_vN.md
        ├── submission/           # Pass 3 deliverables (highlights, cover letter, statements)
        └── build/                # Compiled DOCX & elsarticle LaTeX artifacts
```

---

## 3. Non-Negotiable Ground-Truth & SSOT Rules

1. **Single Source of Truth (SSOT):**
   - `paper/draft.md` is the **sole editable manuscript source**. Compiled `.docx` files in `paper/build/` are read-only advisor review artifacts; advisor feedback always flows back into `paper/draft.md` through stage 06 (comment extraction) and stage 05 (revision).
   - `paper/context/` is the **sole numerical, equational, and citation ground truth**. Agents MUST NEVER fabricate numbers, DOIs, runtimes, or citations from parametric memory.
2. **Full-Spectrum Capture, Selective Downstream Use:**
   - `paper/context/03_results.md` captures all available metrics extracted from `logs/` and `results/` (missing counters marked `N/A`): FSR count, 2D/3D track count, track segment count, timing breakdown (total wall-clock, ray-tracing, transport sweep, CMFD solve, OpenMC phase timers), **Total core-time (`core·s` / `core·h`, stating `physical` vs. `SMT` core basis)**, throughput (`tracks/s`, `segments/s`, `particles/s`), $k_{\mathrm{eff}}$ bias (`pcm`), pin power RMS/Max (`%`), MC $1\sigma$ & FOM (explicitly stating wall-clock vs. core-time for $T$), strong/weak scaling, peak memory (`GB`), and NUMA/hotspot notes.
   - `paper/draft.md` curates only the metrics that prove this paper's thesis; stage 04 applies claim-triggered checks ("声明什么、核查什么").
3. **Incremental State Protection:**
   - Never overwrite or re-summarize `[VERIFIED]` rows in `paper/context/05_lit_matrix.md`.
   - Never delete human-written physical explanations in `01_facts.md`, `02_equations.tex`, or `03_results.md` during `Sync` mode.
   - Log any discretization, hardware, or solver-commit delta across later runs in `01_facts.md` Section 1.5 (`Configuration Deltas`).
4. **Stub-First Policy (Never Block v1 on Pending Runs):**
   - Use standardized ID tags across `outline.md`, `draft.md`, and `gap_backlog.md`:
     - `[EXP_TODO: E# | spec]`
     - `[FIG_TBD: F# | spec]`
     - `[TAB_TBD: T# | spec]`
     - `[LIT_TODO: L# | spec]`
     - `[DATA_TBD: E# | spec]`
     - `[CITE_NEEDED: topic]`
   - Author inline revision instructions inside `paper/draft.md` use HTML comments (`<!-- AI: ... -->`), which remain hidden if left during Pandoc compilation and are stripped upon Class A resolution.

---

## 4. Domain Terminology & Formatting Invariants

- **Direct 3D MOC vs. 2D/1D:** Always name CORE-MOC's 3D formulation **Direct 3D MOC** (or *True/Full 3D MOC*). Never conflate it with **2D/1D coupling** methods.
- **MC–MOC Coupling Hygiene:** Whenever OpenMC generates multigroup XS/depletion inputs for CORE-MOC, explicitly specify transport correction ($P_0$ outflow/inflow, CMM, or explicit $P_N$), homogenization equivalence (SPH/ADF/none), and MC $1\sigma$ noise impact.
- **Total Core-Time & FOM Precision:** Always pair `Total core-time` with physical vs. SMT core basis; always define whether FOM ($1/(R^2 T)$) uses wall-clock time or core-time.
- **Citation & Cross-Reference Syntax (Pandoc-Crossref):**
  - BibTeX citekey convention: `firstauthorYear_keyword` (lowercase ASCII).
  - Citations: `[@key]` or `@key`.
  - Labels & refs: `{#fig:id}` / `@fig:id`, `{#tbl:id}` / `@tbl:id`, `$$ ... $$ {#eq:id}` / `@eq:id`, `{#sec:id}` / `@sec:id`.
- **Elsevier 2026 Compliance:**
  - All numerical plots in `results/` must be generated programmatically from simulation data (never AI-synthesized or AI-altered).
  - Highlights must contain 3–5 bullets, each strictly <= 85 characters including spaces.
  - Include CRediT, Competing Interest, Data Availability, and Elsevier 2026 Generative AI Declaration statements.
  - Do not upload restricted/proprietary reactor parameters or unpublished source code to non-private free AI platforms.

---

## 5. Stage Routing

| Stage | Ask for | Mode / Key Rule | Primary Outputs |
| :--- | :--- | :--- | :--- |
| **1. Literature** | stage 01 | `Init` or `Append` (protect `[VERIFIED]` rows; page-anchored quotes) | `context/04_refs.bib`, `05_lit_matrix.md`, `lit/verify_queue.md` |
| **2. Ground Truth** | stage 02 | `Init` or `Sync` (parse `logs/` & `results/` + read solver repos; tag `[derived]` core-time) | `context/01_facts.md`, `02_equations.tex`, `03_results.md` |
| **3. Outline & v1** | stage 03 | **Mandatory Human Gate** after concise `outline.md`; reverse-order 4-stage `draft.md` | `scope.md`, `outline.md`, `draft.md`, `gap_backlog.md` |
| **4. Blind Audit** | stage 04 | **MUST run in a fresh context**; `outline` / `draft` / `submission` Zero-TBD gate | `review/audit_report.md`, `review/_preflight.md` |
| **5. Revision** | stage 05 | Minimal-diff only: `--backfill`, `--pass 1`, `--pass 2`, `--pass 3` + 6-surface Ripple Sync | Patched `draft.md`, `review/changelog_vN.md`, `submission/*` |
| **6. Build & Sync** | stage 06 | Native OMML DOCX (`--line-numbers` toggle), `elsarticle` `.tex`, Word comment extraction | `build/*.docx`, `build/*.tex`, `review/comments.md` |

---

## 6. Git Hygiene & Commit Conventions
- Always inspect `git diff paper/draft.md` after running stage 05 before committing.
- Keep commits atomic across context updates and manuscript revisions:
  - `chore(paper): pin CORE-MOC/OpenMC commits and init context`
  - `chore(paper): append L1 wang2025 literature matrix row`
  - `chore(paper): sync E1 3D C5G7 16-128 core scaling logs`
  - `feat(paper): draft v1 manuscript from approved outline`
  - `revise(paper): backfill E1/F4/L1 with cross-section ripple sync`
  - `revise(paper): pass-2 symbol consistency and advisor comments v2`
  - `release(paper): pass-3 ANE submission polish and pack`
