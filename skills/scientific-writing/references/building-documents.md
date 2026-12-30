# Building Documents (LaTeX, Word, Typst, and Submission Porting)

Read this reference when compiling documents in LaTeX, Microsoft Word, or Typst (`sci-propos-writing` 0.2.0), or when porting an approved Typst or Markdown draft into a venue's submission format. Verify tool availability before running build commands, and report honestly whenever a compiler, template, or visual renderer is unavailable.

## General Format Policy

- **Preserve native project formats:** if the user already has a `.tex`, `.docx`, or `.md` project, edit it in its native format rather than converting it silently.
- **Locale and language defaults:** default scientific manuscripts to English (`lang: "en"`), and honor the user's requested deliverable language (built-in `sci-propos` templates support both `en` and `zh-Hans`).
- **Scratch workspace and Python tooling:** place temporary build artifacts and rendered preview images in a project-local scratch folder (such as `tmp/`). For Python helpers, check that `uv` is on `PATH` and run via `uv run --no-project ...`; if `uv` is missing, inform the user and stop rather than falling back silently.

## LaTeX

Use the project's or venue's class file, bibliography style, and build command (`latexmk`, `pdflatex`, `xelatex`, or `lualatex`). Preserve existing preamble macros, labels, and citation keys, and keep diffs minimal.

- For standalone technical reports without a journal class, use standard `article` or `report` classes with three-line `booktabs` tables and vector graphics.
- Inspect compilation logs for undefined references, missing citations, missing figures, and overfull boxes before reporting success. Use a LaTeX linter when available.

## Microsoft Word (`.docx`)

When revising an existing `.docx`, work on a copy and preserve its native styles rather than rebuilding from scratch. For a journal, use the venue's Word template. For new reports, the `sci-propos` repository provides three pure-Python generated Word templates using Office-native fonts (`Cambria` + `SimSun` for body, `Calibri` + `DengXian` for headings, `Consolas` for code) and pure-black defaults:

| Template | Paper | Language |
|---|---|---|
| `word/report-en.dotx` | A4 (2.5 cm margins) | English (`en`) |
| `word/report-en-letter.dotx` | US Letter (1 in margins) | English (`en`) |
| `word/report-zh.dotx` | A4 (2.5 cm margins) | Simplified Chinese (`zh-Hans`, 2-char first-line indent, CJK spacing) |

Start from the matching `.dotx` or build via `python-docx` (`uv run --no-project --with python-docx ...`) on a copy of it, applying its native styles:

- **Core text and metadata:** `Normal` (10.5 pt, justified), `Body Flush`, `Title` (19 pt), `Subtitle` (12.5 pt), `Document Meta` (9.5 pt), `Byline`, `Summary Heading`.
- **Headings:** `Heading 1`–`Heading 3` (14 / 12 / 10.5 pt) bind to OOXML automatic multi-level numbering (`1`, `1.1`, `1.1.1`) and populate Word's automatic Table of Contents—do **not** type heading numbers manually. Use `Unnumbered Heading` for References or Acknowledgments.
- **Equations and tables:** `Equation` provides centered and right-aligned tab stops (`Tab`, equation, `Tab`, `(1)`). `Three-Line Table` applies booktabs rules with repeating header rows across page breaks. Keep `Caption` (with `Caption Label`) below figures and above tables.
- **Other styles and headers:** `Bibliography`, `Code`, `List Bullet`, `List Number`. Headers and footers use `different first page` so the running title and centered page number start on page 2.

To rebuild templates or generate an optional single-accent institutional variant from a `sci-propos` checkout:

```sh
cd word/source
uv run --with python-docx python make_template.py ../report-en.dotx
uv run --with python-docx python make_template.py --paper us-letter ../report-en-letter.dotx
uv run --with python-docx python make_template.py --lang zh-Hans ../report-zh.dotx
uv run --with python-docx python make_template.py --accent 00561F ../report-en-accent.dotx
```

Hand off tracked changes, comment-heavy reviews, or complex `.docx` XML work to the `docx` skill when available.

## Typst Drafting (`sci-propos-writing` 0.2.0)

Use Typst for fast drafting, mathematical typesetting, vector graphics, and visual preview. Do **not** submit a Typst manuscript unless the venue explicitly accepts Typst sources; port the approved draft to LaTeX or Word before submission.

```typst
#import "@preview/sci-propos-writing:0.2.0": *

#show: report.with(
  lang: "en",
  kind: [Technical Report],
  doc-id: [TR-2026-04],
  version: [v1.0],
  title: [Verification and Scaling of a Second-Order Implicit Transport Solver],
  authors: ([Author One], [Author Two]),
  affiliation: [Department, Institution],
  running-header: [TR-2026-04 · Implicit Transport Solver],
  summary: [Concise summary stating scope, method, quantitative findings, and qualified conclusions.],
  keywords: [finite volume, implicit time integration, verification],
)

= Introduction
...
#show: appendix
= Raw Data
...
#bibliography("refs.bib", style: "ieee")
```

