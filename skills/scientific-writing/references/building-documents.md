# Building Documents (LaTeX, Word, Typst, and Submission Porting)

Read this reference when building or compiling a document in LaTeX, Word, Typst (`sci-propos-writing`), or porting a Typst draft to a venue's submission format.

## LaTeX

Use the project's class, bibliography style, and build command. Keep the existing
preamble, macros, labels, and citation keys. Do not convert an existing `.tex`
project to another format. For a journal, use its class and style files. For a
report, use `article` or `report` with the project's packages. Compile with the
project's command (`latexmk`, `pdflatex`, `xelatex`, or `lualatex`) and report
missing references, figures, and build errors. Edit the `.tex` file in place and
keep the diff small. If a LaTeX linter is available, use it.

## Word

Start from `sci-propos-report.dotx`, or build with `python-docx` (through
`uv run --no-project --with python-docx ...`) on a copy of it, using its styles: Normal, Title, Subtitle, Document
Kind, Byline, Summary Heading, Heading 1–3, Caption with Caption Label,
Three-Line Table, Bibliography, Code, Placeholder. Type heading numbers;
keep captions below figures and above tables. Use the `docx` skill when available
for tracked changes, comments, and complex layouts. For a
journal, use its Word template and keep its styles. To revise an existing
`.docx`, work on a copy and use its existing styles. Do not rebuild the document
from scratch.

## Typst: `sci-propos-writing`

Typst is a drafting and preview format here. It is fast for equations, figures,
and layout. Do not submit a Typst manuscript unless the venue explicitly accepts
it. Port the approved draft to LaTeX or Word (see below).

```typst
#import "@preview/sci-propos-writing:0.1.0": *
#show: report.with(
  kind: [Laboratory report],
  title: [Heat Transfer from a Heated Cylinder in Cross-Flow],
  authors: ([#ph[Author one]], [#ph[Author two]]),
  affiliation: [#ph[Course] · #ph[University]],
  summary: [What was done, how, what was found (with numbers), and what it means.],
  lang: "en", style: "serif", paper: "a4",
)
= Introduction
...
#show: appendix
= Raw Data
...
#bibliography("refs.bib", style: "chicago-author-date")
```

- **`report`**: `kind`, `title`, `subtitle`, `authors`, `affiliation`,
  `date`, `summary`, `summary-title`, `keywords`, `toc`, `title-page`,
  `numbered`.
- **`memo`**: `to`, `from`, `cc`, `date`, `subject`, `kind`, `note`
  (footer), `numbered` (off).
- **`letter`**: `sender`, `recipient`, `date`, `place` (French), `subject`,
  `salutation`, `closing` (`auto` per language; two lines in Chinese),
  `signature`, `signature-image`, `enclosures`, `cc`.
- **`paper`**: `title`, `authors` (with `inst(1)`), `affiliations`,
  `correspondence`, `date`, `abstract`, `keywords`.
- **Common options:** `lang` (`en`, `fr`, `zh-Hans`, `zh-Hant`), `style`
  (`serif` default, `sans`), `paper` (`a4`, `us-letter`), `size` (11 pt),
  `justify` (English ragged, French and Chinese justified), `primary` (the
  accent color of placeholders and links; green by default), font
  overrides.
- **`#show: appendix`** starts appendices: each on a new page as "Appendix
  A: Title", figures A-1. Figures and tables are referenced with labels
  (`@fig:nu` gives "Figure 1"); tables get the three-line style.
- `typst init @preview/sci-propos-writing:0.1.0 my-report` starts from a
  report template whose comments list what each section needs. The
  package's `gallery/` has a letter, memo report, lab report and paper in
  each language.
- Fonts: pass `--input fonts="$(typst fonts | paste -sd, -)"` to avoid
  warnings; Noto fonts must be installed.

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
