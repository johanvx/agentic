<!-- Fallback structure when the repository has no PR/MR template.
     Remove comments, placeholders, and any section that does not add value.
     For tiny PRs, drop headings other than `## Testing`.
     Provide the PR title separately; do not repeat it as an H1 inside the body. -->

<2–4 sentence opening summary: motivating problem and impact, core net change across base..HEAD (including any bundled refactor), user-facing effect, and any hard cross-PR merge dependency.>

<!-- Optional on small PRs when the opening summary already covers motivation:
## Motivation

<Why this change is needed, long-range architectural goal if preparatory, and any major rejected architectural alternatives.>
-->

## Design and Changes

<!-- For large PRs, split into flat `###` subsections by logical theme rather than by file or commit order.
     Define new concepts, data structures, and invariants on first mention; include a short usage snippet and exact defaults for user-facing changes. -->

<Core design, behavior changes, and key trade-offs in General -> Specific -> Takeaway order. Separate clean item lists from explanatory paragraphs.>

## Testing

<!-- Report automated software suites here (distinguishing unit tests from regression or integration tests).
     If expected reference outputs changed (e.g., `results_true.dat`), list every affected test name grouped by cause and explain the mechanism and delta in plain paragraphs below. -->

<Tests actually run and observed outcomes. If none ran, state that explicitly.>

<!-- Add only the optional sections relevant to this diff:

## Validation and Performance

<Physics, numerical, or benchmark validation with quantitative comparisons against an explicit target-base reference, plus measured runtime or memory numbers using like-for-like metrics, scale preconditions, workload, and hardware/config.>

## Compatibility and Limitations

<Breaking changes, deprecations, API/CLI/file-format changes, migration notes, new dependencies, untested scope, known limitations, and planned follow-ups. Place before any Appendix.>

## How to test

<Optional manual verification steps for reviewers, kept separate from checks already run.>

## Reviewing

- **Start here:** <2–3 core subsystem files, public interfaces, or primary tests to read first.>
- **Mechanical / generated diffs:** <Omit if none; e.g., pure renames, formatting sweeps, or generated schemas.>

## Related Issues

<Verified issue or bug references only; never invent links.>

## Appendix

<Bulky multi-case benchmark tables (with constant columns lifted into subheadings) or long standalone reproduction scripts.>
-->
