# Building Documents (LaTeX, Word, Typst, and Submission Porting)

Read this reference when compiling documents in LaTeX, Microsoft Word, or Typst (`sci-propos-writing` 0.3.0), or when porting an approved Typst or Markdown draft into a venue's submission format. Verify tool availability before running build commands, and report honestly whenever a compiler, template, or visual renderer is unavailable.

## General Format Policy

- **Preserve native project formats:** if the user already has a `.tex`, `.docx`, or `.md` project, edit it in its native format rather than converting it silently.
- **Locale and language defaults:** default scientific manuscripts to English (`lang: "en"`), and honor the user's requested deliverable language (built-in `sci-propos` templates support both `en` and `zh-Hans`).
- **Scratch workspace and Python tooling:** place temporary build artifacts and rendered preview images in a project-local scratch folder (such as `tmp/`). For Python helpers, check that `uv` is on `PATH` and run via `uv run --no-project ...`; if `uv` is missing, inform the user and stop rather than falling back silently.

## LaTeX

Use the project's or venue's class file, bibliography style, and build command (`latexmk`, `pdflatex`, `xelatex`, or `lualatex`). Preserve existing preamble macros, labels, and citation keys, and keep diffs minimal.

- For standalone technical reports without a journal class, use standard `article` or `report` classes with three-line `booktabs` tables and vector graphics.
- Inspect compilation logs for undefined references, missing citations, missing figures, and overfull boxes before reporting success. Use a LaTeX linter when available.

## Microsoft Word (`.docx`)

When revising an existing `.docx`, work on a copy and preserve its native styles rather than rebuilding from scratch. For a journal, use the venue's Word template. For new reports, the `sci-propos` repository provides three pure-Python generated Word templates using Office-native fonts (`Cambria` + `SimSun` for body, `Calibri` + `DengXian` for headings, `Consolas` for code) and near-black body text (`#141414`):

| Template | Paper | Language |
|---|---|---|
| `word/report-en.dotx` | A4 (2.5 cm margins) | English (`en`) |
| `word/report-en-letter.dotx` | US Letter (1 in margins) | English (`en`) |
| `word/report-zh.dotx` | A4 (2.5 cm margins) | Simplified Chinese (`zh-Hans`, 2-char first-line indent, CJK spacing) |

`python-docx` 1.2.0 rejects `.dotx` files passed directly to `Document()` because their `[Content_Types].xml` declares `wordprocessingml.template.main+xml`, and simply renaming `.dotx` to `.docx` leaves that content type unchanged. Choose the route matching your template:

- **Customized or venue `.dotx` template (retains all custom styles and numbering):** either create a new document from the `.dotx` in Word and save it as `.docx`, or work headlessly on a copy by rewriting `wordprocessingml.template.main+xml` to `wordprocessingml.document.main+xml` in `[Content_Types].xml` before opening the `.docx` copy with `python-docx`.
- **Stock `sci-propos` templates:** the v0.3.0 generator writes either a native `.docx` (for direct `python-docx` editing) or a `.dotx` depending on the output suffix. From the `sci-propos` checkout, run one command into a fresh path (adding `--accent 1E5631 --warn 8C1D18` for optional restrained two-color semantic accents while titles and headings stay pure ink):

```sh
uv run --no-project --with python-docx python word/source/make_template.py tmp/report-en.docx
uv run --no-project --with python-docx python word/source/make_template.py --paper us-letter tmp/report-en-letter.docx
uv run --no-project --with python-docx python word/source/make_template.py --lang zh-Hans tmp/report-zh.docx
python3 word/source/validate.py tmp/report-en.docx
```

Open the `.docx` with `Document(path)`, replace the sample content, and save the draft separately. Reopen or validate the saved `.docx` with `python3 word/source/validate.py` to verify XML, heading numbering (`word/numbering.xml`), pure-ink headings, required styles, and table headers before rendering. If a Chinese preview renders missing glyphs as empty squares, inspect the fonts visible to the renderer and retry with an available CJK fallback in a temporary profile, preserving document styles and disclosing any font substitutions.

- **Core text and metadata:** `Normal` (10.5 pt, justified), `Body Flush`, `Title` (19 pt), `Subtitle` (12.5 pt), `Document Meta` (9.5 pt), `Byline`, `Summary Heading`.
- **Headings:** `Heading 1`–`Heading 3` (14 / 12 / 10.5 pt) bind to OOXML automatic multi-level numbering (`1`, `1.1`, `1.1.1`) and populate Word's automatic Table of Contents—do **not** type heading numbers manually. Use `Unnumbered Heading` for References or Acknowledgments.
- **Equations and tables:** `Equation` provides centered and right-aligned tab stops (`Tab`, equation, `Tab`, `(1)`). `Three-Line Table` applies booktabs rules with fixed full-width geometry. For new tables, mark the header row (`<w:tblHeader/>`) to repeat across page breaks as in the sample table. Keep `Caption` (with `Caption Label`) below figures and above tables.
- **Other styles and headers:** `Bibliography`, `Code`, `Inline Code` (neutral dark-ink `Consolas`), `Callout`, `Callout Warning` (light `#F5F6F7` shading + thin 1.5 pt left border), `List Bullet`, `List Number`. Headers and footers use `different first page` so the running title and centered page number start on page 2.

Hand off tracked changes, comment-heavy reviews, or complex `.docx` XML work to the `docx` skill when available.

