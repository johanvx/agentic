# PowerPoint Templates and LaTeX Beamer

Read this reference when building or porting a presentation in PowerPoint (`sci-propos` `.potx` templates) or LaTeX Beamer.

## PowerPoint: the `sci-propos` templates

`powerpoint/presentation-sans.potx` (`Arial` + `DengXian`, `Consolas`) and
`powerpoint/presentation-serif.potx` (`Georgia` + `SimSun`, `Consolas`) use
Office-native fonts and a pure-black minimalist theme by default (optional
single institutional color via `--accent <HEX>`).

Double-clicking either `.potx` opens to **one clean blank Title slide** backed
by **8 essential layouts** — zero tutorial slides to delete, zero title
underlines, and zero `[Logo]` placeholder boxes on the Slide Master:

1. **`Title`** — centered title, optional subtitle, author / institution / date
2. **`Title Split`** — left-aligned title and metadata with a right picture slot
3. **`Section`** — clean section number and large section title
4. **`Content`** — single crisp title over a full content canvas (text, chart, table, or image)
5. **`Content with Subtitle`** — title, concise takeaway line, and content canvas
6. **`Two Columns`** — balanced side-by-side columns for comparisons or figure + takeaways
7. **`Title Only`** — title over a completely open canvas for multi-panel figures or tables
8. **`Blank`** — empty white canvas

### Using them in PowerPoint

- Start on `Title` (or switch slide 1 to `Title Split` for an opening visual).
- Leave unused optional placeholders (such as Subtitle) empty — they do not
  render in slide show mode.
- Set the running footer once via *Insert › Header & Footer › Footer* and check
  *Don't show on title slide*. Slide numbers stay aligned at identical
  coordinates across numbered layouts.
- Native PowerPoint charts automatically inherit the template's Theme Colors:
  `ink` (or institutional `accent`) for Series 1, muted gray `#B2BBBE` for
  comparison Series 2, and high-contrast muted colors (`#1661AB`, `#C21F30`,
  `#806332`, `#1E9EB3`) for additional series.
- If an institution requires a running logo, paste it once on the Slide Master
  (*View › Slide Master*).
- If an external corporate template is mandatory, keep its master and apply
  the writing, data-ink, and zero-chrome rules from [SKILL.md](../SKILL.md) §5
  inside it.

### Building decks and rebuilding templates in pure Python

The entire PowerPoint toolchain is pure Python using `uv` and `python-pptx`
(no Node.js required):

**Rebuild or customize `.potx` templates** (pure black or institutional accent):

```sh
cd powerpoint/source
uv run --with python-pptx python make_template.py ../presentation-sans.potx
uv run --with python-pptx python make_template.py --style serif ../presentation-serif.potx

# Institutional single-color variant:
uv run --with python-pptx python make_template.py --accent 00561F ../presentation-custom.potx

# Validate XML well-formedness, 8-layout set, clean master, and slide-number geometry:
python3 validate.py ../presentation-sans.potx ../presentation-serif.potx
```

**Build a `.pptx` deck programmatically from a `.potx`:**

1. Copy the `.potx` to a temporary `.pptx` and replace
   `presentationml.template.main+xml` with
   `presentationml.presentation.main+xml` in `[Content_Types].xml` so
   `python-pptx` opens it cleanly.
2. Populate slide 1 (the starter `Title` slide) and add subsequent slides by
   matching `layout.name` (`"Section"`, `"Content"`, `"Content with Subtitle"`,
   `"Two Columns"`, `"Title Only"`, `"Blank"`).
3. Style native tables as booktabs three-line tables (top/bottom `1.5 pt` in
   `#141414`, header bottom `0.6 pt` in `#47484C`, no vertical borders,
   left-aligned labels, right-aligned numbers).
4. Validate with `python3 powerpoint/source/validate.py deck.pptx`, then export
   via `soffice --headless --convert-to pdf` and visually inspect rendered PNGs.

See `examples/solver-benchmark/build_talk_pptx.py` in `sci-propos` for a
complete working script covering all of these steps.

### Porting a Typst deck to PowerPoint

Keep titles, bullets, simple tables, and native charts editable in PowerPoint.
Insert complex vector figures or equations cropped from the Typst PDF at 300 dpi
(or high-resolution SVG/PNG). Recreate footnotes and source lines cleanly at
12–13 pt in `#5E616D`, copy all speaker notes, and record any deviations
(Office fonts, static rasterized equations).

## LaTeX Beamer (minimalist guidance)

- `\documentclass[aspectratio=169]{beamer}` with the default theme and
  `\setbeamertemplate{navigation symbols}{}`.
- Default to pure-black text (`#141414`) on white (`#ffffff`) with low-chroma
  neutral grays (`#47484C`, `#5E616D`); optionally set one institutional
  accent via `\setbeamercolor{structure}{fg=...}` for frame titles and section
  highlights only.
- Use `fontspec` (XeLaTeX / LuaLaTeX) with `Inter` or `Noto Sans` (and
  `Noto Sans SC` via `xeCJK` for Simplified Chinese).
- Keep a clean single-layer frame title with no decorative underline rules; add
  an optional `\framesubtitle{...}` in `#47484C` only when a subordinate
  takeaway line helps.
- Center the `[plain]` title frame and omit subtitles unless needed. For short
  talks, skip automatic `\AtBeginSection` divider frames; for longer talks,
  highlight only the current section cleanly.
- Footer: quiet right-aligned `\insertsectionhead` + fixed horizontal space +
  `\insertframenumber\,/\,\inserttotalframenumber` in tabular numerals; put
  backup slides after `\appendix` with `appendixnumberbeamer`.
- Use `booktabs` for three-line tables, `biblatex` `\footfullcite` for slide
  citations, `minted` (or clean `listings` on `#F5F6F7`) for code, `\note{...}`
  with `\setbeameroption{show notes on second screen=bottom}` for notes
  handouts. Avoid boxed `beamercolorbox` headers and colored side-stripe
  `tcolorbox` cards.
