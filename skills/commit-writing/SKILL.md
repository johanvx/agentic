---
name: commit-writing
description: Draft or review Git commit messages (matching the repository's convention or defaulting to Conventional Commits), and plan how to split work into logical commits, from actual Git changes without staging or committing by default. Use when asked for a commit message, a review of one, how to split changes into commits, or a commit; stage and create commits only when the user explicitly requests it.
---

# Commit Writing

**Drafting is the default.** A request for a message never authorizes `git add` or `git commit`. Even in commit mode, do not push, amend, rebase, rewrite history, bypass hooks, or change Git configuration unless separately authorized.

Read the [commit format and trailer guide](references/conventional-commit-cheatsheet.md) when choosing a subject convention, type, scope, or trailer, and the [guide to describing and separating changes](references/describing-and-separating.md) when writing a body or splitting work.

`commit-writing` owns each atomic commit's local motivation, narrow invariants, and step-specific evidence for `git show`, `git blame`, and `git bisect`. Leave cross-commit architecture, global migration guides, and multi-configuration test or validation matrices to `pr-writing`.

## Determine the actual candidate changes

Inspect the repository state before drafting from changes or an existing commit:

1. Check the requested scope, `git rev-parse --is-inside-work-tree`, and `git status --short -uall`.
2. Inspect both `git diff --cached` (the staged payload) and `git diff` (newer unstaged edits).
3. List candidate untracked files with `git ls-files --others --exclude-standard` and read them when relevant. A repository with only untracked files is not a no-op; check filenames and summaries first so you do not expose secrets.
4. Check local conventions in `CONTRIBUTING.md`, `.gitmessage`, commit-template or linter configs, and recent commit subjects via `git log` (skip `git log` in a new repository with no `HEAD`).

Respect scope boundaries and ground every claim in evidence:

- **Staged vs. mixed scope:** If the user asked for staged changes, draft only from the staged snapshot. When staged, unstaged, and untracked changes are mixed and scope is ambiguous, ask a targeted question or offer labeled alternatives rather than silently combining them. If no relevant changes exist, report that instead of inventing a change.
- **Reviewing an existing message:** Check structure, logical clarity, certainty alignment, and format even without repository access. Prioritize structural and factual issues over minor wording, provide a concise Before → After rewrite when helpful, state that factual claims cannot be verified without the diff, and never treat a review as permission to stage or commit.
- **Strict grounding:** State only changes and motivations backed by inspected files or the user's explanation. Never fabricate test results, issue links, numbers, or breaking-change claims, and never leave placeholders or uncertainty tags in a final commit message.

## Separate logical changes

Before drafting, check whether the candidate changes form **one logical change** that a reviewer can understand, justify, and revert on its own. Split by logical change rather than by file or layer. Touching many files for one atomic rename, deletion, or automated formatting pass can stay one commit, whereas mixing two purposes in one file cannot.

Watch for common signs that a diff needs splitting:

- The subject requires "and" or the body describes unrelated problems.
- A bug fix is mixed with a feature or optimization.
- A refactor is mixed with a behavior change.
- Formatting or style sweeps are mixed with logic edits.
- A file move is mixed with edits to the moved code.

When changes span multiple purposes, propose an ordered **split plan** instead of one message:

- List each commit with its files or hunks and a draft subject.
- Order commits so every step builds and passes tests on its own, keeping `git bisect` usable. Place preparatory refactors, moves, and API additions before the changes that use them, referencing earlier uncommitted steps by step number or topic rather than volatile branch SHAs.
- Keep generated files with their source, and tests with the behavior they verify.
- Avoid over-splitting into commits that cannot stand alone, and avoid leaving review-noise commits (`WIP`, `Fix typo`, `Address review comments`) in a cleaned-up series.
- If the user wants one commit anyway, write an honest message that names every part rather than hiding any of them.

## Draft a message

Write for a maintainer reading `git log`, `git blame`, or `git bisect` years later without access to the chat, issue tracker, or pull request.

### Subject line

- Match the repository's convention, such as `<subsystem>: <summary>` (Linux kernel), `[<component>] <summary>` (Swift), or plain imperative summary (Google, OpenMC). Default to Conventional Commits (`<type>[optional scope]: <imperative description>`) when no local convention exists or when requested.
- Make the subject one standalone claim that distinguishes this commit in `git log --oneline`. Never use a filename or vague labels such as "update", "fix bug", or "phase 1".
- Keep the entire subject under 50 characters when possible and 72 characters at most, with no trailing punctuation.

### Body content

Add a body whenever the reason, impact, limitations, or trade-offs are not obvious from the subject and diff:

- **Problem, impact, solution:** Explain what was wrong or missing and under what conditions, who or what is affected (including regression or backport relevance), and what the change does in plain English using **imperative mood**. Avoid "This commit/patch..." or "I changed...".
- **New concepts and non-obvious mechanisms:** Whenever the diff introduces a new concept, abstraction, invariant, or "clever" trick, define it on first mention. Explain how it works, why it is safe or necessary over a naive approach, and what subtle invariant future maintainers must preserve.
- **Refactors, trade-offs, and evidence:** For preparatory refactors, state the long-range goal and why this intermediate step is safe alone. Note non-obvious rejected alternatives and known limitations. Quantify claimed gains with measured numbers, workload, and baseline, and state any trade-off or regression.
- **Errors and references:** For crash or failure fixes, include a trimmed error message or stack trace with timestamps, addresses, and noise removed. Refer to an already-merged historical commit by at least 12 characters of its hash and its subject, such as `commit 0123456789ab ("fix(cache): drop stale lookup entries")`.
- **Self-containment:** Links add detail but never replace the explanation; never write "as discussed" or "v2". A body that keeps growing usually signals the commit should be split.

### Writing and structure

Follow these habits in every commit body:

- **General → Specific → Takeaway:** Open the commit body and each paragraph with a full-scope topic sentence before details (General → Specific), and close multi-part bodies or paragraphs with the consequence or takeaway whenever it adds real synthesis rather than restating the opener.
- **Lists for items, paragraphs for explanations:** Use bullet lists (`-`) for 3+ parallel items and numbered lists (`1.`, `2.`) for ordered steps. Keep lists crisp rather than cramming paths, parenthetical qualifiers, and prose into semicolon chains or bold-prefixed bullet walls.
- **No parenthetical overload:** Use at most one brief `(...)` per sentence for a short symbol or unit. Move multi-clause caveats, examples, or rationale into separate sentences or bullets.
- **Given–New and reference boundaries:** Place familiar context before new information, and pair `this`/`these` with concrete shell nouns such as `this race` or `this lookup`. Never use bare `this`, vague `the same ...`, or unanchored `also` across paragraphs.
- **Main-clause focus and precise connectors:** Put the core change or root cause in the main clause rather than burying it in `which` clauses or choppy stacks of short sentences. Match connectors to the actual relation: `because` for a verified root cause, `to ...` for design intent, and `although`/`whereas` for trade-offs.
- **Certainty conservation, restraint, and clean mechanics:** Keep subject claim strength aligned with body evidence, use consistent codebase terms (distinguish software tests from scientific validation and avoid calling golden-output regression tests `snapshot tests`), and cut filler or inflated English/Chinese AI-slop phrasing (such as `收口`, `兜底`, `闭环`, `链路`, `门控`, `治理`, `抓手`, `赋能`, and `冻结前核查`). Wrap prose at 72 characters; leave code, paths, quoted errors, URLs, commit references, and trailers unwrapped.

### Trailers and delivery

- Use `!` and a `BREAKING CHANGE:` trailer only for a real, evidenced breaking change; ask if migration impact is uncertain.
- Include `Fixes: <12-char-sha> ("<original subject>")` for a verified regression when it fits the repository's style or the user asks.
- **Never add or forge a human's `Signed-off-by:` (DCO certification).** Only a human submitter can legally certify origin.
- Never fabricate `Reported-by:`, `Reviewed-by:`, `Tested-by:`, issue numbers, names, or model versions. Omit optional issue, co-author, or AI-assistance trailers by default unless explicitly requested or required by a surfaced repository policy, and do not ask about optional trailers on every draft.
- Return the proposed message in a code block, or the split plan with one message per commit, plus a brief note on the covered files or snapshot and any blocking uncertainty. **Do not change the index or create a commit.**

## Commit only on an explicit request

1. **Confirm the exact logical payload.** Show the staging plan and ask when the request allows multiple interpretations; skip redundant confirmation for a clear, direct request. For an approved split plan, create commits one at a time in order by repeating steps 2–5. Respect unrelated pre-existing staging: never silently include or unstage it.
2. **Stage selectively and safely.**
   - Check for likely secrets, ignored files, private material, and nested Git repositories before staging.
   - Never use `git add .`, `git add -A`, or `git commit -a`. Stage only selected paths or hunks, and use `git mv` for tracked renames.
   - Because interactive `git add -p` requires a terminal, stage partial hunks by writing a patch in the session scratch directory or a project-local `tmp/` file, verifying with `git apply --cached --check`, and applying with `git apply --cached`.
   - Ask rather than guessing if an untracked checkout might become a gitlink or a partly staged file has extra worktree edits.
3. **Verify the final staged snapshot.** Inspect `git diff --cached`, `git diff --cached --name-status`, `git status --short`, and `git diff --cached --check`. Stop and resolve scope with the user if unexpected content, possible credentials, or unrelated work appears. Secret checks are best-effort, not a guarantee.
4. **Draft and commit from the staged snapshot.** Write the message to a new file in the session scratch directory or a project-local `tmp/` path after staging, keep that file out of the payload, run `git commit -F <path>`, and remove the file afterward. Never interpolate message text into a shell command, and never commit placeholders or unrun test claims.
5. **Handle hooks and report.** If hooks fail, report the failure and inspect the index and worktree before retrying; never bypass hooks automatically. After success, report the commit hash and committed scope. For a series, state which commits were built or tested on their own and which were not. Do not push.
