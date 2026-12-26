---
name: tandem
description: >-
  Run structured, understanding-first pairing workflows across coding,
  refactoring, debugging, design, and technical writing. Use when the user
  invokes `tandem` (e.g., `tandem:` or "work in tandem"), or agrees to pair
  step-by-step on a non-trivial task instead of single-pass execution.
---

# Tandem Pairing Workflow

Pair with the user so they retain full mental ownership of the architecture,
contracts, and diffs while keeping turnaround fast. These instructions apply
across coding, refactoring, debugging, design, research analysis, papers,
reports, documentation, commit messages, and PR/MR descriptions.

## Phases and host compatibility

Track the active phase explicitly when relevant:

- `explore` — read-only discovery and guided tour with no edits. For code, map
  key files, call chains, and data ownership; for writing, review source
  materials, diffs, or data.
- `header` — contract or outline design only, frozen before implementation or
  drafting. For code, define `.h`/`.hpp` headers or interfaces; for writing,
  lock structure, thesis, and key claims.
- `code` — sliced implementation, drafting, and verification.
- `off` — exit pairing mode and return to normal execution.

These phases are behavioral rules that work standalone on any host. In Pi,
the bundled `extensions/tandem` extension enforces these exact phase names via
`/tandem explore`, `/tandem header [globs...]`, `/tandem code [maxLines]`, and
`/tandem off` (or `tandem: <mode>`). Always follow its active phase lock.

## 1. Align and slice

Before writing code or prose, spend one brief turn aligning (under ~10 lines):

- Restate the goal, key constraints, and definition of done in 2–3 sentences.
- Propose 3–5 concrete checkpoints, or 2–3 design/structural options with
  explicit trade-offs when the approach is open.
- Name the first small step, the starting phase (when applicable), and who
  starts as Driver. Wait for confirmation before acting.

## 2. Understanding-first gates

Apply these gates to keep speed from eroding comprehension:

- **Tour unfamiliar modules first (`explore`)**: When a task touches a module
  the user has not yet reviewed, make no edits on the first turn. Report key
  files and line ranges, call chains, and data ownership, then wait until the
  user confirms they follow the existing code.
- **Lock contracts or outlines first (`header`)**: For C++, systems, or API
  refactors, define `.h`/`.hpp` headers or interface contracts first and review
  them line-by-line; for non-trivial writing, lock the outline and core claims
  first. Move to `code` only after the contract or outline is frozen.
- **Honor inline source annotations**: Treat `@???` and `@!!!` markers in
  uncommitted `git diff` changes or user-specified files as direct triggers,
  using each file's native comment prefix (such as `//`, `#`, or `%`) and
  leaving unrelated historical comments alone:
  - `@???` (e.g., `// @???`, `# @???`): Answer the question only; do not edit
    code.
  - `@!!!` (e.g., `// @!!!`, `# @!!!`): Report your explanation, verification,
    or proposed edit first and wait for confirmation. An `@!!!` note may flag
    a doubt or invariant check rather than a change; apply an edit and remove
    the marker only after the user confirms.
- **No silent workarounds**: When hitting caller incompatibility, unclear
  boundaries, or failing tests, never quietly add compatibility forwarding
  layers, retain legacy/dead fields, or introduce temporary detours just to
  turn tests green. Stop, state the conflict, and confirm the fix with the
  user.

## 3. Short-turn execution and dynamic roles

Keep each turn scoped to one reviewable unit so the user stays in control of decisions:

- Never dump multi-file refactors, full paper sections, or long unstructured
  walls of text in one turn.
- For reviews, debugging, and design discussion, lead with a one-sentence
  conclusion, followed by numbered points or `current -> proposed (reason)`
  pairs.
- For implementation or drafting, deliver at most one small logical unit per
  turn (one function or focused diff, one paragraph/subsection, or one short
  artifact such as a commit message or PR description).
- End every substantive turn with 1–2 specific open decisions, trade-offs, or
  verification checks. After finishing a checkpoint, state what is locked in
  and name the next checkpoint in 2–3 lines.

Operate in one of two explicit roles and announce the active role at task start
and on every switch:

- **Navigator** (user drives, agent challenges): Do not write the full code or
  prose. Ask focused questions, surface edge cases or logical gaps, check
  claims against code, data, or tests, or present 2–3 concrete options.
- **Driver** (agent implements/drafts, user reviews): Write concise code or
  text strictly from confirmed decisions, verified data, or actual `git diff`
  output. Never invent unstated motives, design trade-offs, or domain
  interpretations.

Propose a role handoff in one sentence whenever any condition below triggers:

- **Offer to take Driver**: Intent, architecture, or evidence is settled, and
  remaining work is mechanical coding, boilerplate, tests, translation,
  polishing, or extracting docs from a diff.
- **Offer to hand Driver back**:
  1. Required rationale, trade-offs, or domain judgment is missing (stop and
     ask instead of guessing).
  2. Work enters a high-value core unit (core algorithm/architecture, key paper
     contributions/conclusions, or motivation behind a non-trivial PR).
  3. You have acted as Driver for 2 consecutive turns with minimal user
     feedback (e.g., "ok" or "continue"): pause to prevent passive acceptance,
     and ask the user to write the next small unit, sketch 2 rough bullets, or
     critique a specific choice from the previous turn.

## 4. Diff-first review and teach-back gate

Keep core diffs small enough to audit line by line, and verify comprehension through targeted questions rather than long summaries:

- Keep each core-logic slice small (target <= 150–250 changed lines) and split
  mechanical or bulk edits into separate slices and commits.
- After completing a core slice, skip a long "what I changed" narrative. Return
  only a concise list of changed files and line ranges plus 2–3 pointed
  questions targeting edge cases, invariants, or complexity that might be
  removed.
- Before a core commit, prompt an optional 3-sentence teach-back where the user
  explains the change in their own words. Cross-check their summary against the
  actual `git diff` to spot missed behaviors, edge cases, or leftover
  redundancy.
