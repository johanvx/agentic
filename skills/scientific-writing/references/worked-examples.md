# Worked Examples for Scientific Writing

Read this reference on demand when you need concrete, self-contained illustrations of bounded drafting, semantic fidelity, missing-information epistemic status, multi-source synthesis, justified non-intervention, or multi-session research records. All numbers and project scenarios below are illustrative pedagogical examples, not empirical results from a real study.

## 1. Bounded Revision of a Cohesion-and-Coherence Draft

**Origin:** Adapted environmental-monitoring exercise (`C.3`).
**Principles:** `P01`, `P05`, `P07`, `P08`, `P14`, `P17`, `C.2`.

**Input notes and faulty draft:** A two-paragraph student draft reports temperature-sensor readings taken every 30 minutes from June to August 2025 across 20 urban neighbourhoods in one city (10 with more trees, 10 with fewer trees). Mean daytime air temperature was `30.2°C` in neighbourhoods with more trees versus `32.5°C` in those with fewer trees; the nighttime difference was `0.2°C` (direction unstated). The original draft stacked choppy sentences, used vague quantifiers (`a lot of trees`), added an off-topic sentence about wildlife habitats, spliced a clause with `Yet`, and claimed trees `"effectively reduce"` urban temperatures immediately after admitting paved surface area was uncontrolled.

**Drafting decisions applied:**

1. **Preserve unstated variables:** retain `"more trees"` and `"fewer trees"` rather than inventing canopy cover or tree-density metrics, and keep `"June to August 2025"` rather than assuming Northern Hemisphere `"summer"`.
2. **Preserve physical referents and causal boundaries:** attach heat absorption and release to `paved surfaces` (not to `"coverage"`), and classify uncontrolled paved area as a *potential confounder* rather than proven causation.
3. **Protect paragraph unity and logical links:** state the `2.3°C` daytime difference (`32.5°C - 30.2°C`) directly, leave the unreported nighttime direction unguessed, remove the off-topic wildlife-habitat sentence, and verify every connector (`whereas` for contrast, `Although` for concession).

> *Bounded demonstrative draft:* From June to August 2025, temperature sensors recorded air temperatures every 30 minutes across 20 urban neighbourhoods in one city: ten neighbourhoods with more trees and ten with fewer trees. Mean daytime air temperature was 30.2°C in neighbourhoods with more trees compared with 32.5°C in those with fewer trees (a difference of 2.3°C), whereas the nighttime temperature difference was 0.2°C. Although shading and water-vapour release from leaves offer plausible mechanisms for a larger daytime difference, these observations cannot isolate the contribution of urban trees to temperature reduction. Paved surfaces absorb and release heat, and the amount of paved surface varied across neighbourhoods without being controlled, making paved area a potential confounder. In addition, the single-city, three-month observation period limits generalization to other cities or seasons. Multi-city, multi-season studies that control for the amount of paved surface are needed before drawing causal conclusions about how effectively tree planting reduces urban temperatures.

**What must not be inferred:** Do not infer that nighttime temperatures were cooler in neighbourhoods with more trees (direction is unreported) or that paved surface area was never measured (only that it was not controlled in the reported comparison).

## 2. Explicit Links and Seven-Dimensional Semantic Boundaries

**Origin:** Adapted satellite-laser-ranging case illustration (`C.2`, `C.3`).
**Principles:** `P06`, `P07`, `P12`, `C.2`.

**Input excerpt:** An orbital-mission draft describes planned satellites in `"high Earth orbits of 1 × 10⁵ km"`, notes that `"the International Laser Ranging Service (ILRS)"` provides the `"highest precision [4]"` tracking to calibrate orbits, and reports a simulation where 3D position accuracy `"can reach 1.69 m"` and velocity accuracy `~0.12 mm s⁻¹`, compared with earlier mission targets of `5 m` and `2 mm s⁻¹`.

**Decision and audit:**

