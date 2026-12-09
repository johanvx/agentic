# paper skill

Agent entry point: `SKILL.md`. Contract: `references/manuscript-contract.md`. Stages: `references/stages/`.

Six gated stages for an ANE/PNE reactor physics manuscript. One repository holds the experiments, the ground truth, the draft, and the build. The stages share one source of truth, one ID vocabulary, and one set of freeze rules, so a change to a shared rule happens here once.

This directory replaces the six `paper-01-lit` … `paper-06-docx` skills and the two `PAPER_*.md` files that sat beside them. A user who types an old name reaches the same stage through the mapping in `SKILL.md`.

## Where it lives

```text
~/dev/personal/agentic/skills/paper/
```

Both Antigravity CLI (`~/.gemini/config/skills.json`) and Pi (`~/.pi/agent/settings.json`) load this directory in place. Edit here (and run `/reload` in Pi if active); do not copy the skill into another directory.

A paper repository sits at `~/dev/<area>/<project>/`, for example `~/dev/academic/paper-control-rod-movement/`. Copy `references/manuscript-contract.md` to its `AGENTS.md`, and the two files in `templates/paper-repo/` to `README.md` and `.gitignore`.

## Before the outline

The outline has a gate of its own. When the author describes the work only in chat and `paper/scope.md` is missing, stage 03 runs `references/intake.md` first: it asks what the author already has, fixes the one-sentence claim and the target journal, runs a short search when no survey exists, and picks two or three model papers. Stage 03 writes `paper/scope.md` and stops for confirmation. No outline is written until then, and a later change to the claim, the journal, or the comparison set reopens the gate.

## Map

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Stage detection, shared rules, script paths, session mechanics |
| `references/stages/01-lit.md` | Literature survey, page-anchored matrix, verification queue |
| `references/stages/02-context.md` | Repository-as-context ground truth from logs and solver source |
| `references/stages/03-draft.md` | Concise single-language advisor overview (default) or bilingual storyboard, human gate, reverse-order draft |
| `references/stages/04-audit.md` | Adversarial Reviewer #2 audit, read-only |
| `references/stages/05-revise.md` | Minimal-diff revision, backfill, ripple sync, submission pack |
| `references/stages/06-docx.md` | DOCX build, `elsarticle` export, advisor comment extraction |
| `references/intake.md` | Pre-outline interview: starting state, question batches, keywords, model papers, `paper/scope.md` schema |
| `references/introduction.md` | Introduction argument, five-paragraph budgets, citation discipline, reader review |
| `references/manuscript-contract.md` | The per-repository contract, copied to `AGENTS.md` |
| `references/lit_matrix_schema.md` | 12-column literature matrix and queue templates |
| `references/context_templates.md` | `01_facts.md`, `02_equations.tex`, `03_results.md` sections |
| `references/storyboard_template.md` | Concise single-language overview (default) and optional bilingual outline template |
| `references/ane_pne_style_policy.md` | English/Chinese anti-AI-slop rules, ANE/PNE terminology verification, metric wording, prose metrics, Elsevier 2026 statements |
| `references/reactor_vv_checklist.md` | Claim-triggered V&V modules for the audit |
| `references/revision_protocols.md` | Pass freeze boundaries and changelog template |
| `references/submission_pack_templates.md` | Highlights, cover letter, statements, checklist |
| `references/docx_workflow_notes.md` | CSL, crossref prefixes, `elsarticle` details |
| `templates/paper-repo/` | Project `README.md` and `.gitignore` for a new paper repository |
| `scripts/` | Ten scripts, Python 3 standard library except `build_docx.sh` |

## Scripts

| Script | Caller | Purpose |
| --- | --- | --- |
| `bib_lookup_verify.py` | Stage 01 | OpenAlex search, Crossref BibTeX verification |
| `pdf_to_indexed_md.py` | Stage 01 | PDF to `<!-- PAGE N -->` indexed Markdown |
| `parse_solver_logs.py` | Stage 02 | Log and CSV metrics, derived core-time |
| `extract_gap_backlog.py` | Stage 03 | Stub IDs to `paper/gap_backlog.md` |
| `preflight_check.py` | Stage 04 | Mechanical scanner for the audit |
| `extract_inline_directives.py` | Stage 05 | Author `<!-- AI: ... -->` directives |
| `storyboard_to_docx.py` | Stage 03, 06 | Outline to draft-shaped DOCX with literal references |
| `build_docx.sh` | Stage 06 | DOCX, line numbers, `elsarticle` export |
| `extract_comments.py` | Stage 06 | Word comments and tracked changes |
| `make_ane_template.py` | Stage 06 | ANE reference template, three-line tables, line numbers |

`build_docx.sh` needs `pandoc` and `pandoc-crossref`. The first DOCX build generates `assets/ane_style_template.docx` and downloads `assets/elsevier-with-titles.csl` (falling back to `<output_dir>/.paper-assets/` if the skill directory is not writable, such as inside a sandboxed shell). The CSL comes from the citation-style-language project under CC BY-SA 3.0, so do not commit it unless this repository carries a compatible license.

## Test

Static checks, from any directory:

```bash
SKILL=~/dev/personal/agentic/skills/paper
for s in "$SKILL"/scripts/*.py; do python3 "$s" --help >/dev/null || echo "FAIL $s"; done
shellcheck "$SKILL/scripts/build_docx.sh"
bash -n "$SKILL/scripts/build_docx.sh"
command -v pandoc pandoc-crossref pdftotext
```

Stage 04 scanner against a fixture:

```bash
mkdir -p tmp/paperfx/paper/{context,review}
printf -- '---\nstatus: active\n---\n' > tmp/paperfx/README.md
printf '# Draft\n\nThe efficiency reaches 81.4%%.\n' > tmp/paperfx/paper/draft.md
python3 "$SKILL/scripts/preflight_check.py" tmp/paperfx/paper/draft.md \
  --bib tmp/paperfx/paper/context/04_refs.bib --mode draft \
  --out tmp/paperfx/paper/review/_preflight.md
```

Prompts that should route here:

1. “这篇 C5G7 三维算例的日志在 `logs/`，帮我把真值整理进 paper/context/。”
2. “按 outline 写 Results，缺的算例留 EXP_TODO。”
3. “新开会话盲审还是让 subagent 审？先给结论。”
4. Near miss: “帮我写一封给编辑的催稿邮件。” This skill should not load.
