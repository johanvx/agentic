# Claim-Triggered Reactor Physics & CPU HPC V&V Audit Checklist

Apply Module 1 and Module 6 to EVERY manuscript. Apply Modules 2–5 **only when triggered by the manuscript's scope or claims**.

---

## Module 1: Always-On Core Audit (Mandatory for All Papers)

### 1.1 Ground-Truth & Cross-Section Numeric Consistency
- [ ] Every numerical value in **Abstract, Body, Tables, Figure Captions, and Conclusions** matches `paper/context/03_results.md` verbatim.
- [ ] No discrepancy exists between Abstract highlights, main Results tables, and Conclusion bullets (especially after a stage 05 backfill).
- [ ] Every benchmark reference solution (e.g., OECD/NEA C5G7, BEAVRS, VERA, VVER) is properly cited with its nuclear data library version (e.g., `ENDF/B-VII.1`, `ENDF/B-VIII.0`).

### 1.2 Mathematical & Symbol Hygiene
- [ ] Every equation matches `paper/context/02_equations.tex` without silent sign flips, dropped indices, or unit mismatches.
- [ ] Every mathematical symbol is defined upon first appearance in prose and stays consistent throughout (e.g., do not swap $\phi$ and $\Phi$, or $\Sigma_t$ and $\sigma_t$).
- [ ] Reactivity/$k_{\mathrm{eff}}$ bias is reported in `pcm` (clearly noting $\Delta k \times 10^5$ vs. $\Delta \rho \times 10^5$ if ambiguous), and power errors include **both RMS and Max** relative error (`%`).

### 1.3 Backfill & Multi-Run Configuration Consistency
- [ ] Compare all benchmark runs against `paper/context/01_facts.md` Section 1.5 (Configuration Deltas).
- [ ] If later backfilled runs (`E1`, `E2`, ...) used a different ray spacing, quadrature, convergence criterion, compiler flag, or CPU node from earlier runs, verify this difference is explicitly disclosed in Section 3.

### 1.4 Literature Fairness & Citation Grounding
- [ ] All quantitative literature comparisons match `[VERIFIED]` rows in `paper/context/05_lit_matrix.md`; flag any comparison relying on an `[UNVERIFIED]` or `[ABSTRACT_ONLY]` row as `P0`.
- [ ] When comparing iteration counts, wall-clock times, or speedups against external papers, verify the text discloses differences in discretization (ray spacing, angles, groups, tolerance) and hardware generation.
- [ ] All `[@citekey]` keys exist in `paper/context/04_refs.bib`.

---

## Module 2: Direct 3D MOC (CORE-MOC) & CMFD *(Trigger: MOC solver present)*

- [ ] **Direct 3D MOC vs. 2D/1D Distinction:** Text accurately names CORE-MOC's formulation as **Direct 3D MOC** (or *True/Full 3D MOC*) and never conflates it with **2D/1D coupling** methods.
- [ ] **Discretization Completeness:** Ray spacing ($\Delta r$), azimuthal angle count, polar quadrature type & angles per octant (e.g., Tabuchi–Yamamoto), axial mesh/extrusion thickness, and boundary conditions (reflective/vacuum/albedo) are explicitly reported.
- [ ] **Track & FSR Scale Disclosure:** For full-core or performance claims, FSR count, 2D/3D track counts, and track segment counts are accurately stated (matching `03_results.md`).
- [ ] **CMFD / Acceleration Transparency:** Coarse-mesh layout, damping/relaxation scheme (e.g., fixed $\omega$ vs. adaptive damping / odCMFD), linear solver, and convergence criteria ($\epsilon_{k_{\mathrm{eff}}}$, $\epsilon_{\text{source}}$) are specified.
- [ ] **Baseline Fairness:** Speedups over CMFD or unaccelerated MOC clearly specify the baseline (e.g., unaccelerated Direct 3D MOC vs. damped standard CMFD with stated $\omega$).

---

## Module 3: Pure CPU HPC, Parallelism & Memory *(Trigger: HPC, speedup, scaling, SIMD, NUMA, or memory optimization claimed)*

- [ ] **Hardware & Build Reproducibility:** CPU model, sockets, NUMA nodes, total cores, **physical cores vs. SMT/Hyper-Threading** status, L3 cache (when relevant), compiler + version, and optimization flags (e.g., `-O3 -march=native`) are explicitly stated.
- [ ] **Total Core-Time Reporting:** Total core-time is reported in `core·s` or `core·h` alongside wall-clock time when comparing across different core counts or against external papers, and matches $T_{\mathrm{wall}} \times N_{\mathrm{cores}}$ (physical core basis clearly stated).
- [ ] **Timing Breakdown & Throughput *(Claim-Triggered)*:**
  - If claiming ray-tracing or transport-sweep optimization, verify timing breakdown (total, ray-tracing, transport sweep, CMFD) and throughput (`tracks/s`, `segments/s`, `segment-group integrations/s`, or `particles/s`) are reported consistently.
