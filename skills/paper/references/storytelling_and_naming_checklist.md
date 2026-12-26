# Storytelling, Physical Consistency & Terminology Hygiene Checklist

Apply this checklist across **Stage 03** (self-check while drafting `outline.md` or `draft.md`), **Stage 04** (mandatory audit rubric in `outline`, `draft`, and `submission` modes), and **Stage 05** (structural revision and prose polish). Every rule below is domain-general for ANE/PNE reactor-physics and CPU HPC manuscripts; concrete examples are illustrative only.

---

## 1. Cross-Section & Ground-Truth Consistency (Zero-Tolerance Blockers)

1. **Six-Surface Alignment & Certainty Conservation:** Every recommended method, accuracy figure (pcm, RMS/max power %), scaling ratio, mesh-growth rate, `Total core-time` saving, and **hedging/certainty level** must agree across **Abstract, Highlights, Methodology, Results, Discussion, and Conclusions**. Never escalate hedged Results/Discussion claims (*point to*, *helped limit*, *may help explain*) into unqualified assertions (*limited*, *proved*) in the Abstract or Conclusions.
2. **Configuration-to-Metric Binding:** Never pair the accuracy of one configuration or refinement level with the runtime, iteration count, or memory cost of another. Always verify that every summary sentence cites metrics from the *same* case.
3. **Solver, Physics & Benchmark Regime Fidelity:** Cross-check every stated approximation against `paper/context/01_facts.md` and solver logs:
   - *Spatial & angular discretisation:* Verify flat source (FS) vs. linear source (LS), quadrature order, and CMFD acceleration status. Never describe an LS calculation as using a piecewise-constant source.
   - *Energy-group & nuclear-data regime:* Verify multi-group (MG) macroscopic XS vs. continuous-energy (CE) nuclide libraries. Never plan or report a CE Monte Carlo reference for an MG-only benchmark, or compare MG and CE timings without disclosing the regime difference.
   - *Transport & coupling assumptions:* Explicitly state transport correction ($P_0$, inflow, CMM), feedback iteration scheme, or depletion/transient time-stepping whenever invoked.
4. **Hardware Capacity vs. Job Allocation:** Separate physical node capacity (sockets, physical cores, SMT threads, NUMA domains, memory) from job allocation (`MPI ranks × OpenMP threads`) and the `Total core-time` multiplier. Never label a multi-socket node by the subset of cores allocated to a run.
5. **Scope vs. Evidence Consistency:** Never state a limitation in Discussion/Conclusions that contradicts a benchmark already demonstrated in Results, and never claim generality beyond the geometries, regimes, or scales actually tested.

---

## 2. Causal & Physical Attribution Verification

1. **Verify Every Causal Claim & Connector Precision:** Whenever prose explains *why* an error peaks, a curve oscillates, iterations drop, or scaling saturates, check the claimed mechanism quantitatively against geometry, neutronics, or hardware profiles, and match the connector to the actual relation (direct single-factor cause `because` vs. engineering design purpose `to ...` vs. partial/multi-factor attribution `helped limit` / `may help explain`):
   - *Neutronics drivers:* Flux/importance weighting, optical thickness, self-shielding, leakage gradients, spectral shifts, discretisation bias vs. physical-model error.
   - *Numerical & HPC drivers:* Iteration-count reduction vs. per-iteration sweep cost, memory-bandwidth vs. compute ceiling, MPI `Allreduce`/halo communication, NUMA cross-socket traffic, cache locality, or mesh/segment growth.
   - Never guess a geometric cause (such as assuming a mismatch fraction is largest at step 1) without checking whether all steps share the same fractional geometry while flux importance varies.
2. **Explain Counter-Intuitive Observations:** Whenever a result defies first-glance intuition—such as a homogenisation method *reducing* mesh count relative to a baseline, higher iteration counts yielding lower wall-clock time, or super-linear cache speedup—state the exact geometric or algorithmic mechanism explicitly.

---

## 3. Narrative Architecture & Storytelling Closure

1. **Proportional, Problem-First Introduction:** Keep the Introduction anchored on the paper's actual engineering bottleneck and architectural contribution. Do not let a lengthy critique of tangential method families (e.g., 2D/1D or nodal corrections in a Direct 3D MOC paper) overshadow the primary contribution.
2. **Promise–Delivery Closure:** Every physical or engineering quantity promised as motivation in the Introduction (e.g., differential/integral worth curves, pin-power peaking, strong/weak scaling, burnup reactivity swing) must be explicitly evaluated in Results. Do not stop at a coarse proxy metric (such as raw $k_{\mathrm{eff}}$ alone) when the promised deliverable amplifies errors (e.g., finite-difference derivatives or local peaking ratios).
3. **Upfront Benchmark-Role Framing:** Open the Results/Verification section by stating the purpose of each benchmark and what effect it isolates (e.g., aligned-geometry benchmark isolating solver mechanics vs. perturbed benchmark isolating approximation errors; independent external reference vs. internal self-consistency check).
4. **Separate Methodology from Empirical Guidelines:** Keep Methodology focused on governing equations, algorithmic flow (including an end-to-end flowchart whenever multiple runtime stages interact), and qualitative trade-offs. Place quantitative thresholds and engineering selection rules in Discussion *after* the numerical evidence is presented—never forward-reference empirical pcm or timing cutoffs in Methodology.
5. **Independent Reference vs. Self-Consistency Disclosure:** State clearly which benchmarks compare against an independent reference (OECD/NEA, Monte Carlo, published experimental data) and which verify internal self-consistency against a baseline mode of the same solver.

