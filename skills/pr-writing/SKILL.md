---
name: pr-writing
description: Draft or review a pull/merge request title and description from actual branch changes. Use when asked for a PR/MR description, reviewer-facing explanation, or help filling a repository PR template; explain the problem and impact before the solution. Never publish or update a PR.
---

# PR Writing

Draft a self-contained explanation that helps a reviewer decide whether the change solves a worthwhile problem and whether the implementation matches its intent. Read the [reviewer-focused writing guide](references/pr-writing-guide.md) for the reasoning behind the structure, sizing, and review criteria; use the [minimal body template](templates/pr-body.md) only when the repository has no suitable template.

## Boundaries

**Draft in chat by default.** Do not create or update a PR/MR, push a branch, or use `gh pr create/edit`, `glab mr create/update`, or platform APIs, even if the user asks. Instead, offer a draft for the user to review and publish themselves. Do not write a file unless the user explicitly requests one. These are behavioral instructions, not a technical security boundary on the agent's other tools.

## Establish the proposed PR scope

Determine the intended target branch and what changes the PR will actually contain. Inspect repository instructions (`CONTRIBUTING.md`, style/review guides, and PR/MR templates) before imposing a format. Use local Git information without fetching or contacting a host by default:

1. Identify the current branch, status, and local/remote branch layout (`git branch -a`). Never blindly assume `main` is the target: projects may integrate into `develop` (e.g., OpenMC, where `master` is the stable release branch) or into a `release/*` branch for release fixes (e.g., Swift). If the intended target base is unclear, ask rather than guessing.
2. For committed changes, find the merge base of the chosen base ref and `HEAD`; inspect the diff and stat **from that merge base to `HEAD`**, along with the commit list. Comparing two branch tips directly can accidentally include unrelated changes from an advanced base branch. If there is no `HEAD` or merge base, ask for the intended scope or user-supplied context instead of pretending a PR diff exists.
3. Inspect staged, unstaged, and untracked changes separately. A PR based on `HEAD` does not yet include them. Warn if they seem relevant; only fold them into a *prospective* draft when the user explicitly wants that, and label the draft accordingly. For large or generated diffs, inspect enough to establish intent without dumping sensitive data.

For an existing description review, the user may provide the text without a repository; improve its clarity, but state when factual claims cannot be checked against changes. Flag two scope problems in your note (without rewriting branches unasked):
- **Unrelated work or oversized scope:** Suggest splitting preparatory refactors, file moves, and formatting/style sweeps into an earlier PR, keeping bug fixes apart from features, and leaving each PR buildable and tested on its own. If it cannot be split yet, describe all pieces honestly.
- **Noisy commit history:** When the branch contains `WIP`, `fixup`, or `Address review comments` commits (or stray merge commits) on a repository that expects clean history, flag that for the author before submission.

When the diff cannot explain cross-PR merge dependencies, why distinct scopes are bundled, whether an incidental fix stems from the primary change, or whether numbers are formal acceptance criteria, ask 1–3 focused questions rather than guessing. Omit metadata the PR UI already displays (such as raw base-branch SHAs) unless needed for non-obvious ancestry.

## Write for a reviewer

Reviewers read in layers—many see only the title in the PR queue, and most read the first paragraph before deciding how deeply to review—so those two must carry the point: the title says **what** changes, and the first paragraph states **why** it is needed and the core change. Start with the motivating problem and observable impact; for an internal refactor, name the maintenance problem, the **long-range architectural goal**, and why this intermediate state is safe alone. Then explain the new behavior or design in plain English so reviewers can verify the diff against your intent. State concrete parameter names, defaults, and before/after values directly rather than vague summaries. Focus on consequential decisions, non-obvious rejected alternatives, and known limitations or shortcomings—not a file-by-file tour or copied commit logs.

Keep the body self-contained: cross-reference verified issues, bugs, or design docs only when provided or confirmed, and never let a bare link replace the explanation. Refer to a specific commit by at least its 12-character short ID **and** subject. Use a Linux kernel cover-letter commit list **only** when commits form a sequential patch series meant to be reviewed commit-by-commit: lead with where to start reading and any mechanical/skippable commits (whole-file deletions, pure moves, or automated formatting), then list commits in a numbered two-line format—a **bold** one-line intent (with dependencies) on the first line and indented `` `<12-char-sha>` — <subject> `` on the second. For parallel additions, iterative fixups, or squash-merged PRs, skip the commit list and group changes by **logical theme** (separating primary changes from incidental maintenance fixes). For a large single-commit PR, still state where to start reading and call out any mechanical diff upfront.

Address only the review dimensions relevant to the diff—never add empty headings:
- **Validation:** State checks actually run (unit/regression tests, build configurations, linters, sanitizers/memory checks, or physics/numerical verification) with observed results. Layer large multi-case results: lead with a concise summary (coverage, pass/fail, deviation bounds) and explain **only** anomalies or behavior changes; move bulky matrices to a trailing appendix (or an existing commit/artifact), removing table-wide constant columns (lift them into subheadings) and irrelevant metrics (e.g., omit wall-clock timings on a correctness-only PR). Distinguish performed checks from optional reviewer verification steps. Never fabricate tests, outputs, benchmarks, root causes, issue links, or affected users.
- **Performance & memory:** Support claimed gains with measured numbers, workload, and baseline; call out memory usage, allocations, leak checks, or regressions honestly. Report unmeasured expectations as expectations.
- **Compatibility, dependencies, & untested scope:** Put hard cross-PR merge dependencies upfront in the opening section. Call out breaking changes, deprecations, public API / CLI / file-format (e.g., XML, HDF5, schema) changes, migration notes, documentation updates, and justification for any new external dependency. Put untested/unrun scope, resource-blocked cases, known limitations, and intentional follow-ups in their own section **before** any appendix—never buried at the end of validation notes.

Write plainly: one idea per paragraph, familiar context before new information, concrete verbs, and consistent terms matching the codebase; keep nested lists at most three levels deep and avoid packing multiple parenthetical explanations into one long bullet. The [guide](references/pr-writing-guide.md) has the details and a revision checklist.

Treat **every** draft—initial submission or post-review update (especially on squash-merge repositories)—as a snapshot of the **final diff as it now is**, not a chronological development diary (avoid "after fixing X" or "backfilled Y" phrasing, and strip internal execution artifacts such as ad-hoc test batch IDs, internal stage/phase labels, or temporary rerun/pause notes). On post-review updates, put what changed since the last review in a short, separate note or review comment (like Linux kernel changelog notes below `---`).

Choose a concise title matching the repository's convention (imperative where appropriate), separate from the body unless the template requires a heading. Prefer portable Markdown across GitHub, GitLab, and Bitbucket; avoid GFM-only alerts or collapsible blocks unless supported and useful, and use reference-style links (`[display name]` defined at the bottom) for repeated or long external URLs. No fixed line-count target, redundant per-file table, or empty sections. **Never forge a human's `Signed-off-by` (DCO) certification.** Add AI-assistance disclosure only when explicitly requested; if repository rules require one, surface that requirement for the user to decide.

## Deliver the draft

In chat, show the suggested title and body distinctly, with a brief note naming the target base branch, whether the draft covers only committed changes, and any scope or commit-history warnings. If no tests ran, state that explicitly rather than inventing sample output. If a file is requested, write **the body** to the requested path or an unused project-local `tmp/` path, tell the user where it is, and present the title separately. Check before overwriting any existing draft. Never publish or edit a remote PR on the user's behalf.
