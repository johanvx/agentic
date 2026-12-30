# Agentic

Skills, extensions, and other agent-related files for [Antigravity CLI](https://antigravity.google/) (`agy`) and [Pi].

[Pi]: https://github.com/earendil-works/pi

## Install

### Antigravity CLI (`agy`)

Mount `skills/` directly in place via `~/.gemini/config/skills.json` (zero copy, edits take effect without syncing):

```json
{
  "entries": [
    {
      "path": "~/dev/personal/agentic/skills"
    }
  ]
}
```

Use `"include_only"` or `"exclude"` inside the entry to load a subset of skills. Do **not** mount `extensions/subagent/skills` in Antigravity CLI: Antigravity has native subagent tools, and `extensions/subagent` is kept only as a legacy Pi extension.

### Pi

```sh
pi install git:github.com/johanvx/agentic
pi list
```

For local development, run `pi install .` from the repository root instead.
Local-path installs read files in place; reload an active Pi session
with `/reload` after editing a skill. Git installations can be refreshed with
`pi update git:github.com/johanvx/agentic` after new commits are published.

## Extensions

| Extension | What it does | Load |
| --- | --- | --- |
| [prose](extensions/prose/README.md) | Provide context-sensitive English/Chinese prose defaults (structure, cohesion, lists, hierarchy, epistemic restraint) across all models via one named system-prompt section, overridable by domain skills and justified venue conventions. Loads with the package, starts `on`. | `/prose off` or `pi -e ./extensions/prose` |
| [tandem](extensions/tandem/README.md) | Enforce `tandem` skill phases (`explore`, `header`, `code`, `off`) with tool gates, slice limits, and a diff-first widget. Loads with the package, starts `off`. | `/tandem explore` or `pi -e ./extensions/tandem` |
| [swarm](extensions/swarm/README.md) | Read-only multi-role review (`@physics`/`@cpp`/`@bdfl`) and code recon (`@map`/`@flow`/`@data`) swarms with shared board, `@mention` routing, bounded debate, and consensus synthesis. Loads with the package. | `/swarm review` or `/swarm recon <topic>` |
| [save-response](extensions/save-response/README.md) | Copy the last assistant response to the clipboard, or save it to a file. Defaults to clipboard. | `pi -e ./extensions/save-response` |

## Prompt templates

`prompts/` is empty. The ten `/paper-*` templates that lived here belong to an
earlier research-workflow experiment. The `paper` skill now owns that chain: it
detects the stage from the repository, and `/skill:paper` takes a request as an
argument.

## Skills

### Naming convention

Name skills by their subject or purpose: an artifact, activity, format, or
tool—not an agent role. Use concise, lowercase, hyphen-separated names
such as `scientific-poster`, `commit-writing`, and `skill-development`;
avoid role suffixes such as `-writer` and `-creator`. Keep established
format and tool names such as `pdf`, `docx`, `tmux`, and `uv`. The directory
name and the `SKILL.md` frontmatter `name` must match.

### Available skills

| Skill | When to use it |
| --- | --- |
| [commit-writing](skills/commit-writing/SKILL.md) | Draft or review Git commit messages (matching repository conventions or defaulting to Conventional Commits); commit only on explicit request. |
| [docx](skills/docx/SKILL.md) | Read, create, or edit Word documents. |
| [file-system](skills/file-system/SKILL.md) | Apply the four-zone file system to projects, records, names, and backups. |
| [paper](skills/paper/SKILL.md) | Run the complete six-stage lifecycle for an ANE/PNE reactor-physics manuscript repository, from literature matrix and solver-log ground truth to fresh-context audit and DOCX or `elsarticle` builds. |
| [pdf](skills/pdf/SKILL.md) | Inspect, create, or modify PDFs, forms, and scans. |
| [pptx](skills/pptx/SKILL.md) | Read, author, or edit PowerPoint decks. |
| [pr-writing](skills/pr-writing/SKILL.md) | Draft PR/MR descriptions without publishing a PR. |
| [prose-review](skills/prose-review/SKILL.md) | Diagnose, critique, proofread, and—when requested—revise existing scientific manuscripts and English or Chinese technical prose with four-tier findings, seven-dimensional semantic-fidelity checks, and justified non-intervention. |
| [scientific-poster](skills/scientific-poster/SKILL.md) | Plan, build, and review minimalist Swiss-grid posters (Tufte visual discipline, traditional or conclusion-headed) in Typst or PowerPoint. |
| [scientific-presentation](skills/scientific-presentation/SKILL.md) | Plan, build, and review minimalist, message-driven talks (Tufte visual discipline + Alley structure, `Peer`/`Broad` tiers) in Typst, PowerPoint, or Beamer. |
| [scientific-writing](skills/scientific-writing/SKILL.md) | Plan, organize, synthesize, draft, and prepare scientific and engineering documents across six decision levels, combining Alley's craft, Tufte's zero-chrome visual design, AI-assisted research workflows, and LaTeX, Word, or Typst builds. |
| [skill-development](skills/skill-development/SKILL.md) | Create, review, or improve Agent Skills for Antigravity CLI and Pi. |
| [tandem](skills/tandem/SKILL.md) | Run understanding-first pairing workflows with explicit roles, phase gates, and diff-first reviews. |
| [tmux](skills/tmux/SKILL.md) | Work with tmux panes, including authenticated SSH shells. |
| [uv](skills/uv/SKILL.md) | Manage new Python work with `uv` without changing an existing project's tooling. |
| [xlsx](skills/xlsx/SKILL.md) | Inspect or edit spreadsheets and formulas. |
