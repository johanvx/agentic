# Ground-Truth Context Bundle Templates (`paper/context/`)

Use these exact schemas when generating or updating `01_facts.md`, `02_equations.tex`, and `03_results.md`.
Write `N/A` for unavailable fields; write `[USER_CONFIRM]` when a critical setup detail cannot be inferred from repo files.

---

## 1. Template for `paper/context/01_facts.md`

```markdown
# Experimental Facts & Configuration Ground Truth

> Last synced: YYYY-MM-DD | Mode: Init / Sync | Target Journal: ANE / PNE

## 1.1 Study Scope & Core Claims
- **Working Title / Topic:** ...
- **Problem Type:** Eigenvalue / Fixed-source / Transient / Depletion / Multi-physics
- **Primary Code(s):** CORE-MOC (Direct 3D MOC + CMFD, OpenMOC-derived) / OpenMC / MC–MOC Coupled Workflow
- **Core Technical Contributions (3–4 bullet claims to be proven by `03_results.md`):**
  1. ...
  2. ...
  3. ...

## 1.2 Benchmarks, Geometry & Nuclear Data
- **Benchmarks Studied:** e.g., 2D/3D C5G7, BEAVRS, VERA, VVER-1000 (Hexagonal), C5G7-TD, Fusion Shielding/Activation
- **Geometry Representation:** Direct 3D extruded / constructive solid geometry (CSG) / Hexagonal lattice (explicitly note distinction from 2D/1D coupling if MOC)
- **Nuclear Data Library:** e.g., ENDF/B-VII.1, ENDF/B-VIII.0, C5G7 7-group library
- **Energy Groups & Scattering:** e.g., 7g / 47g / 175g / Continuous-Energy (CE); scattering order (`P0` transport-corrected / `P1`–`P5`)

## 1.3 Solver Discretization & Convergence Settings
- **Direct 3D MOC (CORE-MOC):**
  - Ray spacing ($\Delta r$): ... cm | Axial mesh / extrusion height: ... cm
  - Angular quadrature: ... azimuthal angles, ... polar angles per octant (e.g., Tabuchi–Yamamoto / Gauss–Legendre)
  - Track generation mode: On-the-fly / Stored 2D + axial extrusion / Modular
  - CMFD acceleration: Coarse mesh layout, damping/relaxation scheme ($\omega$), linear solver
  - Convergence criteria: $\epsilon_{k_{\mathrm{eff}}} = \dots$, $\epsilon_{\text{source}} = \dots$
- **Monte Carlo (OpenMC):**
  - Batches: ... inactive / ... active | Particles per batch: ...
  - Convergence diagnostics: Shannon entropy checked (`Yes`/`No`/`N/A`)
  - Variance reduction (if any): ...
- **MC–MOC Coupling Details (fill if applicable, else `N/A`):**
  - Coupling workflow: e.g., OpenMC micro/depletion tally -> multigroup XS -> CORE-MOC transport
  - Transport correction: Outflow/Inflow $P_0$ / Cumulative Migration Method (CMM) / Explicit $P_N$
  - Homogenization equivalence: None / SPH / ADF / Fine-mesh tally
  - MC statistical noise handling / sensitivity tested: ...

## 1.4 Pure CPU HPC Platform & Build Configuration
- **CPU Model & Architecture:** e.g., Dual-socket Intel Xeon / AMD EPYC / ARM (specify SIMD ISA: AVX2 / AVX-512 / SVE / NEON)
- **Topology & Memory:** Sockets: ..., NUMA nodes: ..., Physical cores/node: ..., SMT/Hyper-Threading: Enabled/Disabled, L3 cache: ..., DRAM capacity & peak bandwidth: ...
- **Software & Compiler Stack:** OS, Compiler & version (GCC/Clang/ICX), Key flags (e.g., `-O3 -march=native -fopenmp`), MPI implementation
- **Parallel & Optimization Strategy:** MPI domain/angle/group decomposition, OpenMP threading & scheduling, SIMD vectorization dimension (e.g., over energy groups / tracks), NUMA pinning & first-touch policy
- **Profiling Tools Used (if any):** e.g., Linux `perf`, Intel VTune, LIKWID, Roofline analysis (`N/A` if not profiled)

## 1.5 Configuration Deltas Across Runs (Sync Log)
- Record any run that deviates from the baseline discretization or hardware above (e.g., different ray spacing or node count).
```

## 2. Template for `paper/context/02_equations.tex`

