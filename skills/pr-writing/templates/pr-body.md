<!-- Optional starting point when the repository has no PR/MR template.
     Remove placeholders, comments, and any section that does not help reviewers.
     Provide the PR title separately; do not paste it into the body by default. -->

## Problem

<What prompted this change? State the observable, numerical, or maintenance impact—and the long-range goal if this is a preparatory refactor.>

## Approach

<Explain the core design or behavior change in General -> Specific -> Takeaway order across sections and subsections (General -> Specific inside individual paragraphs, closing with a takeaway when it adds synthesis).
- Define any new concept, abstraction, invariant, or non-obvious mechanism on first mention and explain why it is safe or necessary.
- Keep item lists crisp (one item per line) and explain causes or behavior changes in plain paragraphs below rather than semicolon chains or bold-prefixed bullet walls.>

## Testing

<!-- Use `## Validation` only when reporting physics, numerical, or benchmark validation rather than software test suites.
     For multi-part test reports, prefer flat `###` subsections such as `### New tests`, `### Updated tests`, and per-configuration results (concise summary + direct output or screenshots).
     When reference outputs change (e.g., `results_true.dat`), list every affected test name grouped by cause and explain the reason in plain paragraphs below. -->

<Summary of tests actually run (unit tests and regression/integration tests) and observed outcomes. If none ran, say so.>

<!-- Add only if relevant:
## Limitations, compatibility, and untested scope
<Untested/unrun scope, resource limits, known limitations, intentional follow-ups, rejected alternatives, breaking changes, migration notes, or new dependencies. Place before any appendix.>

## How to test
<Optional steps a reviewer can perform; keep separate from checks already run.>

## Reviewing
- **Start here:** <Core commit, entry point, or test to read first.>
- **Skippable / mechanical:** <Omit if none; e.g., pure moves, deletions, or formatter-only commits.>

1. **<Plain-language intent (note if core or depends on an earlier step)>**
   `<12-char-sha>` — <commit subject>
2. **<Next step intent (depends on 1)>**
   `<12-char-sha>` — <commit subject>

## Related issues
<Verified issue/bug references only; do not invent links.>

## Appendix
<Optional trailing tables for large multi-case test/benchmark matrices; drop constant and irrelevant columns.>
-->
