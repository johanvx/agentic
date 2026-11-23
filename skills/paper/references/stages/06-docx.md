# Stage 06 — DOCX build, `elsarticle` export, and advisor review sync

**Read when** `paper/draft.md` or `paper/outline.md` is ready for Word, or an advisor-reviewed `.docx` must return its comments and tracked changes to structured Markdown.

Stage 06 is a deterministic publishing and review-sync I/O engine. It bridges `paper/draft.md` (or `paper/outline.md`) as the Single Source of Truth (SSOT) to two targets: Microsoft Word `.docx` for advisor comments and ANE/PNE submission, and Elsevier `elsarticle` `.tex`.

## Rules

1. **Pure I/O — never mutate prose.** Do not edit manuscript arguments, equations, or numbers inside `paper/draft.md`. Compilation and comment extraction are strictly mechanical. Hand every manuscript edit to stage 05. Advisor feedback returns through stage 06 and stage 05, never by editing a build.
2. **Native equations and three-line tables.** Always compile through Pandoc, `pandoc-crossref`, and `make_ane_template.py --postprocess`. That chain converts LaTeX math into native, editable Word OMML equation objects, never raster images. It resolves cross-references (`@fig:`, `@tbl:`, `@eq:`, `@sec:`), and it renders every table as an academic three-line table (三线表).
3. **Line-number toggle discipline.** Default to no line numbers, because a clean left margin keeps routine advisor Word commenting readable. Enable `--line-numbers` only for pre-submission or line-referenced review builds, and always remind the author to check Elsevier Editorial Manager's preview PDF for double line numbers.
4. **Complete comment and tracked-change capture.** When you ingest an advisor-reviewed `.docx`, extract both sidebar comments (`C#`) and inline tracked changes (`TC#`, from `w:ins` and `w:del`). Include items inside tables, with their enclosing section headings and surrounding paragraph anchors.
5. **A missing binary is a hard stop.** If `pandoc` or `pandoc-crossref` is absent, report the missing binary and the `brew install` command, then stop. Do not substitute an approximate DOCX build, and do not claim native equations.

Read `references/docx_workflow_notes.md` for Elsevier CSL, the crossref prefixes, and `elsarticle` export details.

## Inputs

| Input | Path | Role |
| :--- | :--- | :--- |
| Manuscript source | `paper/draft.md` | SSOT for modes A and C |
| Outline | `paper/outline.md` | Alternate input for an advisor sign-off build |
| BibTeX | `paper/context/04_refs.bib` | Citations; if absent, the build runs without `--citeproc` |
| Advisor review | `paper/review/*.docx` | Required for mode B |
| DOCX template | `<skill base dir>/assets/ane_style_template.docx` | Ships with the skill |
| CSL style | `<skill base dir>/assets/elsevier-with-titles.csl` | Ships with the skill |

Writes stay named: `paper/build/*.docx`, `paper/build/*.tex`, `paper/review/comments.md`. Write no other file inside the paper repository.

## Execution in Pi

The paper repository is the working directory, so every repository path above resolves there. Start Pi in that repository before a stage 06 command.

Pi reports this skill's absolute directory in the skill catalog entry. Call each script by that absolute path with the `bash` tool, and set `BASE` once per session:

```bash
BASE="<absolute directory of the paper skill, as Pi reports it>"
bash "$BASE/scripts/build_docx.sh" paper/draft.md paper/build/draft_v1.docx
```

The build reads `assets/ane_style_template.docx` and `assets/elsevier-with-titles.csl` inside the skill directory. Neither file ships with the skill. The first build generates the reference template with `make_ane_template.py` and downloads the Elsevier CSL, about 5 KiB under CC BY-SA 3.0, from the citation-style-language repository. Both writes land inside the skill directory, so ask before the first build unless the user already approved it. Without network access the build continues with the Pandoc default citation style and prints a warning.

Check the toolchain once per session:

```bash
command -v pandoc pandoc-crossref pdftotext
```

`build_docx.sh` runs `set -euo pipefail`, so a failed Pandoc call exits non-zero. Read the exit code and the stderr tail before you report success.

When `pandoc` or `pandoc-crossref` is missing, stop and report the missing binary with the fix:

```bash
brew install pandoc pandoc-crossref
```

Do not substitute an approximate DOCX build, and do not claim native equations.

## Modes

Modes A and C read the SSOT and write a build. Mode B reads a build and writes review Markdown. No mode edits prose.

| Mode | Trigger | Output |
| :--- | :--- | :--- |
| A build DOCX | "compile", "make the Word file", "advisor copy" | `paper/build/<name>.docx` |
| B extract comments | An advisor returns a commented `.docx` | `paper/review/comments.md` |
| C `elsarticle` export | "LaTeX version", "submit as `.tex`" | `paper/build/<name>.tex` |

### Mode A — Build deliverable DOCX

