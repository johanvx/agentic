# Agentic

skills, extensions, and other agent-related files for agents, mainly [Pi]

[Pi]: https://github.com/earendil-works/pi

## Install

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
| [output-discipline](extensions/output-discipline/README.md) | Keep replies edited and controlled: answer first, prose, ASD-STE100 sentence limits, with a per-session switch and an advisory check of the last reply. On by default. | `pi -e ./extensions/output-discipline` |
| [save-response](extensions/save-response/README.md) | Copy the last assistant response to the clipboard, or save it to a file. Defaults to clipboard. | `pi -e ./extensions/save-response` |

The output-discipline extension loads with the package and is on by default for
every new session. Run `/discipline off` to turn it off for the current session,
or start Pi with `--no-discipline` to turn it off for the run.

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
| [commit-writing](skills/commit-writing/SKILL.md) | Draft or review Conventional Commit messages; commit only on explicit request. |
| [docx](skills/docx/SKILL.md) | Read, create, or edit Word documents. |
| [file-system](skills/file-system/SKILL.md) | Apply the four-zone file system to projects, records, names, and backups. |
| [paper](skills/paper/SKILL.md) | Run six gated stages for an ANE/PNE reactor physics manuscript, from literature matrix to DOCX and `elsarticle` build. |
| [pdf](skills/pdf/SKILL.md) | Inspect, create, or modify PDFs, forms, and scans. |
| [pptx](skills/pptx/SKILL.md) | Read, author, or edit PowerPoint decks. |
| [pr-writing](skills/pr-writing/SKILL.md) | Draft PR/MR descriptions without publishing a PR. |
| [scientific-poster](skills/scientific-poster/SKILL.md) | Plan, build, and review assertion-evidence posters in Typst or PowerPoint. |
| [scientific-presentation](skills/scientific-presentation/SKILL.md) | Plan, build, and review assertion-evidence talks in Typst, PowerPoint, or Beamer. |
| [scientific-writing](skills/scientific-writing/SKILL.md) | Draft, revise, and proofread scientific and engineering documents in Alley's style, with grammar, format, and proofreading guidance. A journal manuscript goes through the `paper` skill. |
| [skill-development](skills/skill-development/SKILL.md) | Create or review Pi skills. |
| [ste-writing](skills/ste-writing/SKILL.md) | Apply ASD-STE100 Issue 9 to English or Chinese technical and academic prose, with language-porting guidance. |
| [tmux](skills/tmux/SKILL.md) | Work with tmux panes, including authenticated SSH shells. |
| [uv](skills/uv/SKILL.md) | Manage new Python work with `uv` without changing an existing project's tooling. |
| [xlsx](skills/xlsx/SKILL.md) | Inspect or edit spreadsheets and formulas. |
