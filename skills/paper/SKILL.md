---
name: paper
description: 'Six gated stages for ANE/PNE nuclear engineering manuscripts: page-anchored literature matrix, solver-log ground truth, concise single-language advisor overview outline (or optional bilingual storyboard), reverse-order English draft, adversarial fresh-context audit (outline, draft, submission), minimal-diff three-pass revision with cross-section ripple sync, native-OMML DOCX and elsarticle builds, advisor comment and tracked-change extraction. Use for a complete Direct 3D MOC, OpenMC, or CPU HPC reactor physics manuscript lifecycle and repository; hand off standalone scientific drafting outside this pipeline to scientific-writing and isolated prose critique or proofreading to prose-review.'
compatibility: "pandoc and pandoc-crossref for DOCX and LaTeX builds; poppler (pdftotext) to index PDFs; Python 3 standard library for every script; network access for the literature verifier and the first DOCX build."
---
# Paper — ANE/PNE reactor physics manuscript pipeline

This skill turns a paper repository into six gated stages. Each stage reads the ground truth in `paper/context/`, writes named artifacts, and hands a hard gate to the next stage. The stages are not independent tasks: they share one source of truth, one ID vocabulary, and one set of freeze rules.

Paths that start with `references/`, `scripts/`, or `templates/` are relative to this skill's directory, which the agent's skill catalog reports next to the skill name. The paper repository is the working directory, so `paper/...` paths resolve from its root.

## Scope and routing boundaries

This skill owns the complete ANE/PNE reactor-physics manuscript project lifecycle: evidence management in `paper/context/`, six gated stages, fresh-context stage 04 audits, tracked stage 05 revisions, and stage 06 submission builds.

- **Standalone drafting outside a `paper/` lifecycle:** hand off general scientific documents, reports, emails, or standalone sections without a `paper/` repository to `scientific-writing`.
- **Isolated prose critique or proofreading outside a `paper/` lifecycle:** hand off standalone paragraph critique, before/after semantic-fidelity audits, or general prose proofreading to `prose-review` so this six-stage pipeline does not activate unnecessarily.
- **Active `paper/` repository audits:** once a manuscript lives under this pipeline, keep stage 04's fresh-context, read-only, `A#`-tracked audit gate authoritative rather than bypassing it with generic prose review.

## First: locate the stage, do not guess it

Read the paper repository before acting. The stage follows from the files that exist:

| Evidence in the repository | Stage |
| :--- | :--- |
| The author describes the work only in chat, and `paper/scope.md` is missing | 03 drafting, phase 0 intake, then 01 for the corpus |
| `paper/lit/pdfs/` holds PDFs, and `paper/context/05_lit_matrix.md` is thin or missing | 01 literature |
| `paper/context/01_facts.md` is missing, or `logs/` and `results/` hold new inputs | 02 ground truth |
| `paper/context/` is complete, and `paper/outline.md` is missing | 03 drafting, phase 1 outline |
| `outline.md` exists and the user wants a check, critique, or polish before drafting | 04 audit (`outline` mode), then 05 revision if edits are requested |
| `outline.md` exists and is approved, and `draft.md` is missing or partial | 03 drafting, phase 2 draft |
| `draft.md` exists and the user wants a check | 04 audit (`draft` or `submission` mode) |
| `review/audit_report.md`, `review/comments.md`, an inline `<!-- AI: ... -->` directive, or an open ID in `gap_backlog.md` | 05 revision |
| `draft.md` is ready for Word or LaTeX | 06 build |

For an Introduction planning discussion, read `references/introduction.md`. Work through the argument in chat if scope is not yet confirmed. A discussion alone does not authorize a draft.

State the stage and its reason in one line, then continue. Ask only when two stages are equally plausible, or when stage 05 needs a mode (`--backfill`, `--pass 1`, `--pass 3`).

An empty repository with only `AGENTS.md` is a stage-00 problem: fill the `[...]` fields, add `README.md` with `status` and `next`, then run stage 02. The former names `paper-01-lit` … `paper-06-docx` mean stages 01 … 06; a user who types a stage number, a mode name, or a filename such as `outline.md` is naming this pipeline.

## Non-negotiable rules for every stage

1. **`paper/context/` is the only ground truth.** Never invent a number, DOI, citekey, runtime, or figure. A value that is absent stays absent and becomes a tracked stub.
2. **`paper/draft.md` is the single editable source.** Compiled `.docx` and `.tex` files are outputs. Advisor feedback returns through stages 06 and 05, never by editing a build.
3. **Never overwrite `[VERIFIED]` literature rows or human-written physical notes.** In `Append` and `Sync` modes, add beside existing verified content.
4. **Every pending item carries a stable ID** from the contract vocabulary (`E#`, `F#`, `T#`, `L#`, plus `[DATA_TBD]` and `[CITE_NEEDED]`), and every ID is synced to `paper/gap_backlog.md`.
5. **Do not start stage 05 on your own initiative.** Revision mutates the manuscript, so it starts only from an explicit user request. Stage 04 is read-only and may run when the user asks for a check.
6. **The audit must not inherit drafting context.** Run stage 04 in a fresh session or delegate it to an isolated subagent (`invoke_subagent` on Antigravity CLI, or `subagent` on Pi). Never run the audit inline in the session that just wrote the draft, and warn the user when such a review is biased.
7. **Stage 06 never edits prose.** Builds and comment extraction are mechanical.
8. **Global prose, discourse, and terminology hygiene.** Apply clean domain prose from stage 01 onward, with heavy gate checks running at stage 03 handoff, stage 04, and stage 05 `--pass 3`:
   - Follow `references/ane_pne_style_policy.md` §3–§4 for anti-AI-slop rules, verified ANE/PNE terminology, Given–New cohesion, full-paragraph topic sentences, precise connectors, and certainty conservation.
   - Follow `references/storytelling_and_naming_checklist.md` §5 to avoid cross-domain terminology collisions.

