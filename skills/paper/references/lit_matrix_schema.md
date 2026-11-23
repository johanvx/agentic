# Reactor Physics & CPU HPC Literature Matrix Schema

Use this schema for `paper/context/05_lit_matrix.md` and `paper/lit/verify_queue.md`.

## 1. Status Tags
- `[VERIFIED]` — Human author has spot-checked numbers, setup premises, and limitations against the original PDF. Protected from overwrite in `Append` mode.
- `[UNVERIFIED]` — Extracted from full-text PDF by AI; awaiting human spot-check via `verify_queue.md`.
- `[ABSTRACT_ONLY]` — Full text unavailable; restricted to high-level background only (must NOT be used for quantitative benchmark comparison).
- `[DOI_UNVERIFIED_OFFLINE]` — Extracted without API DOI verification; run `bib_lookup_verify.py verify` when network access returns.

## 2. Mandatory 12-Column Matrix (`paper/context/05_lit_matrix.md`)

All 12 columns are mandatory. Write `Not Reported` if the source PDF omits a field.

| Column | Required Content & Domain Conventions |
| :--- | :--- |
| **1. Citekey & Status** | `@firstauthorYear_keyword` + status tag (`[VERIFIED]` / `[UNVERIFIED]`). |
| **2. Problem Type** | `Eigenvalue` / `Fixed-source` / `Transient` / `Depletion` / `Multi-physics` (e.g., neutronics-TH). |
| **3. Geometry & Benchmarks** | Explicit dimensionality (`2D`, `Direct 3D`, `2D/1D`), lattice type (`Cartesian` / `Hexagonal`), and benchmarks (e.g., `C5G7`, `BEAVRS`, `VERA`, `VVER-1000`, `C5G7-TD`, fusion shielding/activation). |
| **4. XS & Energy Groups** | Nuclear data library (`ENDF/B-VII.1`, `ENDF/B-VIII.0`, etc.), `CE` (continuous-energy) or group count (`7g`, `47g`, `175g`), scattering order (`P0` transport-corrected, `P1`–`P5`). |
| **5. Transport & Coupling Method** | Exact solver architecture: `Direct 3D MOC` (on-the-fly vs. stored tracks), `2D/1D` (specify axial solver), `MC` (e.g., OpenMC), or `MC–MOC coupling` (specify XS tallying, transport correction `P0`/`CMM`/`PN`, homogenization equivalence `SPH`/`ADF`, depletion coupling). |
| **6. Acceleration / VR** | Deterministic acceleration (`CMFD`, `odCMFD`, `pCMFD`, `DSA`, damping/relaxation) or Monte Carlo variance reduction (`WW`, `CADIS`, `FW-CADIS`). |
| **7. Discretization & Problem Scale / MC Stats** | **MOC:** ray spacing, azimuthal/polar angles, axial mesh, `FSR count`, `2D/3D track count`, `track segment count`, convergence criteria.<br>**MC:** inactive/active batches, particles/batch, Shannon entropy check, tally `1σ` relative uncertainty. |
| **8. Accuracy Metrics** | Reference solution source, `$k_{\mathrm{eff}}$` bias (`pcm`), pin/assembly power `RMS` & `Max` relative error (`%`), transient power peak/time error, or nuclide inventory relative error. |
| **9. Hardware & Parallel Model** | CPU model, sockets/NUMA topology, total cores (`physical` vs. `SMT`), parallel programming model (`MPI+OpenMP+SIMD`, vectorization target, memory layout/NUMA binding). Note if GPU was used. |
| **10. Performance, Time Breakdown & Core-Time** | `Total wall-clock time`, `Total core-time (core·s or core·h)`, phase breakdown (`ray-tracing`, `transport sweep`, `CMFD`), throughput (`tracks/s`, `segments/s`, `particles/s`), `FOM` (state wall-clock vs. core-time), strong/weak scaling efficiency, speedup baseline, and `peak memory (GB)`. |
| **11. Limitations & Failure Modes** | Explicit weaknesses from Results/Discussion: divergence in optically thick/void regions, memory explosion, MPI/NUMA communication bottleneck, MC statistical noise impact on MOC/CMFD, manual tuning requirements, or geometry constraints. |
| **12. Source Anchor** | Exact provenance for key numbers & limitations: `[citekey, Sec. X.Y, p. N: "verbatim snippet <= 20 words"]`. Multiple anchors separated by `; `. |

## 3. Matrix File Header Template (`paper/context/05_lit_matrix.md`)

```markdown
# Literature Comparison Matrix

> Last updated: YYYY-MM-DD | Mode: Init / Append | Verified entries: X / Y

| Citekey & Status | Problem Type | Geometry & Benchmarks | XS & Energy Groups | Transport & Coupling Method | Acceleration / VR | Discretization & Scale / MC Stats | Accuracy Metrics | Hardware & Parallel Model | Performance, Time Breakdown & Core-Time | Limitations & Failure Modes | Source Anchor |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `@example2024_moc` `[UNVERIFIED]` | ... | ... | ... | ... | ... | ... | ... | ... | ... | ... | `[example2024_moc, Sec. 4.1, p. 8: "..."]` |

## Research Gap Synthesis
- **Gap 1 (Methodological / Physical):** ... (Supported by `@key1`, `@key2`)
- **Gap 2 (CPU HPC / Memory / Scaling):** ... (Supported by `@key3`)
- **Gap 3 (Benchmark / Geometry Coverage):** ...
```

## 4. Verification Queue Template (`paper/lit/verify_queue.md`)

```markdown
# Human Verification Queue

> Instructions: Spot-check each item against the cited page in `paper/lit/pdfs/`. Once confirmed, change `[UNVERIFIED]` to `[VERIFIED]` in `paper/context/05_lit_matrix.md` and tick `[x]` below.

## Tier 1 — Core Baselines (Verify Equations, Setup & All Numbers)
- [ ] `@citekey1` (Related TODO: `L1` / `Init`)
  - **PDF:** `paper/lit/pdfs/<filename>.pdf`
  - **Verify Discretization / Scale (p. X):** Confirm exact ray spacing, angles, FSRs/segments, and convergence tolerance.
  - **Verify Performance Baseline (p. Y):** Confirm whether reported speedup is against unaccelerated MOC, damped CMFD, or single-node run; verify physical core count and `core·h`.
  - **Verify Limitation Claim (p. Z):** Check verbatim context of reported bottleneck/failure mode.

## Tier 2 — Supporting References (30-Second Spot Check)
- [ ] `@citekey2` — Check p. X for `k_eff` bias (`XX pcm`) and p. Y for quoted limitation.

## Flagged Issues (DOI / Missing Full Text / Ambiguity)
- `@citekey3`: DOI lookup returned metadata mismatch — confirm year/journal manually.
```
