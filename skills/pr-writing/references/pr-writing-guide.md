# Explain a change for reviewers

These principles synthesize pull-request and code-review standards from:
- Linux kernel documentation: [Submitting patches](https://docs.kernel.org/process/submitting-patches.html) (describing changes, separating changes, cover letters, `---` version changelogs) and [AI coding assistants](https://docs.kernel.org/process/coding-assistants.html);
- Google's [Engineering Practices](https://google.github.io/eng-practices/review/developer/) (*Writing good CL descriptions* and *Small CLs*);
- Apple open-source guidelines (Swift and WebKit: clean history, target-branch discipline, issue tracking, test expectations);
- OpenMC's [Developer's Guide](https://docs.openmc.org/en/latest/devguide/index.html) (`develop` integration workflow and code review criteria: purpose, tests, memory/performance, style, documentation, dependencies, deprecation);
- [microsoft/apm's PR-description guidance](https://github.com/microsoft/apm/tree/fef942a2b0125c540b97d4b16fbe3d564fceef86/.agents/skills/pr-description-skill), and technical writing practice (Michael Alley's *The Craft of Scientific Writing*; George Gopen and Judith Swan's "The Science of Scientific Writing", *American Scientist*, 1990).

This is guidance for writing a **draft**, not permission to submit anything.

## Start with a problem, not a tour of the diff

Explain what prompted the work, under what circumstances it matters, and who or what is affected. A crash, a reproducible regression, wrong numerical output, an operational limitation, or a maintenance bottleneck can all motivate a change. Give a reviewer enough context to judge the need without opening an issue tracker first. For a refactoring PR, name the **long-range architectural goal** this step serves and explain why the intermediate state is clean and safe on its own. If the user hasn't supplied the cause, impact, architectural rationale, or rejected alternatives, ask about the gap instead of inventing plausible motives from the code; don't infer a dramatic failure from a mechanical diff.

Once the problem is clear, describe the intended behavior and approach in plain English. Whenever the diff introduces a **new concept, abstraction, data structure, or complex/"clever" mechanism** (e.g., bit-packing, sentinel states, ordering invariants, non-obvious coupling), **define it on first mention**, explain how it works and why it is safe/necessary instead of the obvious naive approach, and call out any subtle invariant reviewers or maintainers must preserve—never drop new terminology in passing as if readers already know it. State consequential technical details—including exact parameter names, default values, thresholds, and before/after behavior—when they let reviewers check whether the code matches the intent without asking follow-up questions. Avoid vague claims ("improve reliability", "align defaults") and file-by-file inventories that merely repeat the patch. A title can use imperative mood matching the repository's convention; the body should read clearly and naturally.

## Lead with the point, then layer the detail

Reviewers read in layers. Many see only the title in a list of open PRs; most read the first paragraph before deciding how much attention the PR needs; few read every section closely. Put the essentials where every reader sees them:

- **Title:** specifically what the PR changes ("Drop stale cache entries after an update", not "Cache fixes" or "Phase 1").
- **First paragraph:** the problem, its impact, and the change in two to four sentences—like a paper's abstract. A reviewer who stops here should know what they are approving.
- **Later sections:** the design, validation evidence, risks/limitations, compatibility, and reviewing guide, for the reviewer who reads on.

Within each part, apply crisp technical-writing habits:

- **General → Specific → Takeaway, without parenthetical overload.** Open each paragraph with a full-scope topic sentence, unpack details or caveats in short follow-up sentences or a list, and close with the consequence when helpful. Allow at most one brief `(...)` per sentence for a short symbol, unit, or acronym; never stack multiple parenthetical explanations inside one sentence, paragraph, or bullet. Use headings only when they help a longer description; a tiny PR needs none.
- **Lists for parallel or sequential items.** Use a bullet list (`-`) for 3+ parallel items and a numbered list (`1.`, `2.`) for sequential steps. Never cram parallel or ordered items into one long inline paragraph separated by semicolons. Keep prose for single-line causal arguments, limit heading depth and list nesting to three levels, and split dense bullets into short sub-bullets.
- **Known before new and shell nouns.** Start each sentence with familiar context and place new information at the end. Pair `this`/`these` with concrete shell nouns such as `this fallback` or `these bounds` instead of bare `this`, and never use vague `the same ...` or unanchored `also` across paragraphs or headings.
- **Main-clause focus and precise connectors.** Place the core change or root cause in the main clause rather than burying it in `which` clauses or stacking choppy short sentences. Match connectors to the actual relation: `because` for verified root cause, `to ...` for engineering intent, `although`/`whereas` for trade-offs, and `helps reduce`/`contributes to` for partial attribution.
- **Certainty conservation across layers.** Preserve the same hedging strength across Title, opening summary, Validation, and Limitations. Never escalate a hedged caveat, partial mitigation, or unmeasured expectation into an unqualified claim in the Title or first paragraph.
- **Specific words, consistent terms, and no filler.** Write "Retries the upload up to three times on HTTP 503" rather than "improves robustness". Prefer concrete verbs (`drop`, `split`, `cache`, `reject`) over `handle` or `update`, keep the codebase's exact term throughout, and cut "This PR", "basically", and "in order to".

## Right-size PRs, separate changes, and guide the reader

Following Google's *Small CLs* guidance and Linux kernel patch discipline, err on the side of smaller, single-purpose PRs:
- **Why small wins:** Small changes (roughly ~100 lines is an easy review; ~1,000 lines usually causes reviewer fatigue) get reviewed faster and more thoroughly, introduce fewer bugs, fail earlier if a design is wrong, and roll back cleanly.
- **What to split:** Separate preparatory refactors, file moves (`git mv`), and formatting/style sweeps (e.g., `clang-format`, `ruff`) into earlier PRs so the behavioral PR diff stays clean. Keep bug fixes apart from features so each can be reverted or backported alone.
- **Never shrink a PR by dropping tests:** A behavioral change ships with the tests that verify it.
- **When a large PR is acceptable:** Large diffs are reasonable as a single PR when they are one mechanical change—such as whole-file deletions, pure renames/moves, or output of a trusted automated refactoring/formatting tool—**provided** they are not mixed with hand-written logic edits. State upfront that the diff is mechanical so reviewers know how to inspect it.

When one PR holds several dependent commits meant to be reviewed in order, the description serves as a **kernel cover letter**; when commits are parallel additions, iterative fixups, or squash-merged, skip per-commit enumeration and group changes by logical theme (separating primary changes from incidental maintenance fixes) so commit archaeology does not crowd out the design. When a commit walkthrough is warranted, format it for fast scanning rather than jamming SHAs, subjects, and prose into one dense bullet:
- Open with short pointers on **where to start reading** (often the core logic, public interface, or a test demonstrating the new behavior) and any **mechanical/skippable commits** (pure moves, deletions, or formatter-only sweeps).
- List the commits in order using a **two-line numbered layout**: put the plain-language intent (and any dependency or core-change marker) in **bold** on the first line, and place `` `<12-char-sha>` — <subject> `` on the indented second line as a reference index.

For a large single-commit behavioral PR, still point reviewers to where to start reading.

## Address key review criteria without boilerplate

Proactively answer the questions experienced maintainers check (as formalized in projects like OpenMC, Linux, and Swift), including **only** the points relevant to this diff:

- **Validation and tests:** Report what actually ran—unit/regression suites, builds, linters, memory sanitizers, or numerical checks—and their observed outcome. For large matrices, summarize pass/fail bounds and explain only anomalies or behavior changes in the main flow; move bulky per-case tables to a trailing appendix with constant columns lifted into subheadings and irrelevant columns dropped. Separate **performed checks** from **reviewer steps**, state "Not run" and why if nothing ran, and never fabricate results.
- **Performance and memory:** Quantify claimed speedups, memory reductions, or size changes with measured numbers, workload, and baseline. Note regressions, extra allocations, or complexity costs honestly, and present unmeasured expectations as expectations.
- **Compatibility, APIs, and deprecation:** Highlight breaking changes, deprecations and their fallback lifecycle, CLI or file-format changes (XML, HDF5, JSON, statepoints), and any migration or release-note impact.
- **Documentation & dependencies:** Note whether user/API documentation was updated for user-facing changes, and justify any new external software dependency.
- **Rejected alternatives & shortcomings:** Explain non-obvious design trade-offs and known limitations so reviewers don't waste a round asking "why didn't you do X?" Don't add a trade-offs section just to fill space.

## Target branch, commit hygiene, and attribution

- **Verify the target branch:** Do not assume `main`. Repositories like OpenMC target `develop` (keeping `master` for releases); projects like Swift target `main` for new work and `release/X.Y` for release-branch fixes.
- **Flag noisy commit history:** Following Swift and kernel hygiene, note when a branch contains `WIP`, `fixup`, or `Address review comments` commits so the author can clean them up if the repo preserves per-commit history (never rewrite history unasked).
- **Keep references grounded and self-contained:** Cross-reference verified issues/bugs (`Fixes #123`, bug URL) only when supplied or verified; include both short SHA (12+ chars) and subject when citing a commit. Never rely on a prior PR, chat, or bare link to explain the change. When an external URL is repeated or long, prefer shortcut reference links (`[display name]` with one consistent label and `[display name]: <url>` definitions grouped at the bottom, avoiding backticks inside the label for renderer compatibility).
- **DCO & AI disclosure:** Never forge a human's `Signed-off-by` certification—only the human submitter can legally certify origin. Add AI-assistance attribution only when requested; if a repository mandates disclosure, surface that rule for the user to confirm.
- **No artificial bloat:** Fixed line-count targets (like 150–220 lines), mandatory per-file tables, redundant PR-UI metadata (such as raw base-branch SHAs), and platform-specific Markdown gimmicks are not universal requirements. In Markdown tables, prefer splitting into clean rows with blank repeated cells over inline HTML `<br>`. Keep small PRs short; give complex PRs the space their risks and evidence warrant.

## Final-state snapshot, not a development diary

Follow Google's *Review the description before submitting* rule and the Linux kernel's `---` changelog convention:
- Keep **every** PR title and body—on initial submission as well as post-review updates—an accurate description of the **final diff as it now stands**, not a diary of how the branch evolved or how verification runs were backfilled. Strip internal execution artifacts—such as ad-hoc test batch IDs (`A01`/`D04`), internal stage/phase labels, temporary rerun or process-pause notes, and "extra recheck" buckets—before publishing. This is doubly critical when a repository uses **squash-and-merge**, where the PR title and body become the permanent commit message.
- When review rounds alter the approach, scope, or validation, update the main description to match, and record what changed since the previous review in a brief separate note or review reply.

## Revision checklist

- Do the title and first paragraph alone tell a reviewer what changes, why, and any hard cross-PR merge dependency—at the same certainty level as Validation and Limitations?
- Is every new concept, abstraction, invariant, or complex/"clever" mechanism introduced in the diff defined on first mention and explained clearly (how it works, why it is safe/necessary)?
- Are parallel items (bullet list) and sequential steps (numbered list) formatted as lists rather than inline semicolon chains, with no parenthetical overload (`(...)` stacking) and clear General → Specific → Takeaway flow?
- Do paragraphs open with full-scope topic sentences, follow Given–New with concrete shell nouns, and use accurate logical connectors (cause vs. design intent vs. trade-off) without cross-section vague references?
- Is the target base branch verified (e.g., `main` vs `develop` vs `release/*`), and is the diff measured from `merge-base` to `HEAD`?
- Is every claim (bug cause, speedup, test run, acceptance threshold, memory/compatibility impact, issue link) backed by the diff, measurements, or the user?
- Does the description stand alone without the issue tracker, chat, or an earlier PR?
- Is the PR focused on one logical goal (with tests included), or is a split proposed / primary vs. incidental work clearly separated?
- For multi-commit or large PRs, is the change organized by logical theme—or by ordered commit walkthrough only when commit-by-commit review is actually needed?
- Are bulky validation matrices placed in a trailing appendix with constant/irrelevant columns stripped, and are untested scope and known limitations placed in their own section before any appendix?
- Does the draft read as a clean final-state snapshot with stale pre-review details, development-diary phrasing, diff-repeating per-file tables, empty headings, and unauthorized `Signed-off-by` / AI tags removed?
- For a non-trivial or agent-assisted PR, did the author verify the draft's core claims, edge cases, and implicit trade-offs via the companion author check before publishing?