```tex
% ==============================================================================
% Ground-Truth Equations & Unified Nomenclature
% Source of truth for stages 03 (drafting) and 04 (audit).
% Do NOT alter symbols arbitrarily during drafting.
% ==============================================================================

% --- 1. Unified Symbol & Nomenclature Table ---
% | Symbol | Meaning | Units / Domain |
% | :--- | :--- | :--- |
% | $\psi_g(\mathbf{r}, \boldsymbol{\Omega})$ | Angular neutron flux in energy group $g$ | $\mathrm{cm^{-2}\,s^{-1}\,sr^{-1}}$ |
% | $\phi_{i,g}$ | Scalar flux in FSR $i$, energy group $g$ | $\mathrm{cm^{-2}\,s^{-1}}$ |
% | $\Sigma_{t,i,g}$ | Macroscopic total cross section in FSR $i$, group $g$ | $\mathrm{cm^{-1}}$ |
% | $q_{i,g}$ | Isotropic total source in FSR $i$, group $g$ | $\mathrm{cm^{-3}\,s^{-1}}$ |
% | $s_{k}$ | Track segment length for segment $k$ | $\mathrm{cm}$ |
% | $k_{\mathrm{eff}}$ | Effective multiplication factor | dimensionless |
% | $T_{\mathrm{wall}}, T_{\mathrm{core}}$ | Wall-clock time and total core-time ($T_{\mathrm{wall}} \times N_{\mathrm{cores}}$) | $\mathrm{s}$ or $\mathrm{h}$; $\mathrm{core\cdot s}$ or $\mathrm{core\cdot h}$ |
% | $\mathrm{FOM}$ | Monte Carlo Figure of Merit ($1 / (R^2 T)$) | $\mathrm{s^{-1}}$ or $(\mathrm{core\cdot s})^{-1}$ |

% --- 2. Governing Equations ---
% EQ:moc_char — Characteristic transport equation along track segment k
\begin{equation}
\psi_{g,k}^{\mathrm{out}} = \psi_{g,k}^{\mathrm{in}} e^{-\Sigma_{t,i,g} s_k}
  + \frac{q_{i,g}}{\Sigma_{t,i,g}} \left(1 - e^{-\Sigma_{t,i,g} s_k}\right)
\label{eq:moc_char}
\end{equation}

% Add CMFD, MC-MOC coupling (XS/SPH/CMM), transient, or performance model equations below
% with stable \label{eq:...} identifiers.
```

## 3. Template for `paper/context/03_results.md`

```markdown
# Numerical & HPC Results Ground Truth

> [SYNC YYYY-MM-DD] Initialized from repository logs/CSVs. (Prepend new sync notes above this line.)

## 3.1 Problem Scale & Discretization Summary

| Case ID | Benchmark / Geometry | Groups | FSR Count | 2D / 3D Tracks | Track Segments | Unknowns / Batches | Source Log |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `C1` | ... | ... | ... | ... | ... | ... | `logs/...` |

## 3.2 Physics & V&V Accuracy Results

| Case ID | Method / Code | Ref $k_{\mathrm{eff}}$ | Calc $k_{\mathrm{eff}}$ ($\pm 1\sigma$) | $\Delta k_{\mathrm{eff}}$ (pcm) | Pin Power RMS (%) | Pin Power Max (%) | Tally $1\sigma$ / FOM ($T$ def) | Source File |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `C1` | ... | ... | ... | ... | ... | ... | ... | `logs/...` |

## 3.3 Runtime Breakdown, Total Core-Time & Throughput

> Note: Always state whether $N_{\mathrm{cores}}$ is `physical` or `SMT`. Derived core-time must be tagged `[derived: T_wall × N_cores]`.

| Case ID | Config (`MPI×OMP`, core type) | Outer Iters | Total Wall Time (s) | Total Core-Time (`core·s` / `core·h`) | Ray-Tracing Time (s, %) | Transport Sweep Time (s, %) | CMFD Solve Time (s, %) | Throughput (`tracks/s`, `segments/s`, `particles/s`) | Peak Mem (GB) | Source Log |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `C1` | ... | ... | ... | ... | ... | ... | ... | ... | ... | `logs/...` |

## 3.4 Parallel Scaling, NUMA & Hotspot Profiling (Record if Available)

| Case ID | Scaling Type (Strong/Weak) | Cores (type) | Wall Time (s) | Core-Time (`core·s`) | Speedup | Efficiency (%) | MPI / Comm (%) | Hotspot / Bandwidth / NUMA Notes | Source File |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `S1` | ... | ... | ... | ... | ... | ... | ... | ... | `results/...` |

## 3.5 Figure & Visual Asset Inventory

| Fig ID | Status (`Ready` / `FIG_TBD`) | Linked TODO | File Path | Planned Label | Draft Caption & Key Takeaway |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `F1` | `Ready` | `-` | `results/fig1.png` | `@fig:label` | ... |

## 3.6 Incremental Experiment Blocks (Linked to `paper/gap_backlog.md`)
<!-- Append E1, E2, ... detailed blocks here during Sync mode -->
```