---

## 4. Citation Discipline & Relevance

1. **No Decorative or Misplaced Citations:** Do not attach recent application papers to textbook definitions, standard neutronics concepts, or your own benchmark step sizes and discretisation choices.
2. **Strict Claim–Citation Alignment:** Verify that every cited reference actually supports the specific technical statement in its sentence. Never cite an unrelated application or materials paper to justify a numerical or transport-mesh claim.
3. **Seminal + Current Balance:** When introducing classical numerical methods or physical phenomena, cite foundational/seminal references alongside recent reviews or state-of-the-art studies—never rely solely on a single recent or in-press paper.

---

## 5. Terminology & New-Concept Naming Hygiene

Whenever a manuscript introduces new methods, data structures, or workflows (or consolidates earlier drafts/theses), audit every core term against four collision zones and verify journal-corpus usage:

1. **Reactor Physics & Time Regimes:** Avoid overloading terms with established physics meanings—such as *static/dynamic*, *implicit/explicit*, *transient*, *kinetics*, or *quasistatic*—to describe steady-state spatial or algorithmic mechanics. Prefer explicit mechanism-based names (e.g., *on-the-fly material updating* vs. *position-by-position modelling*).
2. **Geometry & CSG Data Structures:** Do not reuse reserved CSG hierarchy terms (*cell*, *universe*, *lattice*, *surface*) for custom internal subdivisions that are not instances of those classes (e.g., prefer *local axial sub-meshing* over *sub-lattice* when the refinement lives inside a cell rather than creating a CSG lattice). Keep generic CSG terms lowercase unless naming a literal code class.
3. **Numerical Solvers & HPC Vocabulary:** Avoid ambiguous shorthand that collides with standard HPC terminology—such as bare *restart* (which implies disk checkpoint/restart; prefer *sequential warm-start* or *inter-position flux warm-start* for initial-guess reuse), or unqualified *speedup* / *efficiency* without specifying wall-clock vs. `Total core-time`.
4. **Transport Method Families:** Preserve strict boundaries between *Direct 3D MOC*, *2D/1D coupling*, *nodal methods*, and *Monte Carlo*.
5. **Single Canonical Form & Spelling:** Lock exactly one term, one acronym, one unit format (`core·h`, `pcm`), and one English spelling variant (British or American) throughout the manuscript. Eliminate silent acronym erosion (e.g., dropping a qualifier mid-paper) and synonym drift (e.g., alternating between *table* and *stack*, or *FSR count* and *flat-source count*).
6. **Journal-Corpus Verification (ANE / PNE & Domestic Journals):** Verify key English and Chinese technical terms against ANE/PNE titles/abstracts, `04_refs.bib`, and domestic nuclear-engineering journals per `references/ane_pne_style_policy.md` §3.5; reject unattested LLM coinages.
7. **Advisor-Decision Record (Outlines):** In the default single-language overview outline, place newly proposed terminology and candidate alternatives in an explicit upfront section (`## 拟请导师重点确认事项`) directly below the title for advisor sign-off before Phase 2 drafting (in optional bilingual storyboard mode, place them in an HTML comment block below the title).

---

## 6. Outline Quality (`paper/outline.md`)

1. **Default 2–3 Page Decision-Ready Single-Language Overview:**
   - Written in one primary language (Chinese-primary by default, or English-primary when requested), retaining bilingual pairs (`中文（English）`) only for the title, newly proposed concepts, and key domain terms on first mention.
   - Fits a scannable **2–3 page single-spaced budget** with Benchmarks & Results as the core (~40–45%), idiomatic domestic nuclear-engineering prose, and zero Chinese or English AI-slop (see `references/ane_pne_style_policy.md` §3.4).
   - **No bare Table of Contents or empty placeholders:** Every subsection uses full-phrase/sentence arguments rather than 1–2 word topical headings or *"results will be discussed"* lines.
   - **V&V hierarchy & data-readiness transparency:** Benchmarks are ordered by claim importance / V&V hierarchy (never chronological research-diary order), open with a reproducibility capsule (solver approximation, XS library/groups, reference type, CPU hardware/cores), carry explicit status tags (`[已完成]`/`[运行中]`/`[计划中]` or `[Done]`/`[Running]`/`[Planned]`), and state a 1-line expected outcome / falsification criterion on pending `[EXP_TODO]` / `[FIG_TBD]` stubs.
   - **Figure/table specs with takeaways:** Embed only 3–4 core figures; every planned or secondary figure/table carries axes/columns plus a 1-sentence takeaway (never bare IDs). No multi-section metric repetition; upfront advisor decisions; internal self-checks omitted from the advisor-facing view.
2. **Optional Bilingual Mode Parity:** When the user explicitly requests a full bilingual paragraph storyboard, each Chinese paragraph must read like natural domestic nuclear-engineering prose (never word-for-word English calques) and match the English paragraph identically in every number, unit, method name, citation scope, and technical caveat.