- **Helpful structural edit:** opening the simulation paragraph with a purpose clause (`To assess whether SLR can meet the mission's orbit-determination targets...`) bridges an abrupt paragraph break back to earlier mission requirements.
- **Semantic risks to reject:**
  - Changing `"high Earth orbits of 1 × 10⁵ km"` to `"geocentric orbits with radii of approximately 1 × 10⁵ km"` introduces an unverified orbital parameter (radius vs. altitude).
  - Dropping the first-mention expansion of `ILRS` or weakening `"highest precision [4]"` to `"highly precise"` loses an acronym definition and alters citation strength.
  - Changing `"can reach 1.69 m"` to `"was 1.69 m"` and asserting `"These values satisfy the stated orbit-determination requirements"` alters attainability modality and assumes matching error definitions, evaluation epochs, and tolerance directions not confirmed in the excerpt.

> *Bounded demonstrative wording:* Under these simulation assumptions, the reported 3D position accuracy (1.69 m) and velocity accuracy (~0.12 mm s⁻¹) are numerically below the 5 m and 2 mm s⁻¹ mission targets; formal compliance depends on matching error definitions, evaluation epochs, and tolerance criteria.

## 3. Limits of Explicitness and Justified Non-Intervention

**Origin:** Constructed counterexamples (`C.3`).
**Principles:** `P08`, `P12`, `P13`.

Explicit connectors degrade accuracy when they invent causation or clutter sequential procedures:

- **Forced causal link (avoid):** *"Because the detector array operated at 100 Hz, its dark-count rate remained stable across three trials."* Frequency dependence was not tested, so `Because` fabricates causation.
- **Calibrated wording:** *"The detector array operated at 100 Hz and maintained a stable dark-count rate across three trials."*
- **Over-signposted Methods prose (avoid):** *"First, we calibrated the spectrometer. Next, because calibration was complete, we recorded baseline spectra. Therefore, these baseline spectra were subsequently subtracted from the sample readings."*
- **Calibrated wording (retain clean sequence):** *"After calibrating the spectrometer, we recorded baseline spectra and subtracted them from the sample readings."*

## 4. Multi-Source Synthesis Around a Shared Question

**Origin:** Constructed synthesis example (`P18`).
**Principles:** `P17`, `P18`, `P06`.

Instead of writing three one-citation summary paragraphs covering Study A, Study B, and a vendor guide separately, group sources by mechanism, scope, and evidence type:

> *Synthesized paragraph (illustrative):* Scalability bottlenecks in 3D discrete-ordinates sweeps shift with problem decomposition and hardware architecture. Distributed-memory benchmarks show that inter-node halo exchange dominates runtime beyond 512 cores (Patel, 2023), whereas shared-memory node studies identify cache-line contention during angular sweeps as the primary limit on multi-socket CPUs (Chen, 2024). Practitioner profiling guides similarly highlight memory-bandwidth saturation on accelerators, although those vendor documents report single-kernel microbenchmarks rather than full multi-group reactor problems (Vendor Guide, 2025). Together, these findings indicate that reducing communication alone cannot improve end-to-end sweep efficiency unless on-node memory access is addressed concurrently.

**Why this works:** One controlling idea governs the paragraph, peer-reviewed empirical studies remain distinguished from vendor microbenchmarks, and no link is fabricated across incompatible problem scales.

## 5. Preserving Missing-Information Epistemic Status

**Origin:** Constructed epistemic-status example (`C.2`).
**Principles:** `P05`, `P07`, `C.2`.

**Supplied research notes (illustrative):**

- Wall-clock runtime of the updated solver decreased from `142 s` to `98 s` on a 32-core CPU node (median of 5 runs).
- Memory bandwidth counters: explicitly recorded as *not measured* because hardware performance counters were disabled on the cluster.
- Multi-node MPI scaling: explicitly recorded as *not computed* in this study.
- Run-to-run dispersion (IQR/SD) across the 5 timing runs: *not present in the supplied summary table* (no statement on whether it was calculated).
- Power-draw logs: *unavailable* due to restricted facility telemetry access.
- Case B4 (unconverged debug run): *excluded* under the pre-registered convergence criterion.

**Faulty draft (avoid):** *"Hardware counters, MPI scaling, and timing variance were not measured or computed in this study, and power draw was zero."*

**Bounded draft:** *"On the 32-core CPU node, median wall-clock runtime across five runs decreased from 142 s to 98 s after excluding Case B4 under the pre-registered convergence criterion. Memory-bandwidth counters were not measured because hardware performance counters were disabled, and multi-node MPI scaling was not computed in this study. Facility power-draw telemetry was unavailable, and run-to-run timing dispersion is unreported in the supplied summary (`[placeholder: confirm whether 5-run dispersion was computed]`)."*