### Document functions and options

- **Document functions:**
  - `report`: `kind`, `doc-id`, `version`, `title`, `subtitle`, `authors`, `affiliation`, `date`, `logo`, `summary`, `summary-title`, `keywords`, `toc`, `title-page`, `running-header` (`auto` reuses `title`).
  - `paper`: `title`, `authors` (`([Ada#inst(1)], ...)`), `affiliations`, `correspondence`, `date`, `abstract`, `keywords`, `columns: 1 | 2`, `running-header`.
  - `memo`: high-density engineering brief (`to`, `from`, `cc`, `date`, `subject`, `doc-id`, `logo`, `note`, `numbered: false` by default).
  - `letter`: modern flush-left English block style and standard Simplified Chinese formal letter layout (`sender`, `recipient`, `date`, `subject`, `salutation`, `closing`, `signature`, `signature-image`, `enclosures`, `cc`, `logo`).
  - `#show: appendix`: starts each top-level heading on a new page as `Appendix A: Title` (localized automatically when `lang: "zh-Hans"`) and numbers figures, tables, and equations as `A-1` and `(A-1)`.
- **Common options:** `lang` (`"en"` default, or `"zh-Hans"`), `style` (`"serif"` default, or `"sans"`), `heading-style` (`"sans"` default, or `"serif"`), `paper` (`"a4"` with 2.5 cm margins, or `"us-letter"` with 1 in margins), `size` (`10.5pt`), `justify` (`true` by default, with English hyphenation), `numbered` (`true` for `report`/`paper`, `false` for `memo`/`letter`), `accent` (`none` pure black by default, or one institutional `color` such as `rgb("#00561F")`), and font overrides (`font`, `heading-font`, `cjk-font`, `code-font`, `math-font`).
- **Helpers from `sci-propos-core:0.2.0`:** `cols` (multi-column grids and small multiples), `hl` (explicit emphasis), `callout` (understated emphasis block), `source` (quiet attribution below figures or tables), `annotate` (direct callouts on figures), `fit-logo`, `qr-code`, `inst`, `citet`, `citep`, `small`, `tiny`, `large`, `compact`, `vfill`, `hfill`. Native code blocks and three-line tables (with tabular numerals) work directly without wrappers.
- **Starter and compilation:** `typst init @preview/sci-propos-writing:0.2.0 my-report` creates a starter skeleton; compile directly with `typst compile main.typ` (cross-platform font fallbacks require no font-detection flags). See `examples/solver-benchmark/report.typ` and `writing/tests/smoke/` in a local `sci-propos` checkout for end-to-end examples.
- **Local package installation:** `sci-propos-writing:0.2.0` is not on Typst Universe yet. If missing, locate a local `sci-propos` checkout and ask the user before running `./scripts/install-local.sh` (which symlinks `core/`, `presentation/`, `writing/`, and `poster/` into Typst's local `preview/sci-propos-<name>/0.2.0/` folder on macOS/Linux, or copy/symlink into `%APPDATA%\typst\packages\preview\sci-propos-<name>\0.2.0\` on Windows). If no checkout is found, ask for it or build from the rules in this skill and state so explicitly.

## Other Formats

For Markdown or Google Docs, apply the same writing and formatting rules in the document's native format without silent format conversion.

## Porting an Approved Draft to Submission Format

When moving an approved Typst or Markdown draft into a journal's LaTeX or Word submission template, follow five steps:

1. **Collect venue requirements:** obtain the venue's LaTeX class or Word template, bibliography style, word/page limits, and disclosure checklist. Record them in `SUBMISSION.md` and never invent a template.
2. **Freeze content:** lock verified claims, numbers, units, equations, figure captions, labels, citation keys, and author order before porting.
3. **Rebuild structure cleanly:** place frozen content into the venue template rather than relying on lossy automated converters.
4. **Build and visually inspect every page:** compile to PDF, render pages to PNG when visual inspection is supported using `pdftoppm -r 60 -png doc.pdf tmp/p` (for Word, convert a copy first with `soffice --headless --convert-to pdf`), and compare the rendered PDF against the approved draft for equations, figures, tables, references, page limits, anonymization, and required statements.
5. **Report verification scope honestly:** list exact build commands run, pages visually inspected (or state explicitly if visual inspection could not run), and any unresolved template gaps. Do not submit files on the user's behalf.
