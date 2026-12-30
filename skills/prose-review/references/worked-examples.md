# Worked Examples for Prose Review

Read this reference on demand to calibrate severity tiers, located review formatting, before/after seven-dimensional semantic-fidelity comparisons, missing-information epistemic distinctions, justified non-intervention, and technical-prose diagnostics. All excerpts below are self-contained pedagogical examples, not answer keys or empirical studies.

## 1. Cohesion Without Coherence: Diagnosing a Two-Paragraph Draft

**Origin:** Adapted environmental-monitoring diagnostic exercise (`C.3`).
**Principles:** `P01`, `P04`, `P07`, `P08`, `P14`, `P15`, `P17`, `C.2`.

**Supplied excerpt (illustrative):**
> Para. 1: From June to August 2025, sensors measured air temperatures across 20 urban neighbourhoods in one city, ten with a lot of trees and ten with fewer trees. Mean daytime air temperature was 30.2°C versus 32.5°C, whereas the nighttime difference was only 0.2°C. This was particularly noticeable. Because trees provide shade and release water vapour, the cooling effect of trees was much stronger during the daytime. In addition, urban trees can improve air quality and provide habitats for birds and insects.
> Para. 2: However, the study was conducted in one city over three months. Yet the study did not control paved surface area across neighbourhoods, it is difficult to isolate tree effects. Although planting more trees can effectively reduce urban temperatures and is obviously a good way to cool cities, further studies are needed.

**Prioritized diagnosis:**

- **Factual and evidential risk:**
  - *Location:* Para. 1 (`"Because trees provide shade... the cooling effect of trees was much stronger"`) and Para. 2 (`"can effectively reduce urban temperatures"`).
  - *Diagnosis:* Asserts causation via `Because` and `effectively reduce` immediately before admitting paved surface area was uncontrolled across neighbourhoods, contradicting the design's evidential limits (`P07`, `P08`). Also leaves the direction of the `0.2°C` nighttime difference unreported.
  - *Semantic boundary:* Any revision must classify uncontrolled paved surface as a *potential confounder*, retain the stated categories (`more trees` / `fewer trees`) rather than inventing canopy cover, keep `June to August 2025` without assuming hemisphere `"summer"`, and leave the unreported nighttime direction unguessed.
- **Structural and logical problem:**
  - *Location:* Para. 1 final sentence (`"In addition, urban trees can improve air quality and provide habitats..."`) followed by Para. 2 opener (`"However, the study was conducted in one city..."`).
  - *Diagnosis:* Surface transitions (`In addition`, `However`) mask a coherence failure (`P14`): the habitat sentence breaks paragraph unity (`P17`) and severs Para. 2's `However` from the temperature results it qualifies.
- **Wording and mechanics issue:**
  - *Location:* Para. 1 (`"a lot of trees"`, `"This was particularly noticeable."`) and Para. 2 (`"Yet the study did not control..., it is difficult..."`, `"obviously a good way"`).
  - *Diagnosis:* Colloquial quantifier (`P01`), ambiguous bare `This` (`P15`), subjective hype (`P04`), and a comma splice.

## 2. Before/After Seven-Dimensional Semantic-Fidelity Audit

**Origin:** Adapted satellite-laser-ranging revision comparison from a published study (TianQin, Section 1.1) and its partial revision (`C.2`, `C.3`).
**Principles:** `P06`, `P07`, `P12`, `C.2`.

The table summarizes the five paragraphs of Section 1.1 and their partial revision. Bracketed numbers belong to the source text; comparing wording alone cannot establish whether the underlying references warrant the original claims.

| Source meaning | Proposed change | Review decision |
|---|---|---|
| Para. 1 reports high Earth orbits of `1 × 10⁵ km`. | Recast the distance as approximate geocentric orbital radii. | Ask whether `1 × 10⁵ km` denotes orbital radius or altitude before naming the parameter. |
| Para. 2 cites initial position and initial velocity accuracy targets of `5 m` and `2 mm s⁻¹` `[3]`. | State the mission requirements in active voice. | Keep the clearer subject and the initial-state qualifier; note that the excerpt gives no explicit acceptance inequality, error statistic, or evaluation epoch. |
| Para. 3 identifies satellite laser ranging (SLR) as the space-geodetic technique with the highest range-measurement precision `[4]`, used to calibrate orbit-determination accuracy or compensate for errors `[5]`. | Soften to `"highly precise"` and change `calibrate` to `assess`. | Flag weakened superlative strength and narrowed technical action; verify `[4]` and `[5]` before accepting either edit. |
| Para. 3 reports about `15%` long-arc coverage for observations supplied by the International Laser Ranging Service (ILRS) `[14]`. | Keep the percentage but drop the first-mention expansion of `ILRS`. | Restore the expansion and keep historical ILRS coverage distinct from the `15%` observation rate assumed in Para. 4. |
| Para. 4 simulates ranging from 7 worldwide stations (`30°` minimum elevation, `15%` assumed observation rate, `~1 cm` statistical error) and reports that 3D positioning accuracy can reach `1.69 m` while velocity accuracy is about `0.12 mm s⁻¹`. | Add a purpose clause, retain simulation context, change `can reach` to `was`, and assert compliance with the targets. | Keep the purpose clause and simulation framing; restore attainability (`can reach`). Although the values are numerically below `5 m` and `2 mm s⁻¹`, compliance requires matching error definitions, evaluation epochs, and acceptance criteria. |
| Para. 5 motivates lunar retro-reflector tests by the need for a sufficient budget of laser ranging capability. | Describe lunar retro-reflectors as `"more distant targets"`. | Retain the capability-margin rationale and make the distance baseline explicit if the source supports it. |