```bash
# Advisor review build: single column, 1.5 spacing, three-line tables, no line numbers
bash "$BASE/scripts/build_docx.sh" paper/draft.md paper/build/draft_v1.docx

# Submission review build: adds continuous line numbers
bash "$BASE/scripts/build_docx.sh" paper/draft.md paper/build/draft_submit.docx --line-numbers

# Outline build for advisor sign-off
bash "$BASE/scripts/build_docx.sh" paper/outline.md paper/build/outline_v1.docx
```

The script compiles through Pandoc, then post-processes three-line tables and the optional line numbers. It regenerates a missing template. It attempts a one-time CSL download, then falls back to the built-in citation style when that download fails. With the shipped assets, neither fallback fires.

### Mode B — Extract advisor comments and tracked changes

```bash
python3 "$BASE/scripts/extract_comments.py" \
  paper/review/draft_v1_advisor.docx \
  --out paper/review/comments.md
```

The script uses only the Python 3 standard library. It reads `word/comments.xml` and `word/document.xml`, traverses body paragraphs and tables, and prints the comment and tracked-change counts.

### Mode C — Export Elsevier `elsarticle` LaTeX

```bash
bash "$BASE/scripts/build_docx.sh" paper/draft.md paper/build/manuscript_elsarticle.tex --elsarticle
```

The export is standalone and uses `--natbib` and `\bibliographystyle{elsarticle-num}`. An output path that ends in `.tex` selects mode C even without the flag.

## Procedure

### A — Build DOCX

1. Confirm the input Markdown exists. Check that `paper/context/04_refs.bib` is present, because a missing bibliography drops the citations.
2. Run the mode A command. Pass `--bib <path>` only when the bibliography lives outside `paper/context/`.
3. Read stdout and stderr. Report every `Could not find citation` and `Could not find image` warning, every unresolved cross-reference, and every Pandoc warning.
4. Confirm the output path and size, and report the `line_numbers` value that the script prints.
5. When line numbers are on, deliver the Editorial Manager reminder.

### B — Extract comments and tracked changes

1. Locate the advisor-reviewed `.docx`, usually under `paper/review/`.
2. Run `extract_comments.py` into `paper/review/comments.md`.
3. Summarize the counts of `C#` comments and `TC#` tracked changes, grouped by section. Pre-triage each item as Class A (editorial or logic) or Class B (physics or new runs), and flag every Class B item.
4. Recommend the next step. The author reviews `paper/review/comments.md`, optionally adds inline `<!-- AI: ... -->` directives in `paper/draft.md`, then runs stage 05 `--pass 1` (or `--pass 2`).
5. Do not resolve a comment inside the build. Resolution edits `paper/draft.md` under stage 05.

### C — `elsarticle` export

1. Confirm `paper/draft.md` passed stage 04 in `submission` mode with zero remaining placeholders.
2. Run the mode C command.
3. Remind the author to copy `paper/context/04_refs.bib` and the referenced figure files beside the `.tex` file before `pdflatex` + `bibtex`, or before upload to Overleaf or Editorial Manager.
4. Compile locally only when TeX Live or MacTeX is installed.

## Quality gate

Check every row before you report the stage complete. Report a `FAIL` line for each row that does not hold.

| Check | Pass condition |
| :--- | :--- |
| Prose untouched | `git diff paper/draft.md` is empty after the stage |
| Equations | Display and inline math are OMML objects, not images |
| Tables | Every table is a 三线表: three rules, no vertical lines, no inner gridlines |
| Cross-references | No literal `@fig:`, `@tbl:`, `@eq:`, or `@sec:` text remains |
| Citations | No `Could not find citation` warning, and `04_refs.bib` was found |
| Images | No `Could not find image` warning, and every figure path resolved |
| Line numbers | Off for advisor builds, on only with `--line-numbers`, and the Editorial Manager reminder was delivered |
| Comment capture | Counts of `C#` and `TC#` reported, grouped by section, Class B items flagged |
| LaTeX export | `\documentclass[preprint,12pt]{elsarticle}`, `\citep{}` and `\citet{}` present, `\bibliographystyle{elsarticle-num}` set |
| Submission build | Stage 04 `submission` mode reported zero remaining placeholders |
| Files | Only `paper/build/*` and `paper/review/comments.md` were written |

## Next stage

- After mode A: the author opens the DOCX and sends it to the advisor. Return here for mode B when the reviewed file comes back.
- After mode B: stage 05 `--pass 1` (or `--pass 2`) resolves the comments against `paper/draft.md`. Rebuild with mode A afterwards.
- After mode C: stage 05 `--pass 3` assembles `paper/submission/`, then the final submission build.
- When an advisor item needs new physics or new runs, run stage 02 `Sync` before stage 05.

End the stage in one message: the artifacts written, the quality gate result, and the single next action.