The full contract, including the repository layout, the Elsevier invariants, and the ID syntax, is in `references/manuscript-contract.md`. Copy it to `<paper repo>/AGENTS.md` when the repository has none, and fill its `[...]` fields once per manuscript.

## Stages

| Stage | Read | Mode | Output | Gate |
| :--- | :--- | :--- | :--- | :--- |
| 01 literature | `references/stages/01-lit.md` | `Init`, `Append` | `context/04_refs.bib`, `context/05_lit_matrix.md`, `lit/verify_queue.md` | a human flips `[UNVERIFIED]` to `[VERIFIED]` |
| 02 ground truth | `references/stages/02-context.md` | `Init`, `Sync` | `context/01_facts.md`, `02_equations.tex`, `03_results.md` | every number has a source path |
| 03 drafting | `references/stages/03-draft.md` | phase 0 intake, phase 1, phase 2 | `scope.md`, `outline.md`, `draft.md`, `gap_backlog.md` | scope confirmed, then human approval after the outline, then four sub-stages |
| 04 audit | `references/stages/04-audit.md` | `outline`, `draft`, `submission` | `review/_preflight.md`, `review/audit_report.md` | read-only, findings only |
| 05 revision | `references/stages/05-revise.md` | `--backfill`, `--pass 1`, `2`, `3` | patched `outline.md`/`draft.md`, `review/changelog_vN.md`, `submission/*` | `git diff` reviewed before commit |
| 06 build | `references/stages/06-docx.md` | docx, elsarticle, comments | `build/*.docx`, `build/*.tex`, `review/comments.md` | a Zero-TBD audit before the submission build |

After you load a stage file, read the domain references that stage names. Each stage file lists them.

## Running the bundled scripts

Scripts use the Python 3 standard library only, except `build_docx.sh`, which needs `pandoc` and `pandoc-crossref`. Call every script by absolute path, because the working directory is the paper repository:

```bash
BASE="<absolute directory of this skill, from the skill catalog>"
python3 "$BASE/scripts/preflight_check.py" paper/draft.md \
  --bib paper/context/04_refs.bib --backlog paper/gap_backlog.md \
  --mode draft --out paper/review/_preflight.md
bash "$BASE/scripts/build_docx.sh" paper/draft.md paper/build/draft_v1.docx
```

Check the toolchain once per session with `command -v pandoc pandoc-crossref pdftotext`. `pdftotext` comes from Poppler.

Keep these first-build asset behaviors in mind when running `build_docx.sh`:

- **Generated assets:** Neither `assets/ane_style_template.docx` nor `assets/elsevier-with-titles.csl` ships with the skill. On the first build, `build_docx.sh` generates the DOCX template via `scripts/make_ane_template.py` and attempts a one-time download of the Elsevier CSL (~5 KiB, CC BY-SA 3.0).
- **Sandbox and offline fallbacks:** When the skill directory is read-only, the script falls back to `<output_dir>/.paper-assets/` inside the paper repository. Without network access, it continues with Pandoc's default citation style and prints a warning.
- **Approval boundary:** Ask before writing generated assets into the skill directory or making network calls unless the user already approved it.

## Session mechanics

- **Working directory.** Start the agent (`agy` or `pi`) in the paper repository, at `~/dev/<area>/<project>/` for the four-zone layout. Writes to `logs/`, `results/`, and `paper/` then stay inside the workspace. Sibling solver repositories stay read-only even when the tool lets you read them.
- **Fresh-context audit.** Delegate to a fresh-context subagent (`invoke_subagent` with `TypeName: "self"` on Antigravity CLI, or `subagent` on Pi). The prompt carries only repository paths, the audit mode, and the audit request—no drafting history. A child run costs a model call, so name the cost and wait for the user to accept.
- **One stage at a time.** State the stage plan in one line and keep one stage in progress. A full pass spans several stages, so do not open the next stage before the current gate passes.
- **Deliverables.** Report the absolute path of each file the user must open: DOCX, LaTeX, and submission-pack files. Do not paste a compiled manuscript into the reply.
- **Reporting.** End each stage with the artifacts written, the quality gate result, and the single next action, replying in the user's language. Keep `paper/draft.md` in English. By default, write `paper/outline.md` as a concise single-language overview (Chinese-primary or English-primary) that keeps bilingual pairs for newly proposed and key domain concepts; produce a full bilingual paragraph storyboard only when explicitly requested.
- **Skill edits.** Both Antigravity CLI (`~/.gemini/config/skills.json`) and Pi (`~/.pi/agent/settings.json`) load this skill in place. Do not copy the skill to another directory; run `/reload` in Pi after editing.

## Dependencies

`pandoc`, `pandoc-crossref`, Poppler (`pdftotext`), and Python 3. Install on macOS with `brew install pandoc pandoc-crossref poppler`. The literature verifier (`bib_lookup_verify.py`) reaches OpenAlex and Crossref over the network (which requires unsandboxed/networked execution in sandboxed shells). Without network access, mark new records `[DOI_UNVERIFIED_OFFLINE]` and verify them later.