## Typst Drafting (`sci-propos-writing` 0.3.0)

Use Typst for fast drafting, mathematical typesetting, vector graphics, and visual preview. Do **not** submit a Typst manuscript unless the venue explicitly accepts Typst sources; port the approved draft to LaTeX or Word before submission.

```typst
#import "@preview/sci-propos-writing:0.3.0": *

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
State the objective and scope here.

#show: appendix
= Raw Data
Describe the supporting data here.
```

For a cited report, supply a bibliography file, cite its keys in the text, and add `#bibliography("refs.bib", style: "ieee")` where the references belong, confirming that every citation resolves.

### Document functions and options

- **Document functions:**
  - `report`: `kind`, `doc-id`, `version`, `title`, `subtitle`, `authors`, `affiliation`, `date`, `logo`, `summary`, `summary-title`, `keywords`, `toc`, `title-page`, `running-header` (`auto` reuses `title`).
  - `paper`: `title`, `authors` (`([Ada#inst(1)], ...)`), `affiliations`, `correspondence`, `date`, `abstract`, `keywords`, `columns: 1 | 2`, `running-header`.
  - `memo`: high-density engineering brief / ADR (`to`, `from`, `cc`, `date`, `subject`, `doc-id`, `status`, `summary`, `logo`, `note`, `numbered: false` by default).
  - `letter`: modern flush-left English block style and standard Simplified Chinese formal letter layout (`sender`, `recipient`, `date`, `subject`, `salutation`, `closing`, `signature`, `signature-image`, `enclosures`, `cc`, `logo`).
  - `#show: appendix`: starts each top-level heading on a new page as `Appendix A: Title` (localized automatically when `lang: "zh-Hans"`) and numbers figures, tables, and equations as `A-1` and `(A-1)`.
- **Common options:** `lang` (`"en"` default, or `"zh-Hans"`), `style` (`"serif"` default, or `"sans"`), `heading-style` (`"sans"` default, or `"serif"`), `paper` (`"a4"` with 2.5 cm margins, or `"us-letter"` with 1 in margins), `size` (`10.5pt`), `justify` (`true` by default, with English hyphenation), `numbered` (defaults to `true` for `report` and `paper` and `false` for `memo`, omitted for `letter`), `accent` (`none` for the pure-black default, or primary semantic `color` such as `rgb("#1E5631")`; headings always stay pure ink), `warn` (`none` or secondary warning `color` such as `rgb("#8C1D18")`), `table-style` (`"booktabs"` default or `"tinted"`), `code-inline-surface` (`false` default), and font overrides (`font`, `heading-font`, `cjk-font`, `code-font`, `math-font`).
- **Helpers from `sci-propos-core:0.3.0`:** `cols(..., divider: true)` (multi-column grids, small multiples, and hairline-divided splits), `hrule`, `subhead(role:)`, `symbol-legend`, `hl(role:)` (primary or warning semantic emphasis), `callout(role:)` (understated emphasis or warning block), `source` (quiet attribution below figures or tables), `annotate` (direct callouts on figures), `fit-logo`, `qr-code`, `inst`, `citet`, `citep`, `small`, `tiny`, `large`, `compact`, `vfill`, `hfill`. Native code blocks (and neutral inline monospace with unbroken `->`/`::`) and three-line or tinted tables (with tabular numerals) work directly without wrappers.

### Verify the build

For a new project, run `typst init @preview/sci-propos-writing:0.3.0 my-report`, then compile with `typst compile main.typ` inside `my-report`. Inspect font warnings and rendered text, especially for CJK content, and disclose any font substitutions. See `examples/solver-benchmark/report.typ` and `writing/tests/smoke/` in a local `sci-propos` checkout for end-to-end examples.

Preserve an existing project's version pin. For a missing package or a manifest version mismatch, check the resolved `writing/typst.toml` and `core/typst.toml` against the actual `#import` statements (a versioned symlink for an older release can fail if it points to a newer checkout). Use a matching checkout or a project-local package path (`--package-local-path`). Because `scripts/install-local.sh` replaces user-level package entries for all four `sci-propos` packages, obtain user approval before running it.

## Other Formats

For Markdown or Google Docs, apply the same writing and formatting rules in the document's native format without silent format conversion.

## Porting an Approved Draft to Submission Format

When moving an approved Typst or Markdown draft into a journal's LaTeX or Word submission template, follow five steps:

1. **Collect venue requirements:** obtain the venue's LaTeX class or Word template, bibliography style, word/page limits, and disclosure checklist. Record them in `SUBMISSION.md` and never invent a template.
2. **Freeze content:** lock verified claims, numbers, units, equations, figure captions, labels, citation keys, and author order before porting.
3. **Rebuild structure cleanly:** place frozen content into the venue template rather than relying on lossy automated converters.
4. **Build and visually inspect every page:** compile to PDF, render pages to PNG when visual inspection is supported using `pdftoppm -r 60 -png doc.pdf tmp/p` (for Word, convert a copy first with `soffice --headless --convert-to pdf`), and compare the rendered PDF against the approved draft for equations, figures, tables, references, page limits, anonymization, and required statements.
5. **Report verification scope honestly:** list exact build commands run, pages visually inspected (or state explicitly if visual inspection could not run), and any unresolved template gaps. Do not submit files on the user's behalf.
