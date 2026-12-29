# Describing and separating changes

This guide synthesizes patch and commit standards from:
- Linux kernel documentation: [Submitting patches](https://docs.kernel.org/process/submitting-patches.html) ("Describe your changes", "Separate your changes", canonical tags) and [AI coding assistants](https://docs.kernel.org/process/coding-assistants.html);
- Google's [Engineering Practices](https://google.github.io/eng-practices/review/developer/) (*Writing good CL descriptions* and *Small CLs*);
- Apple open-source contribution practices (Swift and WebKit);
- OpenMC's [Developer's Guide](https://docs.openmc.org/en/latest/devguide/index.html) (workflow, review criteria, and style discipline);
- Technical writing craft: Michael Alley's *The Craft of Scientific Writing*, and George Gopen and Judith Swan's "The Science of Scientific Writing" (*American Scientist*, 1990).

The advice is paraphrased; the examples are illustrative, not claims about any repository.

## Who reads a commit message

A commit message is a permanent record that outlives the chat, issue tracker, and pull request. Its readers are:
- someone scanning `git log --oneline` for one change among hundreds, who sees only the subject;
- someone running `git blame` on a puzzling line, who needs to know *why* the line is written that way;
- someone running `git bisect`, who lands on the commit and must judge whether it caused a regression;
- a maintainer deciding whether a fix should be backported to a release branch;
- a reviewer now, who compares your intent with the diff.

Write so the message works completely on its own.

Keep the scope matched to this single commit rather than repeating the pull request. `commit-writing` records the local motivation, narrow trade-offs, and invariants of one atomic delta, whereas `pr-writing` synthesizes the global `base..HEAD` design, user-facing migration notes, and full test or validation matrices.

## The subject: one standalone claim

Treat the subject like the headline of a scientific slide or a standalone line in a version-control log: a specific statement of what changes, not a topic label.

| Weak | Better | Why |
|---|---|---|
| `fix: bug` | `fix(cache): drop stale entries after an update` | Says which bug and where |
| `refactor: update parser.py` | `refactor(parser): split header parsing from row parsing` | A file name is not a change |
| `feat: improvements` | `feat(export): write CSV with a header row` | "Improvements" fits any commit |
| `Phase 1` / `Address review comments` | `refactor(mesh): extract cell volume calculation` | Temporary workflow labels are useless in history |
| `fix: increase timeout and rename config` | two commits | "And" signals two logical changes |

Match the repository's prefix convention (`<subsystem>:`, `[<component>]`, plain imperative, or Conventional Commits). Use imperative mood as an order to the codebase: *If applied, this commit will* "drop stale entries after an update". In a commit series, no two subjects should be the same.

## The body: problem, impact, solution, evidence

1. **Problem.** What was wrong or missing, and under what circumstances? Even a one-line fix has a reason. For a refactor, describe the maintenance cost and—following Google's CL guidance—state the **long-range architectural goal** this step advances and why the intermediate state is safe on its own.
2. **Impact.** Who or what is affected, and how visibly: a crash, wrong numerical result, memory leak, slow path, or confusing API. Downstream maintainers decide whether to backport from this paragraph.
3. **Solution & new mechanisms.** Describe what the change does in plain English and **imperative mood** ("Invalidate the entry...", not "This patch invalidates..." or "I changed..."), with enough technical detail to verify against the diff. Whenever the diff introduces a **new concept, abstraction, data structure, or non-obvious/"clever" trick** (e.g., bit-packing, sentinel values, ordering invariants, lock-free tricks), define it on first mention, explain how it works and why it is safe/necessary over a naive approach, and state any invariant future maintainers must preserve. Explain non-obvious design choices, rejected alternatives, and **known limitations or shortcomings** when relevant.
4. **Costs and evidence.** Give measured numbers with workload and baseline for performance or memory claims ("parsing a 40 MB log drops from 3.4 s to 2.1 s on 1 core"). Name what gets worse: memory for speed, complexity for generality, or compatibility constraints. Without measurements, describe an expectation as an expectation, never as a measured result.

### Errors, traces, and references

- **Error messages and stack traces:** When fixing a crash, assertion, or failure that users or maintainers will search for, include the key error line or a **trimmed** call trace—strip timestamps, hex addresses/offsets, register dumps, and unrelated frames while keeping the failing path.
- **Commit references:** Refer to an already-merged historical commit by at least 12 characters of its hash **and** its subject, never wrapped across lines: `commit 0123456789ab ("fix(cache): drop stale lookup entries")`. If the commit fixes a regression introduced by a verified earlier commit, a `Fixes: 0123456789ab ("...")` trailer makes backporting and bisecting much easier.
- **External links:** A `Link:` or issue reference adds context, but the commit message must still make complete sense if the link disappears. Never write "as discussed", "see PR", or "v2".

## Writing techniques

- **General → Specific → Takeaway, without parenthetical overload.** Open the commit body and each paragraph with a full-scope topic sentence before details (General → Specific), and close multi-part bodies or paragraphs with the consequence or invariant whenever it adds real synthesis rather than restating the opener. Allow at most one brief `(...)` per sentence for a short symbol or unit; never stack multiple parenthetical explanations inside one sentence or paragraph.
- **Lists for items, paragraphs for explanations.** Use a bullet list (`-`) for 3+ parallel items and a numbered list (`1.`, `2.`) for ordered steps. Keep lists crisp rather than cramming paths, parenthetical qualifiers, and prose into semicolon chains or bold-prefixed bullet walls.
- **Known before new and shell nouns.** Begin each sentence with familiar context and place new information at the end. Pair `this`/`these` with concrete shell nouns such as `this race` or `these retries` instead of bare `this`, and never use vague `the same ...` or unanchored `also` across paragraph breaks.
- **Main-clause focus and precise connectors.** Put the core change or root cause in the main clause rather than burying it in `which` clauses or stacking choppy short sentences. Match connectors to the actual relation: `because` for a verified root cause, `to ...` for engineering intent, `although`/`whereas` for trade-offs, and `helps avoid`/`contributes to` for partial attribution.
- **Certainty conservation.** Keep the subject's claim strength aligned with the body's evidence. Never claim a commit "eliminates" or "proves" what the body only mitigates or expects.
- **Specific words and consistent terms.** Write "Retry the request up to three times on HTTP 503" rather than "improve robustness". Prefer concrete verbs (`drop`, `split`, `cache`, `reject`; in Chinese: `修复`, `移除`, `校验`, `清零`, `拒绝`, `更新`) over vague verbs or Chinese corporate/LLM buzzwords (`收口`, `兜底`, `闭环`, `链路`, `门控`, `治理`, `抓手`, `赋能`, `冻结前核查`). Keep the codebase's exact term throughout, distinguish software tests (unit and regression or integration tests) from scientific validation, and never call golden-output regression tests `snapshot tests` unless they use a snapshot framework.
- **No filler and concrete numbers.** Cut "This commit", "This patch", "I changed", "basically", "in order to", and "it should be noted that". Always report numbers with units and a baseline, such as "from 120 ms to 45 ms at p99".

## Separate your changes

**One logical change per commit.** A logical change is something a reviewer can understand, justify, and revert on its own. Split by **logical change, not by file or layer** (do not put headers in commit 1, implementation in commit 2, and callers in commit 3 if the intermediate commits cannot build or stand alone).

Split:
- a bug fix from a feature or a performance improvement;
- a preparatory refactor from the behavior change it enables;
- an API addition or change from the callers that adopt it (two commits, in that order, both building);
- formatting, style, or `clang-format` / linter sweeps from logic edits;
- a file move or rename (`git mv`) from edits to the moved code, so the diff shows real behavioral edits clearly.

**Keep one logical change together.** A large diff is still one good commit when it is a single atomic or mechanical change:
- renaming a symbol across forty files;
- deleting obsolete files (high line count, minimal review effort);
- output of a trusted automated formatting or refactoring tool, kept strictly separate from hand-written edits.

Keep tests with the behavior they test, and generated files with their source.

**Keep every step working and clean.** Each commit should compile and pass tests on its own so `git bisect` stays reliable. Put preparatory work first, and note dependencies in later commit bodies. Avoid keeping workflow noise (`WIP`, `Fix typo`, `Address review comments`) in a finalized series—fold fixups into the logical commits they belong to (only rewrite history when the user explicitly requests it).

**Don't over-split.** A commit that cannot be justified alone ("add an unused helper" with no follow-up in the same series) is noise. Split until each commit has one clear reason to exist, no further.

### A split plan

When the candidate changes hold several logical changes, propose the ordered commits before staging anything:

```text
1. refactor(cache): extract key building into cache_key()
   src/cache.py (hunks 1-2), tests/test_cache.py
2. fix(cache): drop stale entries after an update
   src/cache.py (hunk 3), tests/test_cache.py (new test)
   Depends on 1.
3. docs: describe cache invalidation behavior
   docs/cache.md
```

Each commit gets its own full message. If the user prefers one commit anyway, write a message whose subject and body name every part honestly.

## Revision checklist

- Does the subject match the repository's convention, stand alone in `git log --oneline`, and match the body's certainty level (no overstated claims)?
- Does the body state problem and impact before solution, using imperative mood for the change, and clearly define/explain any new concept, invariant, or non-obvious/"clever" mechanism in the diff?
- Are parallel items (bullet list) and sequential steps (numbered list) formatted as lists rather than inline semicolon chains, with no parenthetical overload (`(...)` stacking) and clear General → Specific → Takeaway flow?
- Do paragraphs open with full-scope topic sentences, follow Given–New with concrete shell nouns, and use accurate logical connectors (cause vs. design intent vs. trade-off) without cross-paragraph vague references?
- For refactors or trade-offs, are the long-range goal, non-obvious alternatives, and limitations clear?
- Is every claim (bug cause, speedup, test run, `Fixes:` hash, issue ref) backed by the diff, Git history, measurements, or the user?
- Are `Signed-off-by:` and attribution/AI trailers absent unless legally appropriate and explicitly requested?
- Would the message make sense without the chat, ticket, or PR?
- Does the commit do one logical thing, buildable on its own, without mixed formatting sweeps or review-noise commits?
