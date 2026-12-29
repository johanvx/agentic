# Reviewer-Focused PR Writing Guide

This guide distills pull-request and code-review norms from OpenMC's [Developer's Guide](https://docs.openmc.org/en/latest/devguide/index.html), Google's [Engineering Practices](https://google.github.io/eng-practices/review/developer/), Apple open-source workflows (Swift and WebKit), and technical writing principles from Michael Alley's *The Craft of Scientific Writing* and George Gopen and Judith Swan's "The Science of Scientific Writing" (*American Scientist*, 1990). Use it to draft or review PR descriptions, never to publish or modify a remote PR.

## Division of labor with `commit-writing`

A healthy workflow separates commit-level history from PR-level synthesis so neither artifact duplicates or crowds out the other:

- **`commit-writing`** owns each atomic commit's local motivation, narrow invariants, and step-by-step design trade-offs for `git show`, `git blame`, and `git bisect`.
- **`pr-writing`** owns the aggregate `base..HEAD` final-state narrative organized by logical theme, written for a reviewer inspecting the combined diff or reading selected commits with `git show`.

Never turn a PR description into a chronological list of branch commits. Reviewers who want commit-level detail inspect Git directly, whereas branch-local SHAs break as soon as the branch is rebased, force-pushed, or squash-merged.

## Adapt the title and scale to the PR

Default to a plain imperative or descriptive PR title without a `type:` prefix. Check `CONTRIBUTING.md`, PR templates, CI title checks, and recent merged PR titles before adding Conventional Commit or component prefixes, and never infer PR title prefixes from `git log` commit subjects because many repositories use Conventional Commits for commits while keeping PR titles plain:

| Repository convention | Title pattern | Examples |
| --- | --- | --- |
| Plain imperative or descriptive (e.g., OpenMC, Google) | `<Action or capability summary>` | `Random ray adjoint mode`, `Fix fission bank normalization for empty batches` |
| Conventional Commits (common on squash-merge repos) | `<type>[optional scope][!]: <imperative summary>` | `feat(cmfd): add 3D coarse-mesh acceleration` |
| Subsystem or component prefix (e.g., Swift) | `[<component>] <summary>` or `<area>: <summary>` | `[mgxs] Flatten scattering matrix storage` |

Keep titles specific enough to distinguish the PR in an open queue without vague labels such as `Cache fixes` or `Phase 1`. Omit redundant H1 headers that repeat the PR title inside the body.

Match body depth to the size and risk of the diff instead of filling a fixed template:

| Scale | Typical diff | Recommended structure |
| --- | --- | --- |
| **Tiny** | Single-purpose bug fix, narrow cleanup, or doc fix | 1–2 concise paragraphs (problem, fix, impact) + `## Testing`; skip extra headings. |
| **Small-to-Medium** | Focused feature, optimization, or multi-file bug fix | 2–4 sentence opening summary + `## Design and Changes` (compact, with usage snippet if user-facing) + `## Testing` + optional `## Validation and Performance` and `## Limitations`. |
| **Large** | New solver, major subsystem, or cross-cutting architecture refactor | 2–4 sentence opening summary + `## Motivation` (including rejected architectural alternatives) + `## Design and Changes` (flat `###` subsections by logical theme) + `## Testing` + `## Validation and Performance` + `## Compatibility and Limitations` + optional `## Reviewing` (subsystem entry points). |

## Cover the review dimensions that matter

Include only sections that carry real evidence for this diff, and never leave empty headings.

### Motivation, architecture, and scope boundaries

Lead the opening paragraph with the problem, its observable or numerical impact, the net change, and any hard cross-PR merge dependency. When a PR bundles a prerequisite refactor or optimization alongside a feature, announce both parts in the opening paragraph so reviewers see the full scope immediately.

For internal refactors or multi-PR capabilities, name the long-range architectural goal and explain why this intermediate slice is clean and safe on its own. Whenever the diff introduces a new concept, data layout, abstraction, or invariant, define it on first mention and explain why it beats the obvious naive alternative. For major additions, proactively answer the two questions maintainers always ask: why this capability belongs in this repository, and how tightly it stays isolated from existing code paths.

### Interfaces, defaults, and compatibility

State exact parameter names, default values, CLI flags, and file-format changes (XML, HDF5, JSON, statepoints) rather than paraphrasing them vaguely. For user-facing capabilities, include one short usage snippet showing the minimal working configuration. Highlight breaking changes, deprecation timelines, migration steps, documentation updates, and justification for any new external dependency.

### Testing, validation, and performance

Keep software verification separate from scientific or benchmark validation so reviewers can judge both coverage and physics accuracy:

- **`Testing` (software suites):** Distinguish unit tests from regression or integration tests, and report what actually ran. Never call golden-output regression tests `snapshot tests` unless the suite genuinely uses a snapshot framework. Use flat `###` subsections (`### New tests`, `### Updated tests`, or per-configuration summaries) instead of verbose build logs.
- **Build-configuration summaries:** Summarize each build configuration in a short plain paragraph followed by a one-item-per-line list of tests or targets, rather than packing multiple parenthetical lists into bold-prefixed bullets. State explicitly which build scripts or templates were not built or run.
- **Reference-output updates:** Whenever a PR modifies expected reference files (such as `results_true.dat`), list every affected test name one per line grouped by root cause, then explain the exact mechanism and numerical delta in plain paragraphs below. Never generalize one test's numerical delta to all updated files.
- **`Validation` (physics, numerical, or benchmark):** State the benchmark problem or analytical solution, quantitative comparison against the reference (including statistical uncertainties when stochastic), and what failure modes the check rules out. Name the exact reference baseline for every numerical delta, because reporting deviations measured against an intermediate branch commit as `base` deltas misstates the merge impact. State clearly what remains unvalidated.
- **`Performance` and memory:** Report measured timings, speedups, or memory footprints with exact problem size, hardware or thread/rank configuration, and baseline comparison. State the scale precondition whenever a speedup range omits small cases, and compare memory strictly like-for-like (peak ΔRSS against peak ΔRSS, or estimated resident memory against estimated resident memory) rather than dividing cross-metric values to claim a savings ratio. State regressions or extra memory costs candidly, and mark unmeasured expectations as expectations.
- **Bulky artifacts:** Move large benchmark tables (dropping constant columns into subheadings) and long standalone reproduction scripts to a trailing `## Appendix` so they do not interrupt the main review flow. Separate performed checks from optional reviewer steps.

### Limitations and reading entry points

Place untested scope, known limitations, resource constraints, and planned follow-up work in a dedicated section before any `## Appendix`. Honest boundaries let reviewers judge whether an MVP slice is ready to merge now.

For large diffs (roughly 500+ changed lines or multi-subsystem changes), add a short `## Reviewing` section that guides whole-diff reading without listing commits:

- **Start here:** Name 2–3 core entry points (the central module, public interface, or primary integration test) in reading order.
- **Mechanical or generated diffs:** Call out pure renames, formatting sweeps, generated schemas, or test fixture files that reviewers can skim last.
- **Reconciled diff breakdowns:** Verify that any categorized file or line-count summary sums to the reported total without dropping build, configuration, or script files, because an unaccounted gap makes reviewers suspect omitted edits.

## Prose craft, references, and snapshot discipline

Apply disciplined engineering prose across every section:

- **General → Specific → Takeaway:** Open the PR body, each `##` section, and each `###` subsection with a full-scope claim, unpack details below, and close with the consequence when synthesis adds value. Inside individual paragraphs, open with scope before details. Use horizontal rules (`---`) sparingly between major sections on long PRs when they aid scanning.
- **Clean lists and bounded nesting:** Use bullet lists (`-`) for 3+ parallel items and numbered lists (`1.`, `2.`) for ordered steps, with one concrete item per line. Explain causes and behavior changes in plain paragraphs below rather than stacking bold-prefixed parenthetical bullet walls or inline semicolon chains. Keep heading depth and list nesting at most three levels deep (prefer 1–2 list levels).
- **Concise sentences and precise cohesion:** Allow at most one brief `(...)` per sentence with no semicolons inside parentheses. Follow Given–New order, pair `this`/`these` with concrete shell nouns (`this fallback`, `these bounds`), and avoid bare `this`, vague `the same ...`, or unanchored `also` across paragraphs. Put core claims in the main clause and match connectors to the actual relation (`because` for verified cause, `to ...` for intent, `although`/`whereas` for trade-offs).
- **Certainty conservation and concrete verbs:** Match claim strength across title, opening summary, validation, and limitations; never upgrade a hedged caveat into an unqualified headline. Replace filler (`This PR`, `basically`, `simply`, `in order to`) and vague verbs (`handle`, `improve`) with concrete verbs and codebase terms. In scientific-computing repositories, avoid borrowing domain terms with established numerical meanings (such as Chinese `收敛` for numerical convergence) to describe code-size reduction or narrowed dependencies.
- In Chinese PRs, keep top-level heading language consistent (`## 设计与改动`, `## 测试`, `## 物理验证`, `## 局限与后续事项`), drop redundant `## 摘要` headings above the opening paragraph, and replace corporate/LLM buzzwords (`收口`, `兜底`, `闭环`, `链路`, `门控`, `治理`, `验证矩阵`, `抓手`, `赋能`, `痛点`) and process-diary wording (`冻结前复核`, `本次合并范围内`, `刻意排除`) with plain verbs and exact scopes.
- **Self-contained references and attribution:** Cross-reference only verified issues or design docs, and never let a bare link replace the explanation. Cite a 12-character SHA and subject only for an already-merged historical commit (such as a regression source). Prefer reference-style links for repeated or long URLs, avoid inline HTML `<br>` in Markdown tables, never forge `Signed-off-by` (DCO), and include AI-assistance disclosure only when requested or mandated by repository policy.
- **Final-state snapshot:** Every draft—initial or post-review—describes the final `base..HEAD` diff as it now stands. Attribute pre-existing limitations and net improvements against the target `base` branch rather than an intermediate branch prototype, because reviewers evaluate the diff against `base`. Remove chronological diary phrasing such as `after fixing X` or `backfilled Y`, temporary rerun notes, and internal execution labels (batch IDs or stage/phase tags). Record post-review changes in a separate short note or review reply.

## Common PR anti-patterns

Avoid these recurring weaknesses seen in both handwritten and agent-drafted scientific PRs:

- **Commit-list narration:** Enumerating branch commits with SHAs instead of synthesizing `base..HEAD` by theme.
- **Buried scope or hidden bundles:** Starting with a long textbook background or hiding a bundled refactor/optimization deep inside the body instead of declaring it in the opening paragraph.
- **Q&A heading sprawl:** Writing conversational FAQ headings (`What is...`, `Why did I...`) with inconsistent `#`/`##` levels.
- **Missing software tests:** Reporting physics plots or checking a template checkbox without stating which automated unit or regression tests were added and executed.
- **Mid-body script dumps:** Pasting 80+ line reproduction scripts or raw multi-case matrices in the middle of `Validation` instead of placing them in a trailing `Appendix`.

## Original exemplars

The two fictional exemplars below demonstrate target density, structure, and voice for small-to-medium and large scientific-computing PRs.

### Exemplar 1: Small-to-medium feature with bundled data-layout optimization

````markdown
Title: Add linear temperature interpolation for multigroup absorption cross sections

Add opt-in linear temperature interpolation for multigroup absorption cross sections and flatten per-material cross-section storage into contiguous arrays. Previously, the solver selected only the nearest temperature table, producing up to 35 pcm reactivity bias across fuel-temperature ramps while spending 28% of source updates chasing nested pointers. Existing inputs remain unchanged because nearest-table lookup stays the default.

## Design and Changes

Contiguous cross-section arrays replace nested per-material maps inside `MaterialTable` so temperature bracketing reads adjacent memory without indirect lookups:

```python
settings.temperature_interpolation = "linear"  # default: "nearest"
```

When a nuclide provides two or more temperature tables, `MaterialTable::eval_absorption()` locates the bounding pair once per cell temperature update and caches the interpolation weight. Nuclide tables with a single temperature set a `single_grid_` flag and return the stored value directly, preventing out-of-bounds reads when users enable linear mode globally.

Storing flattened arrays adds 1.2 MiB per 64-group nuclide compared to the previous sparse map. This memory increase is acceptable because flattening removes per-group pointer indirection during inner-loop scattering and absorption updates.

## Testing

Ran the full local test suite (`ctest --output-on-failure`) in Debug and Release builds with all 142 tests passing.

### New tests
- `test_mgxs_linear_temp_interp` (unit): verifies exact linear weights, endpoint clamping, and single-temperature fallback.
- `test_pincell_doppler_ramp` (regression): checks eigenvalue monotonicity across 600 K, 900 K, and 1200 K.

No existing reference outputs changed because default behavior remains `nearest`.

## Validation and Performance

On an analytical 1-group homogeneous medium with $\Sigma_a(T)$ varying linearly between 600 K and 1200 K, the interpolated absorption rate at 900 K matches the exact value to machine precision ($< 10^{-14}$ relative error). On a 3D 64-group LWR pincell at 900 K (interpolated between 600 K and 1200 K tables) compared against a direct 900 K reference library, $k_\text{eff}$ agrees within $11 \pm 4$ pcm, down from $34 \pm 4$ pcm under nearest-table lookup.

On a 64-group 3D assembly benchmark with 4.8M flat source regions on a dual-socket 64-core Xeon 8468, total wall-clock time drops by 18.8% from 184.2 s to 149.6 s. Source-update time accounts for most of that reduction, falling 2.7x from 52.1 s to 19.4 s.

## Limitations

- Temperatures outside the tabulated range clamp to the nearest boundary table and emit a single warning rather than extrapolating.
- Cubic-spline interpolation and scattering-matrix temperature interpolation are deferred to follow-up work.
````

### Exemplar 2: Large new solver capability

````markdown
Title: Add 3D ray-traced CMFD acceleration solver

Introduce an opt-in 3D Coarse-Mesh Finite Difference (CMFD) acceleration solver for multigroup eigenvalue sweeps. Unaccelerated power iteration on high-dominance-ratio cores requires 300–500 inactive batches to converge the fission source; CMFD couples a coarse-mesh diffusion solve to each transport outer iteration to reduce inactive batches while keeping all existing unaccelerated transport paths unchanged.

## Motivation

High-dominance-ratio LWR models converge slowly under pure power iteration because global fission-source modes decay weakly per transport sweep. Integrating CMFD directly into the existing transport loop avoids serializing cell fluxes and surface currents to an external diffusion code between iterations.

An external PETSc dependency was rejected for this initial slice to keep the build lightweight and self-contained; the coarse system uses a dedicated Red-Black Gauss-Seidel solver sized for typical reactor coarse meshes ($< 10^5$ cells).

## Design and Changes

### Coarse-mesh balance and solver isolation

All CMFD state and linear-algebra routines live under `src/cmfd/` and execute only when `settings.cmfd.enabled` is true. During each transport sweep, ray crossings accumulate net coarse-mesh surface currents into `CmfdMesh` via a single guarded hook in `TransportSweep::cross_surface()`.

After each outer iteration, `CmfdSolver::compute_coupling()` forms the nonlinear correction factor $\hat{D}$ that preserves transport-consistent net currents across every coarse face. To prevent negative fluxes when a coarse cell contains optically thin void regions, $\hat{D}$ is damped using the standard Larsen-Morel limiter whenever $|\hat{D}| > \tilde{D}$; removing or relaxing this limiter can cause coarse-matrix divergence on voided reflector cells.

### Configuration and compatibility

Enable CMFD through a new optional settings block without modifying existing input schemas:

```python
settings.cmfd.enabled = True
settings.cmfd.mesh_shape = (17, 17, 20)
settings.cmfd.damping_factor = 0.7  # default: 1.0
```

Existing input decks that omit `settings.cmfd` execute the original unaccelerated code path with bit-identical results. User documentation has been added under `docs/usersguide/cmfd.rst`.

## Testing

Ran the unit and regression suites locally under GCC 13 with OpenMP enabled (`pytest tests/unit_tests tests/regression_tests/cmfd`).

### New tests
- `test_cmfd_current_conservation` (unit): verifies surface-current tallies match analytical divergence on a 2x2x2 cube.
- `test_cmfd_dhat_limiter` (unit): checks $\hat{D}$ clamping under optically thin void cells.
- `test_c5g7_2d_cmfd` (regression): verifies accelerated eigenvalue and pin-power tallies against reference tolerances.

### Updated tests
- `test_settings_xml_roundtrip`: extended to cover default and custom `cmfd` XML blocks. No existing reference outputs changed.

## Validation and Performance

On the 3D C5G7 benchmark (7 groups, 1.2M fine regions, 16 OpenMP threads on an AMD EPYC 9354), CMFD matches the unaccelerated transport eigenvalue within statistical uncertainty while reducing inactive batches from 250 to 40:

| Configuration | $k_\text{eff}$ | Inactive batches | Total wall time | Peak RSS |
| --- | --- | --- | --- | --- |
| Unaccelerated baseline | $1.14308 \pm 0.00014$ | 250 | 412.5 s | 3.1 GiB |
| CMFD enabled (damping 0.7) | $1.14315 \pm 0.00011$ | 40 | 128.4 s | 3.4 GiB |

Pin-power maximum relative difference across all fuel pins is 0.14% (within $2\sigma$ statistical noise).

## Limitations and Follow-up

- Supports structured Cartesian coarse meshes only; unstructured and cylindrical coarse grids are deferred.
- Parallelism is limited to OpenMP shared memory; MPI domain-decomposed coarse solves are planned for a subsequent PR.
- CMFD coarse fluxes are not yet written to statepoint files, so restarting an accelerated run recomputes $\hat{D}$ from the first resumed batch.

## Reviewing

- **Start here:** Read `include/cmfd/cmfd_solver.h` for data ownership and public entry points, then `src/cmfd/cmfd_solver.cpp` for coupling-factor formation, and finally the sweep hook in `src/transport_sweep.cpp`.
- **Mechanical files:** `schemas/settings.rng` and `docs/api/settings.rst` contain generated schema and API reference updates.
````

## Revision checklist

- Do the title and opening 2–4 sentences match the repository's title style and declare the full net scope (including any bundled refactor), impact, and hard cross-PR dependencies at the same certainty level as the body?
- Is the body organized by logical theme across `base..HEAD` rather than enumerating branch commits, with 12-character SHAs used only for already-merged historical commits?
- Does the structure scale cleanly to PR size (Tiny / Small-to-Medium / Large) with no empty headings or redundant H1 title?
- Is every new concept, data structure, invariant, parameter default, and non-obvious trade-off defined clearly on first mention?
- Are software suites titled `Testing` (distinguishing unit from regression/integration tests, avoiding `snapshot test` misnomers, and listing every updated reference-output test by cause)?
- Do physics checks sit under `Validation` with exact `base`-branch references, and do `Performance` or memory claims pair like-for-like metrics with workload, configuration, and scale preconditions?
- Are untested scope, compatibility impacts, and known limitations placed before any trailing `Appendix`, with bulky matrices and long reproduction scripts moved into the appendix?
- Does the draft read as a clean final-state snapshot with General → Specific → Takeaway flow, consistent heading language (no redundant `## 摘要`/`## Summary`), flat item lists separated from explanatory paragraphs, no parenthetical overload, no English/Chinese corporate buzzwords or development-diary artifacts, reconciled file-count totals, and no unauthorized `Signed-off-by` or AI tags?
- For non-trivial diffs, does the response include a brief companion **author check** outside the copyable body?