- [ ] **Scaling Rigor:** Strong/weak scaling states the exact baseline core count (e.g., 16 cores vs. 1 node) and explains efficiency drop-off quantitatively (e.g., MPI `Allreduce`/halo communication fraction, load imbalance, or memory bandwidth saturation).
- [ ] **NUMA / SIMD / Memory Claims *(Claim-Triggered)*:** If claiming NUMA or memory-layout gains, verify supporting evidence (first-touch/pinning policy, vectorization dimension such as energy groups vs. tracks, peak memory in `GB`, and bandwidth/cache/hotspot evidence where claimed).
- [ ] **No Accidental GPU Framing:** Confirm no boilerplate text implies GPU acceleration when the implementation is pure CPU.

---

## Module 4: Monte Carlo (OpenMC) & MC–MOC Coupling *(Trigger: OpenMC, MC, or MC–MOC coupling present)*

- [ ] **MC Simulation Parameters:** Nuclear data library, temperature treatment, inactive/active batches, particles per batch, and source convergence verification (e.g., Shannon entropy) are reported.
- [ ] **Statistical Uncertainty & FOM:** Every MC result includes $\pm 1\sigma$ (or relative standard error $R$). Whenever **FOM** ($=1/(R^2 T)$) is reported, verify:
  1. $T$ is explicitly defined as **wall-clock time** or **total core-time**;
  2. Tally convergence / statistical reliability is verified.
- [ ] **MC–MOC Coupling Rigor *(Trigger: MC generates multigroup XS / depletion for MOC)*:**
  1. **Transport Correction:** Explicitly states how transport cross sections are computed (e.g., outflow/inflow $P_0$ transport correction, Cumulative Migration Method CMM, or explicit $P_N$ scattering matrices).
  2. **Homogenization Equivalence:** Explicitly states whether equivalence factors (e.g., SPH, ADF) or fine-mesh spatial tallies are applied, and quantifies any residual homogenization bias.
  3. **MC Noise Propagation:** Discusses or quantifies how $1\sigma$ statistical noise in OpenMC-tallied multigroup cross sections impacts downstream CORE-MOC $k_{\mathrm{eff}}$, pin power distribution, and CMFD convergence stability.
  4. **Depletion Coupling *(if applicable)*:** States burnup step scheme (predictor-corrector, CE/LI, substepping), tracked nuclides, and nuclide inventory relative errors.

---

## Module 5: Geometry & Regime Extensions *(Trigger: VVER, Transient, or Fusion present)*

- [ ] **VVER / Hexagonal Geometry:** Specifies hexagonal assembly pitch, rotational/reflective boundary symmetries, modular ray-tracing adaptation for hexagons, and hexagonal coarse-mesh CMFD discretization.
- [ ] **Transient Neutronics (e.g., C5G7-TD, OpenMC transient):** Reports delayed neutron group data (6/8 groups, $\beta_{\mathrm{eff}}$, $\lambda_i$), time-step discretization (implicit Euler, BDF, quasi-static/predictor-corrector), time-step size sensitivity, and peak power magnitude + timing errors.
- [ ] **Fusion Neutronics (Fixed-Source / Shielding / Activation):** Explicitly frames as **fixed-source** (not eigenvalue), specifies external source spectrum/geometry (e.g., 14.1 MeV D–T), high-order scattering ($P_3$–$P_5$), fine group structure (e.g., 175g), deep-penetration variance reduction / ray-effect mitigation, and FOM for detector/flux tallies.

---

## Module 6: Mechanical Preflight, Style & Elsevier 2026 Compliance

- [ ] **Stub Gate:**
  - `draft` mode: all placeholders use valid IDs and match `paper/gap_backlog.md`.
  - `submission` mode: **zero** remaining `EXP_TODO`, `FIG_TBD`, `TAB_TBD`, `LIT_TODO`, `DATA_TBD`, or `CITE_NEEDED` tags.
- [ ] **Crossref & Assets:** All `@fig:`, `@tbl:`, `@eq:`, `@sec:` references resolve to valid labels, and every referenced figure file exists on disk (and is reproducibly plotted from simulation data—**never** AI-synthesized data plots).
- [ ] **Anti-AI-Slop Check:** Flag banned cliché words (*delve, tapestry, landscape, groundbreaking, revolutionize, underscore, pivotal, seamless, leverage/harness* overuse) and hollow throat-clearing openers.
- [ ] **Elsevier ANE/PNE Front & Back Matter:**
  - Abstract concise (~200–250 words) and self-contained.
  - Highlights: 3–5 bullets, **every bullet <= 85 characters including spaces**.
  - Mandatory statements present: **CRediT authorship contribution statement**, **Declaration of competing interest**, **Data availability**, and **Declaration of generative AI and AI-assisted technologies in the manuscript preparation process** (Elsevier 2026 compliant).
