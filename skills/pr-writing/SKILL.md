---
name: pr-writing
description: Draft or review a pull/merge request title and description from actual branch changes. Use when asked for a PR/MR description, reviewer-facing explanation, or help filling a repository PR template; explain motivation and net changes from base..HEAD by logical theme. Never publish or update a PR.
---

# PR Writing

Draft a self-contained explanation of the net `base..HEAD` diff so a reviewer can judge whether the change solves a worthwhile problem and whether the implementation matches its intent. `pr-writing` owns the global final-state narrative organized by logical theme for whole-diff review or commit-by-commit `git show` inspection; per-commit local motivation and narrow invariants belong in `commit-writing`.

Read the [reviewer-focused writing guide](references/pr-writing-guide.md) when choosing a title convention, scaling structure to PR size, checking review dimensions, or consulting exemplars. Use the [fallback body template](templates/pr-body.md) only when the repository lacks a suitable PR/MR template.

## Boundaries

**Draft in chat by default.** Never create or update a PR/MR, push a branch, or invoke `gh pr create/edit`, `glab mr create/update`, or platform APIs, even if the user asks. Return a draft for the user to review and publish themselves, and write a file only when explicitly requested. These are behavioral instructions, not a technical security boundary on other tools.

## Inspect the actual branch scope

Check repository instructions (`CONTRIBUTING.md`, review guides, PR/MR templates, and recent merged PR titles) before choosing a format. Use local Git state without fetching or contacting a remote host by default:

1. **Verify the target base branch.** Check the current branch, status, and branch layout with `git branch -a`. Never assume `main` is the target because repositories often integrate into `develop` (such as OpenMC) or a `release/*` branch. Ask when the intended base is unclear.
2. **Inspect committed changes from the merge base.** Find the merge base of the target base ref and `HEAD`, then inspect the diff, diff stat, and commit messages across `merge-base..HEAD` to understand the net change. Comparing two branch tips directly can include unrelated commits from an advanced base. If no `HEAD` or merge base exists, ask for the intended scope instead of pretending a diff exists.
3. **Inspect uncommitted work separately.** Check staged, unstaged, and untracked files separately because a PR from `HEAD` excludes them. Warn if uncommitted edits appear relevant, and fold them into a clearly labeled *prospective* draft only when explicitly requested. Inspect large or generated diffs just enough to verify intent without exposing secrets.

Handle reviews, scope risks, and missing context explicitly:

- **Reviewing an existing description:** Prioritize structural, factual, and certainty-alignment issues over minor wording. Provide concise Before → After rewrites when helpful, and state plainly when claims cannot be checked against a diff.
- **Oversized or bundled scope:** Suggest splitting preparatory refactors, file moves, formatting sweeps, or unrelated fixes into separate PRs so each PR builds and passes tests alone. When bundled changes remain in one PR, state every major part honestly in the opening paragraph and separate primary changes from preparatory or incidental work.
- **Noisy commit history:** Flag `WIP`, `fixup`, `Address review comments`, or stray merge commits on repositories expecting clean history, without rewriting branches unasked.
- **Ask instead of guessing:** Ask 1–3 focused questions whenever the diff cannot establish:
  - the motivating problem or architectural rationale;
  - non-obvious rejected alternatives or hard cross-PR merge dependencies;
  - why distinct scopes are bundled or whether an incidental fix stems from the primary change;
  - whether reported numbers represent formal acceptance criteria.

## Core drafting contract

Apply these rules across every PR draft, consulting the [writing guide](references/pr-writing-guide.md) for sizing tables, review-dimension details, and exemplars:

