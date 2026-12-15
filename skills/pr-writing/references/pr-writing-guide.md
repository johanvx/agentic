# Explain a change for reviewers

These principles synthesize pull-request and code-review standards from:
- Linux kernel documentation: [Submitting patches](https://docs.kernel.org/process/submitting-patches.html) (describing changes, separating changes, cover letters, `---` version changelogs) and [AI coding assistants](https://docs.kernel.org/process/coding-assistants.html);
- Google's [Engineering Practices](https://google.github.io/eng-practices/review/developer/) (*Writing good CL descriptions* and *Small CLs*);
- Apple open-source guidelines (Swift and WebKit: clean history, target-branch discipline, issue tracking, test expectations);
- OpenMC's [Developer's Guide](https://docs.openmc.org/en/latest/devguide/index.html) (`develop` integration workflow and code review criteria: purpose, tests, memory/performance, style, documentation, dependencies, deprecation);
- [microsoft/apm's PR-description guidance](https://github.com/microsoft/apm/tree/fef942a2b0125c540b97d4b16fbe3d564fceef86/.agents/skills/pr-description-skill), and technical writing practice (Michael Alley's *The Craft of Scientific Writing*; George Gopen and Judith Swan's "The Science of Scientific Writing", *American Scientist*, 1990).

This is guidance for writing a **draft**, not permission to submit anything.

## Start with a problem, not a tour of the diff

Explain what prompted the work, under what circumstances it matters, and who or what is affected. A crash, a reproducible regression, wrong numerical output, an operational limitation, or a maintenance bottleneck can all motivate a change. Give a reviewer enough context to judge the need without opening an issue tracker first. For a refactoring PR, name the **long-range architectural goal** this step serves and explain why the intermediate state is clean and safe on its own. If the user hasn't supplied the cause or impact, ask about the important gap; don't infer a dramatic failure from a mechanical diff.

Once the problem is clear, describe the intended behavior and approach in plain English. State consequential technical details when they let reviewers check whether the code matches the intent. Avoid vague claims ("improve reliability") and file-by-file inventories that merely repeat the patch. A title can use imperative mood matching the repository's convention; the body should read clearly and naturally.

## Lead with the point, then layer the detail

Reviewers read in layers. Many see only the title in a list of open PRs; most read the first paragraph before deciding how much attention the PR needs; few read every section closely. Put the essentials where every reader sees them:

- **Title:** specifically what the PR changes ("Drop stale cache entries after an update", not "Cache fixes" or "Phase 1").
- **First paragraph:** the problem, its impact, and the change in two to four sentences—like a paper's abstract. A reviewer who stops here should know what they are approving.
- **Later sections:** the design, validation evidence, risks/limitations, compatibility, and reviewing guide, for the reviewer who reads on.

Within each part, apply crisp technical-writing habits:

- **Known before new.** Start a sentence with what the reader already knows (the component, the symptom just named) and end it with the new information in the stress position.
- **One idea per paragraph,** and headings only when they help a longer description; a tiny PR needs none.
- **Specific words.** "Retries the upload up to three times on HTTP 503" instead of "improves robustness"; `drop`, `split`, `cache`, `reject` instead of `handle` or `update`.
- **Consistent terms.** Use the codebase's exact name for a concept throughout; switching between "session" and "connection" suggests two different things.
- **No filler.** Cut "This PR", "basically", "in order to"; cut hedges the evidence doesn't need, and keep the ones it does.
- **Lists for parallel items only;** an argument stays prose.

## Right-size PRs, separate changes, and guide the reader

Following Google's *Small CLs* guidance and Linux kernel patch discipline, err on the side of smaller, single-purpose PRs:
- **Why small wins:** Small changes (roughly ~100 lines is an easy review; ~1,000 lines usually causes reviewer fatigue) get reviewed faster and more thoroughly, introduce fewer bugs, fail earlier if a design is wrong, and roll back cleanly.
- **What to split:** Separate preparatory refactors, file moves (`git mv`), and formatting/style sweeps (e.g., `clang-format`, `ruff`) into earlier PRs so the behavioral PR diff stays clean. Keep bug fixes apart from features so each can be reverted or backported alone.
- **Never shrink a PR by dropping tests:** A behavioral change ships with the tests that verify it.
- **When a large PR is acceptable:** Large diffs are reasonable as a single PR when they are one mechanical change—such as whole-file deletions, pure renames/moves, or output of a trusted automated refactoring/formatting tool—**provided** they are not mixed with hand-written logic edits. State upfront that the diff is mechanical so reviewers know how to inspect it.

When one PR holds several dependent commits meant to be reviewed in order, the description serves as a **kernel cover letter**. Format it for fast scanning rather than jamming SHAs, subjects, and prose into one dense bullet:
- Open with short pointers on **where to start reading** (often the core logic, public interface, or a test demonstrating the new behavior) and any **mechanical/skippable commits** (pure moves, deletions, or formatter-only sweeps).
- List the commits in order using a **two-line numbered layout**: put the plain-language intent (and any dependency or core-change marker) in **bold** on the first line, and place `` `<12-char-sha>` — <subject> `` on the indented second line as a reference index.

For a large single-commit behavioral PR, still point reviewers to where to start reading.

## Address key review criteria without boilerplate

Proactively answer the questions experienced maintainers check (as formalized in projects like OpenMC, Linux, and Swift), including **only** the points relevant to this diff:

- **Validation & tests:** Report what actually ran—unit/regression suites, build configurations, linters, memory/sanitizer checks (e.g., ASan/Valgrind), or numerical/physics checks—and their observed outcome. Separate **performed checks** from **steps for a reviewer to try**. If nothing was run, say "Not run" and why. Never fabricate console output, passing runs, or fixed races.
- **Performance & memory:** Quantify claimed speedups, memory reductions, or size changes with measured numbers, workload, and baseline. Note regressions, extra allocations, or complexity costs honestly; present unmeasured design expectations as expectations.
- **Compatibility, APIs, & deprecation:** Highlight breaking changes, deprecations (and warning/fallback lifecycle), CLI or file-format changes (e.g., XML, HDF5, JSON, statepoints), and any migration or release-note impact.
- **Documentation & dependencies:** Note whether user/API documentation was updated for user-facing changes, and justify any new external software dependency.
- **Rejected alternatives & shortcomings:** Explain non-obvious design trade-offs and known limitations so reviewers don't waste a round asking "why didn't you do X?" Don't add a trade-offs section just to fill space.

## Target branch, commit hygiene, and attribution

- **Verify the target branch:** Do not assume `main`. Repositories like OpenMC target `develop` (keeping `master` for releases); projects like Swift target `main` for new work and `release/X.Y` for release-branch fixes.
- **Flag noisy commit history:** Following Swift and kernel hygiene, note when a branch contains `WIP`, `fixup`, or `Address review comments` commits so the author can clean them up if the repo preserves per-commit history (never rewrite history unasked).
- **Keep references grounded and self-contained:** Cross-reference verified issues/bugs (`Fixes #123`, bug URL) only when supplied or verified; include both short SHA (12+ chars) and subject when citing a commit. Never rely on a prior PR, chat, or bare link to explain the change.
- **DCO & AI disclosure:** Never forge a human's `Signed-off-by` certification—only the human submitter can legally certify origin. Add AI-assistance attribution only when requested; if a repository mandates disclosure, surface that rule for the user to confirm.
- **No artificial bloat:** Fixed line-count targets (like 150–220 lines), mandatory per-file tables, and platform-specific Markdown gimmicks are not universal requirements. Keep small PRs short; give complex PRs the space their risks and evidence warrant.

## After review and before merge

Follow Google's *Review the description before submitting* rule and the Linux kernel's `---` changelog convention:
- Keep the PR title and body an accurate description of the **final diff as it now stands**—not a diary of how it evolved. This is doubly critical when a repository uses **squash-and-merge**, where the PR title and body become the permanent commit message.
- When review rounds alter the approach, scope, or validation, update the main description to match, and record what changed since the previous review in a brief separate note or review reply.

## Revision checklist

- Do the title and first paragraph alone tell a reviewer what changes and why?
- Is the target base branch verified (e.g., `main` vs `develop` vs `release/*`), and is the diff measured from `merge-base` to `HEAD`?
- Is every claim (bug cause, speedup, test run, memory/compatibility impact, issue link) backed by the diff, measurements, or the user?
- Does the description stand alone without the issue tracker, chat, or an earlier PR?
- Is the PR focused on one logical goal (with tests included), or is a split proposed / the mix described honestly?
- For multi-commit or large PRs, can a reviewer follow the commits in order or see where to start reading?
- Are stale pre-review details, diff-repeating per-file tables, empty headings, and unauthorized `Signed-off-by` / AI tags removed?
