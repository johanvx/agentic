---
name: pr-writing
description: Draft or review a pull/merge request title and description from actual branch changes. Use when asked for a PR/MR description, reviewer-facing explanation, or help filling a repository PR template; explain the problem and impact before the solution. Never publish or update a PR.
---

# PR Writing

Draft a self-contained explanation that helps a reviewer decide whether the change solves a worthwhile problem and whether the implementation matches its intent. Read the [reviewer-focused writing guide](references/pr-writing-guide.md) for structure, sizing, and review criteria, and use the [minimal body template](templates/pr-body.md) only when the repository lacks a suitable template.

## Boundaries

**Draft in chat by default.** Do not create or update a PR/MR, push a branch, or invoke `gh pr create/edit`, `glab mr create/update`, or platform APIs, even if the user asks. Offer a draft for the user to review and publish themselves, and write a file only when explicitly requested. These are behavioral instructions, not a technical security boundary on other tools.

## Establish the proposed PR scope

Inspect repository instructions (`CONTRIBUTING.md`, style/review guides, and PR/MR templates) before imposing a format. Use local Git state without fetching or contacting a remote host by default:

1. **Verify the target base branch.** Check the current branch, status, and branch layout with `git branch -a`. Never assume `main` is the target: projects may integrate into `develop` (such as OpenMC) or a `release/*` branch (such as Swift). Ask if the intended base is unclear.
2. **Inspect committed changes from the merge base.** Find the merge base of the chosen base ref and `HEAD`, then inspect the diff, stat, and commit list from that merge base to `HEAD`. Comparing two branch tips directly can include unrelated commits from an advanced base. If no `HEAD` or merge base exists, ask for the intended scope instead of pretending a diff exists.
3. **Inspect uncommitted work separately.** Check staged, unstaged, and untracked files separately because a PR from `HEAD` excludes them. Warn if they appear relevant, and fold them into a *prospective* draft only when the user explicitly requests it, labeled clearly. Inspect large or generated diffs just enough to establish intent without dumping secrets.

Handle reviews, scope warnings, and missing context explicitly:

- **Reviewing an existing description:** Prioritize structural, factual, and certainty-alignment issues over minor wording, provide a concise Before → After rewrite when helpful, and state when factual claims cannot be checked against a diff.
- **Unrelated work or oversized scope:** Suggest splitting preparatory refactors, file moves, and formatting sweeps into an earlier PR, keeping bug fixes apart from features so each PR builds and passes tests alone. If it cannot be split yet, describe every part honestly.
- **Noisy commit history:** Flag `WIP`, `fixup`, `Address review comments`, or stray merge commits on repositories expecting clean history, without rewriting branches unasked.
- **Ask instead of guessing:** Ask 1–3 focused questions whenever the diff cannot explain:
  - the motivating problem or architectural rationale;
  - non-obvious rejected alternatives or cross-PR merge dependencies;
  - why distinct scopes are bundled or whether an incidental fix stems from the primary change;
  - whether reported numbers represent formal acceptance criteria.
- **Skip redundant UI metadata:** Omit raw base-branch SHAs or other fields the PR UI already displays unless needed for non-obvious ancestry.

## Write for a reviewer

### Layer the message and explain new mechanisms

Reviewers read in layers: many see only the title in the queue, and most read only the first paragraph before deciding how deeply to review.

- **Title and opening paragraph:** State **what** changes in the title, and **why** it is needed plus the core change in the first paragraph.
- **Problem before solution:** Lead with the motivating problem and observable impact. For an internal refactor, state the maintenance problem, the **long-range architectural goal**, and why this intermediate state is safe alone.
- **New concepts and complex mechanisms:** Whenever the diff introduces a new concept, abstraction, invariant, or complex/"clever" mechanism, define it on first mention. Explain how it works, why it is safe or necessary over a naive approach, and what subtle invariant reviewers or maintainers must preserve.
- **Concrete intent, not a file tour:** State exact parameter names, defaults, and before/after behavior directly. Focus on consequential decisions, non-obvious rejected alternatives, and known limitations rather than a file-by-file inventory or copied commit logs.

### Keep references self-contained and guide reading

- **Self-contained references:** Cross-reference verified issues, bugs, or design docs only when provided or confirmed, and never let a bare link replace the explanation. Cite specific commits by at least a 12-character SHA and subject.
- **Commit list vs. logical themes:** Use a Linux kernel cover-letter commit list **only** for a sequential patch series meant to be reviewed commit-by-commit. Lead with where to start reading and any mechanical/skippable commits, then list commits in a numbered two-line format: a **bold** one-line intent (with dependencies) on line 1, and indented `` `<12-char-sha>` — <subject> `` on line 2. For parallel additions, iterative fixups, or squash-merged PRs, skip the commit list and group changes by **logical theme**, separating primary changes from incidental fixes.
- **Large single-commit PRs:** Still state where to start reading and call out any mechanical diff upfront.