- **Match repository title style and layer the opening.** Default to a plain imperative or descriptive PR title without a `type:` prefix, and never infer a Conventional Commit PR title from `git log` commit subjects. Use Conventional Commit `type:` or component prefixes only when `CONTRIBUTING.md`, a PR template, CI title checks, recent merged PR titles, or explicit user instructions call for them. Open the body with a 2–4 sentence summary stating the motivating problem, the net change, user-facing impact, and any hard cross-PR merge dependency.
- **Organize by logical theme, never by commit list.** Synthesize `base..HEAD` into coherent design and behavior themes rather than enumerating the branch's commits in order. Branch commit SHAs become stale after rebase, force-push, or squash-merge, and commit-by-commit recaps obscure the overall architecture. Cite a 12-character SHA and subject only when referencing an already-merged historical commit such as a regression source.
- **Scale structure to PR size.** Keep tiny fixes to 1–2 concise paragraphs plus `Testing` without forced headings, use compact thematic sections for small-to-medium changes, and use structured subsections for large features or architectural shifts. For large diffs, add brief reading entry points by subsystem, core interface, or test and call out mechanical or generated files upfront.
- **Explain new mechanisms and concrete behavior.** Define every new concept, data structure, abstraction, or invariant on first mention, and explain why it is safe or preferred over a naive alternative. State exact parameter names, defaults, and before/after behavior rather than touring modified files.
- **Separate software testing from scientific validation.** Name software test suites `Testing` (distinguishing unit tests from regression or integration tests, and never calling golden-output regression tests `snapshot tests`), and reserve `Validation` for physics, numerical, or benchmark validation. When reference outputs change (such as `results_true.dat`), list every affected test name one per line grouped by cause, then explain the exact mechanism and numerical delta in plain paragraphs without generalizing a subset delta to all updated files.
- **Keep comparisons like-for-like and anchored to `base`.** Back performance or memory claims with workload, configuration, scale preconditions, and like-for-like metrics (such as peak ΔRSS against peak ΔRSS), and label unmeasured expectations honestly. Reconcile any categorized file-count breakdown with the total diff, and attribute every net change or numerical delta against the actual target `base` branch rather than intermediate branch prototypes.
- **Place boundaries before appendices.** Call out breaking changes, deprecations, public API or file-format shifts, documentation updates, and new external dependencies whenever relevant. Place untested scope, known limitations, and intentional follow-ups in their own section before any trailing `Appendix` holding bulky benchmark matrices or reproduction scripts.
- **Write a clean final-state snapshot.** Apply General → Specific → Takeaway across the PR and its sections, match heading language to the PR body language (in Chinese PRs, use `## 设计与改动`, `## 测试`, `## 物理验证`, and `## 局限与后续事项` rather than mixing `## Testing`), omit redundant `## 摘要` or `## Summary` H2 headings above the opening paragraph, separate crisp item lists from explanatory paragraphs, keep at most one brief `(...)` per sentence, pair `this`/`these` with concrete shell nouns, and conserve certainty from title to limitations. Strip development-diary phrasing (including Chinese phrases like `冻结前复核` and `本次合并范围内`), corporate/LLM buzzwords (`收口`, `兜底`, `闭环`, `链路`, `门控`, `治理`, `验证矩阵`, `刻意排除`), stale pre-review history, internal batch or phase IDs, and redundant PR-UI metadata such as raw base-branch SHAs. Never forge a human's `Signed-off-by` certification, and add AI-assistance disclosure only when requested or when surfacing a repository rule for the user to decide.

## Deliver the draft

- Present the suggested title and body distinctly in chat, followed by a brief note naming the target base branch, whether the draft covers only committed changes, and any scope or commit-history warnings.
- For non-trivial PRs—especially large or agent-assisted diffs—add a short **author check** outside the copyable PR body with 2–3 pointed questions probing core behavior changes, edge cases, or implicit trade-offs so the author verifies every claim before publishing. When pairing in `tandem`, invite a 2–3 sentence author summary against the diff.
- If no tests ran, state that explicitly instead of inventing sample output.
- When the user explicitly requests a file, write **the body** to the requested path or an unused project-local `tmp/` path, report the path, and present the title separately. Confirm before overwriting an existing draft, and never publish or edit a remote PR.
