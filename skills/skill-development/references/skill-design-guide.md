# Skill design guidance

Use these conventions as defaults, not a mandatory outline for every skill. The skill's domain and the user's requirements determine which sections and resources are useful.

## Format and discovery

- Use a directory named for the skill with a `SKILL.md` at its root. Match the frontmatter `name` to the directory name for portability. Names use lowercase letters, numbers, and single hyphens, with no leading or trailing hyphen, and at most 64 characters.
- Include `name` and `description` in YAML frontmatter. The description should say what the skill does **and** when an agent should use it; keep it under 1024 characters. Missing descriptions prevent skill discovery.
- Keep `SKILL.md` concise (progressive disclosure). Both Antigravity CLI and Pi advertise the skill's name, description, and path first, then read `SKILL.md` on demand. Put bulky references, format-specific manuals, or style tables in `references/` and tell the agent when to read each file.
- Put longer guidance in `references/`, reusable forms in `templates/`, runnable code in `scripts/`, and output materials in `assets/` as needed. Point to each supporting file from `SKILL.md` with a relative path and an indication of when to read or use it. For shell commands that invoke bundled scripts, resolve them via the absolute skill directory reported in the catalog—never assume `cwd` is the skill directory.
- **Discovery locations:**
  - **Antigravity CLI (`agy`):** workspace `.agents/skills/<name>/`, global `~/.gemini/config/skills/<name>/`, or explicit registration in `.agents/skills.json` / `~/.gemini/config/skills.json` (which supports `entries`, `include_only`, and `exclude` for zero-copy mounting of an external skills directory).
  - **Pi:** `skills/<name>/` inside a Pi Git/local package, or `~/.pi/agent/skills/<name>/`.
- **Cross-host portability:** Avoid hardcoding host-specific tool names (`read` vs. `read_file`, `bash` vs. `run_command`, `subagent` vs. `invoke_subagent`) or host-only extensions/commands (`/reload`, `/skill:...`). Account for differences in capabilities (e.g., Antigravity's `read_file` reads PDFs natively) and execution boundaries (e.g., Antigravity's default network-less, workspace-scoped terminal sandbox).
- For new skills that use Python, prefer `uv` in their scripts and examples, make that requirement clear, and tell users to stop and choose a fallback if `uv` is unavailable. Respect existing projects' Python toolchains instead of silently migrating them.

## Writing and change management

- State the goal and the main sequence of decisions before implementation details. Explain why a non-obvious step matters. Prefer specific steps and examples over a rigid, universal section order.
- Ask questions only when answers change the result. Take clues from the user's request and files first. State provisional assumptions when proceeding with low-risk unknowns, and pause for decisions that would change the design.
- Preserve useful safeguards from the original skill, particularly honesty about evidence and avoiding unwanted overwrites. Add domain-specific protections where relevant rather than pasting the same safety policy into every skill.
- Make output formats explicit only when downstream use calls for a strict format. A review can use passes, issues, and recommendations; an ordinary creation request need not produce six ceremonial sections or mandatory integrity tags. Flag unsupported claims plainly when they arise.
- When revising, identify intended behavior and examples before editing. Do not erase a user's scripts, references, or conventions just because another skill uses a different layout.

## Evaluation without ceremony

Try a small set of realistic requests, including different valid uses and, when relevant, one tempting false trigger. Show the proposed cases to the user. For an existing skill, compare the same requests with its earlier version if practical. Inspect actual outputs and ask for feedback; use objective checks where possible and avoid reporting made-up scores. Do not run paid model evaluations without agreement. Defer automated benchmarking until its added cost or complexity is justified.

For model-based runs, read [testing a skill](testing.md). It separates automatic selection from forced invocation, controls competing resources, and covers verification in Antigravity CLI and Pi. Keep the host version, provider/model, tools, settings, and fixtures consistent when comparing revisions.

Anthropic's [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) inspired this lightweight draft–test–feedback cycle. Its Claude-specific commands, evaluation scripts, viewer, and `.skill` packaging are not bundled here; use native Antigravity or Pi facilities instead when appropriate.
