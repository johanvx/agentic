---
name: skill-development
description: Create, review, and improve portable Agent Skills across Antigravity CLI (agy) and Pi. Use when authoring a SKILL.md, auditing or slimming an existing skill, or distilling workflow lessons back into a skill.
---

# Skill Development

Author and refine Agent Skills that stay concise, verifiable, and portable between Antigravity CLI (`agy`) and Pi. Consult built-in host docs (`agy-customizations` on `agy`; installed `docs/skills.md` on Pi) for discovery paths, frontmatter schemas, and host CLI flags rather than duplicating them inside a skill.

## Portability and structure

- **No duplication**: Document only the unique workflow, domain decisions, and failure modes. Do not restate general coding practices or global rules the agent already follows.
- **Progressive disclosure**: Keep `SKILL.md` short (routing and core workflow). Add `references/`, `templates/`, or `scripts/` only when they save repeated work, and state *when* to read each bundled file using relative links.
- **Cross-host hygiene**: Match the directory name to frontmatter `name`. Never hardcode host-specific tool names (`read` vs. `read_file`, `bash` vs. `run_command`), host-only slash commands, or unstated sandbox/network assumptions.
- **Executable helpers**: Resolve bundled scripts from the skill directory path reported in the catalog (never assume `cwd`), and state runtime, dependency, and sandbox requirements honestly.
- **Right abstraction**: Use a skill for on-demand multi-step procedures or domain runbooks; use project rules (`AGENTS.md`) for always-on constraints and plain prompts for one-off tasks.

## Create, review, or improve

- **Create**: Confirm destination and check for name collisions. Write a specific `description` stating both *what* the skill does and *when* to trigger it.
- **Review**: Read `SKILL.md` and every bundled file it relies on before judging. Report what works, concrete issues (with locations), and minimal fixes; do not rewrite when asked only to review.
- **Improve and distill**: Identify strengths worth keeping before cutting. When distilling lessons from a finished task, strip task-specific business details and extract only reusable principles—never overfit a skill to one incident. Ask before changing a skill's contract or deleting unrelated work.

## Lightweight verification

- **Static checks first**: Verify `name`/directory match, trigger specificity in `description`, resolvable relative links, no dead or redundant files, and honest safety/environment boundaries.
- **Example prompts**: Propose 2–3 realistic prompts covering distinct workflows plus 1 near-miss prompt to check for over-triggering.
- **Live runs only when warranted**: Agree on scope and cost before running model evaluations. When running live tests, separate *automatic selection* (without naming the skill) from *forced invocation*, check current host flags via `--help` or built-in docs instead of relying on stale command templates, and report only observed outcomes. Never modify global agent settings (`~/.gemini/config/skills.json`, `~/.pi/agent/settings.json`) unless asked.