**What must not be inferred:** Unreported timing dispersion must never be described as unmeasured or uncomputed merely because the supplied summary omitted it, and unavailable telemetry must never be reported as zero.

## 6. Multi-Session Project Record (`assets/research-project/`)

**Origin:** Inherited hypothetical systems scenario on locality-aware scheduling for tail latency in disaggregated storage (illustrative numbers only).
**Principles:** Inherited AI-assisted research workflow (`ai-research-workflow.md`).

For a multi-session report outside the `paper` pipeline, anchor drafting in `RESEARCH.md`, `TASKS.md`, `CHECKS.md`, and `evidence/claims.csv` before writing prose:

- **`RESEARCH.md` core entries:** state one falsifiable question (*"Does locality-aware task placement reduce p99 latency without reducing throughput?"*), explicit scope (`8–64 nodes`, read-heavy traces, excluding WAN and write-heavy workloads), quantitative success criteria (`C01` baseline within 10%, `C02` p99 reduced >= 15% with 95% CI excluding zero, and `C03` ablation isolating locality from batch size), and non-negotiables (no silent threshold tuning, no dropping GC-pause runs, report weak or negative ablations honestly).
- **`TASKS.md` and `CHECKS.md`:** bind one task card (`T03`, one variable: placement policy) to one pre-registered check (`C02`, procedure, threshold, rationale, and stop condition of > 2% throughput loss).
- **Source and result matrices before outlining:** summarize each prior study by question, method, finding, limitation, and relation to the current work; tabulate runs by claim rather than chronology:

| Run | Condition | Metric | Baseline | Delta | Uncertainty | Figure | Claim | Status |
|---|---|---|---|---|---|---|---|---|
| `R05` | Baseline | `p99 48 ms` | — | — | `95% CI [46, 51] ms` | Fig. 2 | `C01` | `supported` |
| `R07` | Locality-aware | `p99 39 ms` | `48 ms` | `-18.8%` | `95% CI [36, 42] ms` | Fig. 2 | `C02` | `supported` |
| `R08` | Ablation: batch size only | `p99 46 ms` | `48 ms` | `-4.2%` | `95% CI [45, 49] ms` | Fig. 3 | `C03` | `supported` (weak, CI overlaps baseline) |

Only `supported` claims enter Results and Conclusions. Keep the weak ablation (`R08`) as an explicit limitation rather than claiming locality is proven to be the sole mechanism.

## 7. Next-Step Decision Table and Bilingual Abstract Parity

**Origin:** Inherited workflow patterns (`ai-research-workflow.md`).

- **Next-step selection:** rank candidate follow-up experiments by question, required evidence, cheapest decisive test, cost, failure risk, and concrete decision (`pursue now`, `wait`, or `park`). Pair every new idea with a falsification criterion and a red-team prompt before running compute.
- **Bilingual abstract parity (when a deliverable includes English and another language such as Chinese):** maintain one shared claim ledger (`evidence/claims.csv`) and a small bilingual term table specifying first-use parenthetical anchoring and later single-language usage. Verify that both abstracts report identical numbers (`48 ms` -> `39 ms`), run counts (`10 runs`), uncertainty bounds (`95% CI [36, 42] ms`), scope (`at equal throughput`), and hedging strength (never introducing *"statistically significant"* in one language unless verified in both).

## 8. Porting an Approved Typst Draft to Venue Submission Format

**Origin:** Inherited build workflow (`building-documents.md`).

When an approved Typst draft (`draft.typ`) must be submitted in LaTeX or Word:

1. Record the venue class or `.dotx` template, bibliography style, page/figure/reference limits, anonymization rule, and required statements (data, code, AI use, funding, conflicts) in `SUBMISSION.md`.
2. Freeze the approved draft revision, `evidence/claims.csv` rows, figures, captions, equations, labels, citations, and author order.
3. Rebuild the structure cleanly in `submission/main.tex` (or the venue's `.docx` template) without relying on a lossy converter.
4. Compile, render every page to PNG, compare the final PDF against the approved draft, and report any discrepancies or unverified visual checks before stopping (never submit on the author's behalf).
