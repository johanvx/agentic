# PowerPoint Templates and LaTeX Beamer

Read this reference when building or porting a presentation in PowerPoint (`sci-propos` `.potx` templates) or LaTeX Beamer.

## PowerPoint: the sci-propos templates

`powerpoint/presentation-sans.potx` and `presentation-serif.potx` have one
master and 21 layouts: Title, Title with Image, Outline, Outline Map,
Section, Section with Image, Title and Content, Title and Content with
Footnotes, Two Content, Picture with Call-outs, Code and Output, Content with Aside, Step, Title Only,
Conclusion, Contact, Closing, Thank You, Focus, Black and Blank. Their style
guide is a short AE talk with notes on every slide.

### Using them

Start a deck from the template, then:

- open with the Title layout (centered) or Title with Image;
- replace `Header logo` on the Slide Master and `Title logo` on the title
  layouts independently. Use the `finish.py` title-logo options for a group.
- type the short title and the lead into their placeholders; the lead
  doesn't shrink, so a third line means a shorter sentence;
- set the footer locator with Insert › Header & Footer › Footer ("2
  Results"), per part. Keep the fixed gap before the number.
- use Title and Content with Footnotes for a slide with source notes. Its
  evidence area ends at 388 pt, and two reference lines end at 441 pt. The
  reference text never shrinks. For a conclusion or custom layout, set
  `addFootnote`'s `y` and `bottom` around the existing content.
- keep short status labels such as `Illustrative data` directly below their
  evidence. Do not restore detached credit lines.
- copy outlines, call-outs, cards and the three-line table from the style
  guide; edit native charts by double-clicking them;
- leave empty placeholders alone: they don't show in the slide show;
- make QR codes elsewhere and insert them as pictures.

Fonts come with Office (Calibri or Cambria, Consolas, DengXian or SimSun).
For Traditional Chinese, change the theme fonts or rebuild with
`SP_CJK=Hant`. If a company template is required, keep its look and apply
the writing rules ([SKILL.md](../SKILL.md) §5) inside it.

### Building decks in code

Two ways:

- `python-pptx`: open the `.potx`, switch its content type back to a
  presentation, delete the style-guide slides, add slides by layout name;
- `pptxgenjs` with `source/style.js` (layouts and helpers such as `addTitle`,
  `addCallout`, `addCard`, `addCode`, `outlineRuns`, `footnoteRef`,
  `addFootnote`, `addEvidenceLabel`), then
  `uv run --no-project finish.py raw.pptx deck.pptx --theme theme.json --total` (or `python3 finish.py ...` if no `uv` project applies).

`powerpoint/README.md` gives the rebuild commands and `finish.py` options.
`pptxgenjs` quirks to remember: put `fontSize` on runs, not on placeholder
options; put paragraph options and `align` on every run of a multi-run
paragraph; text `margin` is in points, `rectRadius` in inches.

`python-pptx` doesn't copy a layout's footer and slide-number placeholders
into new slides: copy them from the layout yourself, or the deck has no
numbers and no locator. Run `powerpoint/source/validate.py` after builds to
check slide-to-layout indices, types and geometry.

### Porting a Typst deck

Keep text, lists, outlines and simple tables native. Insert rendered outputs
(formulae, plots) as pictures cropped from the Typst PDF at 300 dpi. Recreate
each numbered footnote and its marker. Copy the notes. List the deviations:
Office fonts, pictures instead of native objects, a static total.

## LaTeX Beamer (guidance)

- `\documentclass[aspectratio=169]{beamer}`, the default theme, no
  navigation symbols, the primary color via `\setbeamercolor`, Noto through
  `fontspec` (XeLaTeX or LuaLaTeX).
- Short frame title, then the lead as the first line of the frame body at
  22/20 of the body size, in medium weight.
- Section pages: `\AtBeginSection{\begin{frame}\tableofcontents[currentsection]\end{frame}}`.
  Show section names without explanatory paragraphs.
- Center the title frame `[plain]` and omit its subtitle by default. Use
  `biblatex`'s `\footfullcite` for full numbered references. Use
  `\insertsectionhead` before a fixed gap and
  `\insertframenumber/\inserttotalframenumber`. Keep that footer at one
  position on content and section pages. Put backup slides after `\appendix`
  with `appendixnumberbeamer`.
- `minted` for code (`[fragile]` frames), `booktabs` for tables,
  `tcolorbox` with `borderline west` for cards, `\note{…}` for notes, and
  `\setbeameroption{show notes on second screen=bottom}` for a notes
  handout.
