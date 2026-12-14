# Building Documents (LaTeX, Word, Typst, and Submission Porting)

Read this reference when building or compiling a document in LaTeX, Word, Typst (`sci-propos-writing` 0.2.0), or porting a Typst draft to a venue's submission format.

## LaTeX

Use the project's class, bibliography style, and build command. Keep the existing
preamble, macros, labels, and citation keys. Do not convert an existing `.tex`
project to another format. For a journal, use its class and style files. For a
report, use `article` or `report` with the project's packages. Compile with the
project's command (`latexmk`, `pdflatex`, `xelatex`, or `lualatex`) and report
missing references, figures, and build errors. Edit the `.tex` file in place and
keep the diff small. If a LaTeX linter is available, use it.

## Word

The `sci-propos` repository provides three pure-Python generated Word templates
with Office-native fonts (`Cambria` + `SimSun` for body, `Calibri` + `DengXian`
for headings, `Consolas` for code) and pure-black defaults:

| Template | Paper | Language |
|---|---|---|
| `word/report-en.dotx` | A4 (2.5 cm margins) | English |
| `word/report-en-letter.dotx` | US Letter (1 in margins) | English |
| `word/report-zh.dotx` | A4 (2.5 cm margins) | Simplified Chinese (2-char first-line indent, CJK spacing) |

Start from the matching `.dotx`, or build with `python-docx` (through
`uv run --no-project --with python-docx ...`) on a copy of it, using its styles:

- **Core text & metadata:** `Normal` (10.5 pt, justified), `Body Flush`,
  `Title` (19 pt), `Subtitle` (12.5 pt), `Document Meta` (9.5 pt), `Byline`,
  `Summary Heading`.
- **Headings:** `Heading 1–3` (14 / 12 / 10.5 pt) are bound to OOXML automatic
  multi-level numbering (`1`, `1.1`, `1.1.1`) and work with Word's automatic
  Table of Contents — do **not** type heading numbers manually. Use
  `Unnumbered Heading` for References or Acknowledgments.
- **Equations & tables:** `Equation` provides centered and right-aligned tab
  stops (`Tab`, equation, `Tab`, `(1)`). `Three-Line Table` applies booktabs
  rules with repeating header rows across page breaks. Keep `Caption` (with
  `Caption Label`) below figures and above tables.
- **Other styles:** `Bibliography`, `Code`, `List Bullet`, `List Number`.
- **Headers/footers:** configured with `different first page`, so the running
  title and centered page number begin on page 2.

To rebuild or generate an optional single-color institutional variant:

```sh
cd word/source
uv run --with python-docx python make_template.py ../report-en.dotx
uv run --with python-docx python make_template.py --paper us-letter ../report-en-letter.dotx
uv run --with python-docx python make_template.py --lang zh-Hans ../report-zh.dotx
uv run --with python-docx python make_template.py --accent 00561F ../report-en-accent.dotx
```

Use the `docx` skill when available for tracked changes, comments, and complex
layouts. For a journal, use its Word template and keep its styles. To revise an
existing `.docx`, work on a copy and keep its existing styles; do not rebuild
from scratch.

## Typst: `sci-propos-writing` (0.2.0)

Typst is a drafting and preview format here. It is fast for equations, vector
figures, and layout. Do not submit a Typst manuscript unless the venue
explicitly accepts it; port the approved draft to LaTeX or Word before
submission.

```typst
#import "@preview/sci-propos-writing:0.2.0": *

#show: report.with(
  kind: [Technical Report],
  doc-id: [TR-2026-04],
  version: [v1.0],
  title: [Verification and Scaling of a Second-Order Implicit Transport Solver],
  authors: ([Author One], [Author Two]),
  affiliation: [Department, Institution],
  running-header: [TR-2026-04 · Implicit Transport Solver],
  summary: [Concise summary stating scope, method, quantitative findings, and conclusions.],
  keywords: [finite volume, implicit time integration, verification],
)

= Introduction
...
#show: appendix
= Raw Data
...
#bibliography("refs.bib", style: "ieee")
```

