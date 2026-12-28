---
name: skill-development
description: Create, review, and improve portable Agent Skills across Antigravity CLI (agy) and Pi. Use when authoring a SKILL.md, auditing or slimming an existing skill, or distilling workflow lessons back into a skill.
---

# Skill Development

Author and refine Agent Skills that stay concise, verifiable, and portable between Antigravity CLI (`agy`) and Pi. Check each host's built-in docs (`agy-customizations` on `agy`, installed `docs/skills.md` on Pi) for discovery paths, frontmatter schemas, and CLI flags instead of duplicating host documentation inside a skill.

## Portability and structure

Design every skill around minimal surface area and cross-host portability:

- **No duplication**: Document only the unique workflow, domain decisions, and failure modes. Skip general coding practices or global rules the agent already follows.
- **Progressive disclosure**: Keep `SKILL.md` focused on routing and the core workflow. Add `references/`, `templates/`, or `scripts/` only when they save repeated work, and link each bundled file with a relative path plus a clear rule for *when* to read it.
- **Cross-host hygiene**: Match the directory name to frontmatter `name`. Never hardcode host-specific tool names (`read` vs. `read_file`, `bash` vs. `run_command`), host-only slash commands, or unstated sandbox and network assumptions.
- **Executable helpers**: Resolve bundled scripts from the skill directory path reported in the catalog rather than assuming `cwd`. State runtime, dependency, and sandbox requirements honestly.
- **Right abstraction**: Pick the lightest mechanism that fits the job:
  - **Skill**: on-demand multi-step procedures or domain runbooks.
  - **Project rules (`AGENTS.md`)**: always-on repository constraints.
  - **Plain prompt**: one-off tasks.

## Prose craft and anti-style-contagion

Models mimic the style of the instructions they load, so a skill's own prose must model the clarity it expects:

- **General → Specific → Takeaway**: Apply this flow across the document, each section, and each subsection by opening with a full-scope topic sentence, unpacking rules in short sentences or lists, and closing with the takeaway when a multi-part unit needs synthesis. Inside individual paragraphs, lead with scope or claim before details (General → Specific) and skip throat-clearing.
- **Lists for items, paragraphs for explanations**: Use bullet lists (`-`) for 3+ parallel rules or conditions and numbered lists (`1.`, `2.`) for sequential steps. Keep item lists clean and explain nuanced rationale in plain paragraphs rather than packing rules, parenthetical caveats, and explanations into semicolon chains or bold-prefixed bullet walls.
- **No parenthetical overload**: Allow at most one brief `(...)` per sentence for a short example, path, or flag, with no semicolons inside parentheses. Move multi-clause caveats or rationale into separate sentences or sub-bullets.
- **Bounded hierarchy depth**: Keep both heading depth (`#` → `##` → `###`) and list nesting at most 3 levels deep, preferring 1–2 list levels in practice. Deep trees increase scanning cost for both humans and LLMs. If a fourth level feels necessary, split into a sibling section or a compact table.
- **Explain non-obvious rules**: When a constraint, flag, or design trade-off is subtle or counterintuitive, add a brief sentence explaining *why* it matters or what breaks if skipped. Terse unexplained bans invite silent workarounds.
- **Cohesion and concept anchoring**: Follow Given–New flow, pair `this`/`these` with concrete shell nouns, and define skill-specific modes or concepts on first mention. Avoid vague cross-section references such as `the same ...` or unanchored `also`.
- **Connector precision and certainty conservation**: Match connectors to the actual relation (cause vs. purpose vs. condition) and keep rule strength consistent between summaries and detailed sections.
- **Practice what the skill preaches**: Any skill that drafts or reviews text must obey its own style rules across `SKILL.md`, `references/`, and templates. Include a concise non-trivial exemplar whenever abstract rules alone leave ambiguity.

## Create, review, or improve

Choose the workflow that matches the user's request:

- **Create**:
  1. Confirm the destination directory and check for name collisions.
  2. Write a specific `description` stating both *what* the skill does and *when* to trigger it.
- **Review**:
  1. Read `SKILL.md` and every bundled file it relies on before judging.
  2. Report strengths worth keeping alongside findings ranked from contract, safety, and logic defects down to structure, cross-file duplication, prose craft, and unexplained subtle rules.
  3. Provide concise Before → After rewrites where helpful, and do not edit files when asked only to review.
- **Improve and distill**:
  1. Identify strengths worth keeping before cutting.
  2. When distilling lessons from a finished task, strip task-specific details and keep only reusable principles so the skill does not overfit one incident.
  3. Ask before changing a skill's contract or deleting unrelated work.

## Lightweight verification

Verify structure statically before spending tokens on live runs:

- **Static checks first**:
  - `name` matches the skill directory, and `description` states clear trigger boundaries.
  - Relative links resolve, and no dead or redundant files remain.
  - `SKILL.md` and `references/` avoid unnecessary duplication.
  - Prose obeys the craft rules: lists over semicolon chains, no parenthetical overload, heading and list depth ≤ 3, and brief rationale for subtle rules.
  - Safety, dependency, and sandbox boundaries are stated honestly.
- **Example prompts**: Propose 2–3 realistic prompts covering distinct workflows plus 1 near-miss prompt to check for over-triggering.
- **Live runs only when warranted**:
  1. Agree on scope and cost before running model evaluations.
  2. Separate *automatic selection* (prompts that do not name the skill) from *forced invocation*.
  3. Check current host flags via `--help` or built-in docs instead of relying on stale command templates, and report only observed outcomes.
  4. Never modify global agent settings (`~/.gemini/config/skills.json` or `~/.pi/agent/settings.json`) unless asked.