### Cover only relevant review dimensions

Include only the dimensions relevant to the diff, and never add empty headings:

- **Testing (or Validation when benchmarking):** Name the section `Testing` when reporting software test suites—distinguishing unit tests from regression or integration tests—and reserve `Validation` for physics, numerical, or benchmark validation. Never call golden-output regression tests `snapshot tests` unless they genuinely use a snapshot framework. Prefer flat `###` subsections (such as new tests, updated tests, and per-configuration results) with concise summaries or direct output and screenshots rather than verbose build recaps. Whenever a PR updates expected reference outputs (such as `results_true.dat`), list every affected test name one per line grouped by commit or cause, then explain the exact reason and any numerical delta in plain paragraphs without generalizing a subset delta to all updated files. Move bulky benchmark matrices to a trailing appendix, lifting constant columns into subheadings. Separate performed checks from optional reviewer steps, and never fabricate outputs or root causes.
- **Performance and memory:** Back claimed gains with measured numbers, workload, and baseline. Report memory usage, allocations, leak checks, or regressions honestly, and label unmeasured expectations as expectations.
- **Compatibility, dependencies, and untested scope:** Put hard cross-PR merge dependencies upfront in the opening section. Call out breaking changes, deprecations, public API, CLI, or file-format changes, migration notes, documentation updates, and justification for new external dependencies. Place untested scope, resource-blocked cases, known limitations, and intentional follow-ups in their own section **before** any appendix.

### Writing, structure, and snapshot discipline

Follow these habits throughout the PR body:

- **General → Specific → Takeaway:** Apply this structure across the whole PR body, each `##` section, and each `###` subsection by opening with scope or claim, unpacking details below, and closing with the consequence or takeaway. Within individual paragraphs, always lead with scope or claim before details (General → Specific), and add a closing takeaway only when it adds real synthesis rather than repeating the opener. Use horizontal rules (`---`, surrounded by blank lines) between top-level sections in long PRs when they aid visual scanning.
- **Separate lists from explanatory prose:** Keep lists crisp with one concrete item per line (such as test names or files), and explain root causes or behavior changes in plain paragraphs below instead of stacking bold-prefixed parenthetical bullet walls.
- **Lists for parallel or sequential items:** Use bullet lists (`-`) for 3+ parallel items and numbered lists (`1.`, `2.`) for sequential steps. Never cram parallel or ordered items into one long inline semicolon-separated paragraph.
- **No parenthetical overload:** Use at most one brief `(...)` per sentence for a short symbol, unit, or acronym. Never pack multiple parenthetical explanations into one sentence, paragraph, or bullet.
- **Given–New and reference boundaries:** Place familiar context before new information, pair `this`/`these` with concrete shell nouns (`this fallback`, `this regression`), and avoid bare `this`, vague `the same ...`, or unanchored `also` across paragraphs or headings.
- **Main-clause focus and precise connectors:** Put core claims or root causes in the main clause rather than burying them in `which` clauses or choppy stacks of short sentences. Match connectors to the actual relation: `because` for verified root cause, `to ...` for design purpose, `although`/`whereas` for trade-offs, and partial attribution for multi-factor effects.
- **Certainty conservation across layers:** Never upgrade hedged validation findings, unmeasured expectations, or limitations into unqualified claims in the title or opening paragraph.
- **Final-state snapshot, not a diary:** Treat every draft—initial or post-review, especially on squash-merge repos—as a snapshot of the **final diff as it now is**. Remove chronological phrasing ("after fixing X", "backfilled Y") and internal execution artifacts such as ad-hoc batch IDs, stage/phase labels, or temporary rerun notes. Put post-review deltas in a short separate note or review comment.
- **Portable formatting and attribution:** Match the repository's title convention, separate the title from the body unless a template requires a heading, keep heading depth and list nesting at most three levels deep, prefer portable Markdown over GFM-only gimmicks, and use reference-style links for repeated or long URLs. Never forge a human's `Signed-off-by` (DCO) certification, and add AI-assistance disclosure only when requested or when surfacing a repository rule for the user to decide.

## Deliver the draft

- Show the suggested title and body distinctly in chat, followed by a brief note naming the target base branch, whether the draft covers only committed changes, and any scope or commit-history warnings.
- For non-trivial PRs—especially large or agent-assisted diffs—add a short **author check** outside the copyable PR body: 2–3 pointed questions probing core behavior changes, edge cases, or implicit trade-offs so the author verifies every claim before publishing. When pairing in `tandem`, invite a 2–3 sentence author summary against the diff.
- If no tests ran, state that explicitly rather than inventing sample output.
- If the user requests a file, write **the body** to the requested path or an unused project-local `tmp/` path, report the path, and present the title separately. Confirm before overwriting any existing draft, and never publish or edit a remote PR.