### Document functions

- **`report`**: `kind`, `doc-id`, `version`, `title`, `subtitle`, `authors`,
  `affiliation`, `date`, `logo`, `summary`, `summary-title`, `keywords`, `toc`,
  `title-page`, `running-header` (`auto` reuses `title`).
- **`paper`**: `title`, `authors` (`([Ada#inst(1)], ...)`), `affiliations`,
  `correspondence`, `date`, `abstract`, `keywords`, `columns: 1 | 2`,
  `running-header`.
- **`memo`**: high-density engineering brief (`to`, `from`, `cc`, `date`,
  `subject`, `doc-id`, `logo`, `note`, `numbered: false` by default).
- **`letter`**: clean modern flush-left English block style (ideal for journal
  cover letters and formal correspondence) and standard Simplified Chinese
  layout (`sender`, `recipient`, `date`, `subject`, `salutation`, `closing`,
  `signature`, `signature-image`, `enclosures`, `cc`, `logo`).
- **`#show: appendix`**: starts each top-level heading on a new page as
  `Appendix A: Title` (`附录 A　标题`) and numbers figures, tables, and
  equations as `A-1` and `(A-1)`.

### Common options and helpers

- **Common options:** `lang` (`"en"` or `"zh-Hans"`), `style` (`"serif"`
  default, or `"sans"`), `heading-style` (`"sans"` default, or `"serif"`),
  `paper` (`"a4"` with 2.5 cm margins, or `"us-letter"` with 1 in margins),
  `size` (`10.5pt`), `justify` (`true` by default, with English hyphenation),
  `numbered` (`true` for `report`/`paper`, `false` for `memo`/`letter`),
  `accent` (`none` pure black by default, or any single `color` such as
  `rgb("#00561F")`), and font overrides (`font`, `heading-font`, `cjk-font`,
  `code-font`, `math-font`).
- **Helpers from `sci-propos-core:0.2.0`:** `cols` (multi-column grids and
  small multiples), `hl` (explicit emphasis), `callout` (understated emphasis
  block for key equations or findings), `source` (quiet attribution below a
  figure or table), `annotate` (direct call-outs on figures), `fit-logo`,
  `qr-code`, `inst`, `citet`, `citep`, `small`, `tiny`, `large`, `compact`,
  `vfill`, `hfill`. Native code blocks and three-line tables (with tabular
  numerals) work directly without wrapper functions.
- **Starter & examples:** `typst init @preview/sci-propos-writing:0.2.0 my-report`
  creates a clean starter skeleton. See `examples/solver-benchmark/report.typ`
  and `writing/tests/smoke/` in the `sci-propos` repository for end-to-end
  examples (`report`, `paper`, `memo`, and `letter`).
- **Zero-boilerplate compilation:** compile directly with `typst compile main.typ`.
  Cross-platform font fallback lists (`Libertinus Serif`, `Inter` / `Noto Sans`,
  `Noto Serif SC` / `Noto Sans SC`, `Noto Sans Mono` / `DejaVu Sans Mono`,
  `New Computer Modern Math`) require no font-detection command-line flags.

## Other formats

Markdown or Google Docs: apply the same rules with the document's own tools. Edit
a file the user gave in its own format; don't convert it.

## From draft to submission

Typst is a drafting format. LaTeX and Word are the submission formats unless the
venue says otherwise. Before submission:

1. Ask for the venue's LaTeX class or Word template, bibliography style, and
   submission checklist. Record them in `SUBMISSION.md`. Do not invent a template.
2. Freeze the content: claims, numbers, equations, figure captions, labels,
   citations, author order.
3. Port the approved draft into the venue template. Do not trust a lossy
   conversion. Rebuild the structure in the template and preserve the content.
4. Build and render every page. Compare the final PDF with the approved draft:
   equations, figures, tables, references, page limits, anonymization, required
   statements.
5. Report differences and unresolved template gaps. Do not submit.