## 3. Missing-Information Epistemic Status Audit

**Origin:** Local integration example (`L01`).
**Principles:** `P05`, `P07`, `C.2`, `L01`.

**Supplied context:** An experiment table gives 5-run median wall-clock times (`412 s` baseline vs. `287 s` optimized) and notes explicitly that *GPU acceleration was not evaluated* and *Run 3 was excluded because of a node reboot*. The table does not list run-to-run variance or memory-bandwidth counters, without explaining why.

**Faulty draft sentence under review:**
> *"Because timing variance and memory-bandwidth counters were not measured and GPU acceleration showed no speedup, the optimization relies solely on CPU cache locality."*

**Prioritized diagnosis:**

- **Factual and evidential risk (highest impact):**
  - *Misclassified missing information:* The supplied table simply omits timing variance and memory-bandwidth counters (`unreported`); claiming they were `"not measured"` (`unmeasured`) falsely infers unperformed work from unsupplied results.
  - *Unsupported GPU result:* Retain `"GPU acceleration was not evaluated."` The note establishes neither zero speedup nor whether GPU work would have been empirical measurement or simulation.
  - *Omitted exclusion disclosure:* Run 3 was `excluded` because of a node reboot and should be stated transparently rather than silently dropped.
  - *Unwarranted causal claim:* `"relies solely on CPU cache locality"` overstates what timing medians alone establish without counter data (`P07`, `P08`).
- **Author questions:** Confirm which runs contributed to each median and whether dispersion estimates or counter readings exist elsewhere.

## 4. Justified Non-Intervention Exemplar

**Origin:** Locally constructed Methods passage illustrating justified non-intervention.
**Principles:** `P04`, `P08`, `P13`, `P15`, `C.1`.

> *Supplied passage (Methods excerpt):* To verify numerical convergence without altering physical cross sections, we refined the spatial mesh from 64 to 256 cells along each axis while holding the angular quadrature fixed at `S8`. We did not disable transport-correction terms during these runs because doing so would change the underlying scattering operator. Across all three meshes, the solver ran in double precision with a convergence tolerance of `10⁻⁸` on the scalar flux.

**Model review response:**

- **Overall assessment:** Recommendation: leave the passage unchanged. No factual risks, structural problems, or wording defects require revision. The excerpt states its methodological objective upfront, preserves exact numerical conditions, uses active voice purposefully for verification choices, and maintains clear Given–New progression.
- **Unconventional choices intentionally retained:**
  - Active first-person clauses (`we refined`, `We did not disable`) are retained in Methods because they foreground deliberate authorial verification decisions (`P04`, `C.1`).
  - Clause-local substitution (`doing so`) is retained because its antecedent (`disable transport-correction terms`) sits immediately prior and stays unambiguous (`P15`).
  - Fronted purpose (`To verify...`) and post-posed warranted cause (`because...`) align accurately with discourse focus (`P08`, `P13`).

## 5. Technical Benchmark Provenance, Terminology, and Chinese Prose Patterns

**Origin:** Inherited engineering-review diagnostics (outside `P01`–`P24`).

Key defects caught in software and computational-engineering reports (in English or Simplified Chinese):

- **Precision of numerical comparisons (Factual risk):** If two reported values of `k_eff` both read `1.18468`, accept agreement to five decimal places and ask for the unrounded values before accepting a claim of exact equality.
- **Non-like-for-like memory reduction (Factual risk):** Dividing a redesigned solver's post-deallocation resident memory (`4.2 GB`) by a baseline's mid-sweep peak RSS (`8.9 GB`) to claim a `53% peak memory reduction` compares incompatible lifecycle points; require peak-to-peak measurements under identical configurations.
- **Prototype-versus-baseline misattribution (Factual risk):** Attributing a bug introduced in an intermediate prototype branch to upstream `main` distorts root-cause history; verify baseline commit hashes and raw logs directly.
- **Domain-term collisions and notation (Wording or Factual issue):** Replace `O(0)` for zero extra allocation with `0` or `0 bytes`; distinguish software regression tests from physics or numerical validation; do not label golden-output regression tests as `snapshot tests`; in Chinese engineering notes, flag borrowed numerical-convergence terms used loosely for code cleanup and replace corporate/LLM buzzwords with plain domain verbs while preserving the Chinese source text and untranslated technical identifiers.
