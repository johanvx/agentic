# PowerPoint Templates and LaTeX Beamer

Read this reference when building or porting a presentation in PowerPoint (`sci-propos` `.potx` templates) or LaTeX Beamer.

## PowerPoint: the `sci-propos` templates

`powerpoint/presentation-sans.potx` (`Arial` + `DengXian`, `Consolas`) and
`powerpoint/presentation-serif.potx` (`Georgia` + `SimSun`, `Consolas`) use
Office-native fonts and enforce the three-zone layout:

- **Content zone:** all slide titles (`Title`, `Title Split`, `Section`,
  `Content`, `Content with Subtitle`, `Two Columns`, `Title Only`) and master
  `titleStyle` stay pure ink (`#141414`), even when `--accent` is passed.
- **Navigation zone (bottom-right):** `Slide Number` (`x = 492..912 pt,
  w = 420 pt, y = 506, h = 18`) stays unbolded muted gray (`#5E616D`, `12 pt`)
  with ample width for `section title + n / N`.
- **Identity zone (top-right logo + bottom-left footer/logo):** content slide
  titles default to `w = 744 pt` (`--logo-reserve 120`) so a top-right running
  logo pasted on the Slide Master never collides with long titles. The
  bottom-left `Footer` (`x = 48..468 pt, w = 420 pt, y = 506, h = 18`, `24 pt`
  gap to navigation) holds regular-weight institution/group text (`#5E616D` by
  default, or `--accent` when passed) — or stays empty so an independent second
  logo can be placed on the Slide Master.

Double-clicking either `.potx` opens to **one clean blank Title slide** backed
by **9 essential layouts** — zero tutorial slides to delete, zero default title
underlines, and zero `[Logo]` placeholder boxes on the Slide Master:

1. **`Title`** — centered title, optional subtitle, author / institution / date
2. **`Title Split`** — left-aligned title and metadata with a right picture slot
3. **`Section`** — clean section number and large section title
4. **`Content`** — single crisp title over a full content canvas (text, chart, table, or image)
5. **`Content with Subtitle`** — title, bold assertion lead (`17 pt` `#141414`), and content canvas
6. **`Two Columns`** — balanced side-by-side columns for comparisons or figure + takeaways
7. **`Two Columns Divided`** — borderless side-by-side columns separated by a centered `0.75 pt` `#C4CBCF` vertical hairline
8. **`Title Only`** — title over a completely open canvas for multi-panel figures or tables
9. **`Blank`** — empty white canvas

### Using them in PowerPoint

- Start on `Title` (or switch slide 1 to `Title Split` for an opening visual).
- Leave unused optional placeholders (such as Subtitle) empty — they do not
  render in slide show mode.
- Set the running bottom-left text once via *Insert › Header & Footer › Footer*
  and check *Don't show on title slide*. Slide numbers and footers stay aligned
  at identical coordinates across numbered layouts.
- Native PowerPoint charts automatically inherit the template's Theme Colors:
  `ink` (or `--accent`) for Series 1, muted gray `#B2BBBE` for comparison
  Series 2, and high-contrast muted colors (`#1661AB`, `#C21F30`, `#806332`,
  `#1E9EB3`) for additional series.
- For running logos, paste the institutional logo once in the top-right on the
  Slide Master (*View › Slide Master*, `x ≈ 792..912 pt`). If a separate
  lab/group logo belongs in the bottom-left, leave `Footer` blank and paste it
  in `x = 48..468 pt, y = 504..524 pt`.

### User-supplied templates and reference decks (highest priority)

When a presenter supplies an existing `.pptx` or `.potx` template together with
a reference example deck, that house style takes precedence over the default
`sci-propos` grayscale frame. Applying default grayscale or injecting extra
decorative boxes onto a house deck creates visual friction between the master
and slide content, so inspect the supplied template and sample before drafting
any slides.

- **Extract the visual contract from the sample deck:** check the reference
  deck's active accent colors, whether it avoids filled text cards, its table
  font-size floor, and its header and footer placement.
- **Keep the color and container inventory closed:** reuse only the accent
  colors established by the template and sample deck, avoiding any unapproved
  third semantic color on headings or diagrams. Leave plain bullet lists in
  open borderless columns instead of wrapping them in tinted rectangles or
  small gray annotation boxes.
- **Check mixed-language rendering in exported images:** during PNG visual
  inspection, verify that arrow or connector labels do not cross lines, tables
  do not collide with lower section headings, multi-line figure captions share
  consistent alignment, compound code operators such as `->` stay unbroken on
  one line, inline code identifiers stay neutral dark-ink monospace (not tinted
  with accent color), and CJK closing punctuation (`。`, `，`, `；`, `、`, `)`)
  never wraps onto a new line alone after an inline monospace run.

### Building decks and rebuilding templates in pure Python

The entire PowerPoint toolchain is pure Python using `python-pptx` (no Node.js
required). Prefer `uv`; in offline or restricted environments, fall back
directly to a local Python environment that already has `python-pptx` installed.

**Rebuild or customize `.potx` templates:**

```sh
cd powerpoint/source
uv run --with python-pptx python make_template.py ../presentation-sans.potx
uv run --with python-pptx python make_template.py --style serif ../presentation-serif.potx

# Two-color semantic & Simplified Chinese variant (tints theme accent1/accent4 + bottom-left Footer; titles stay #141414):
uv run --with python-pptx python make_template.py --lang zh-Hans --accent 1E5631 --warn 8C1D18 ../presentation-custom.potx

# Optional: adjust top-right title clearance (default 120 pt; 0 for full width) or add title hairline:
uv run --with python-pptx python make_template.py --logo-reserve 140 --title-rule ../presentation-wide-logo.potx

# Validate XML, 9 layouts, clean master, pure-ink titles, >= 16 pt body levels, and non-overlapping footer/nav geometry:
python3 validate.py ../presentation-sans.potx ../presentation-serif.potx

# Audit any built .pptx deck (empty placeholders, <16 pt non-footer text, unapproved colors, unresolved tokens, overlaps):
python3 validate.py --audit-deck --allowed-colors 1E5631,8C1D18 path/to/deck.pptx
```

**Build a `.pptx` deck programmatically from a `.potx`:**

1. Copy the `.potx` to a temporary `.pptx` and replace
   `presentationml.template.main+xml` with
   `presentationml.presentation.main+xml` in `[Content_Types].xml` so
   `python-pptx` opens it cleanly.
2. Populate slide 1 (the starter `Title` slide) and add subsequent slides by
   matching `layout.name` (`"Section"`, `"Content"`, `"Content with Subtitle"`,
   `"Two Columns"`, `"Two Columns Divided"`, `"Title Only"`, `"Blank"`).
3. Style native tables as booktabs three-line tables (top/bottom `1.5 pt` in
   `#141414`, header bottom `0.6 pt` in `#47484C`, no vertical borders,
   left-aligned labels, right-aligned numbers).
4. Validate and audit with `python3 powerpoint/source/validate.py --audit-deck deck.pptx`,
   then export via `soffice --headless --convert-to pdf` and visually inspect
   rendered PNGs.

See `examples/solver-benchmark/build_talk_pptx.py` in `sci-propos` for a
complete working script covering all of these steps.

### PowerPoint engineering pitfalls

- **Strip unused inherited layout placeholders from slide XML:** when adding
  slides programmatically from an institutional or custom `.pptx` master via
  `python-pptx`, unused empty body/content placeholders stay hidden in headless
  LibreOffice PDF export but appear as dashed `"单击此处编辑母版文本样式"` /
  `"Click to add text"` boxes overlapping slide text in PowerPoint edit view.
  Always remove unused placeholders from each slide's XML
  (`ph._element.getparent().remove(ph._element)`), keeping only populated
  placeholders (e.g., title), and assert `len(slide.placeholders)` in your
  build script.
- **Patch in place after manual presenter edits or review comments:** once a
  presenter manually tweaks a `.pptx` or adds review comments, load their
  latest saved file and patch only the affected shapes or slides into a new
  versioned copy rather than regenerating from scratch and wiping out their
  adjustments. When comments are present, extract both legacy parts and modern
  threaded parts (`ppt/comments/modernComment_*.xml`) before editing.
- **Configure fonts and sandbox profiles for headless LibreOffice:** on macOS
  and Linux, point `FONTCONFIG_FILE` to a temporary `fonts.conf` referencing
  installed Office or system CJK fonts so headless PDF/PNG line wrapping stays
  close to Microsoft PowerPoint. When a sandbox blocks writes to the default
  profile, pass an absolute profile URI via
  `-env:UserInstallation=file:///path/to/lo_profile`.
- **Prefer native editable OMML or high-DPI serif math:** author mathematical
  expressions as native PowerPoint OMML (`<a14:m><m:oMathPara>` using `Cambria
  Math`) where feasible; when rendering static serif math (Typst or `pdflatex`
  Computer Modern at 300+ dpi transparent PNG), render any accompanying
  `Symbol   Meaning` legend in the exact same math font paired with `Noto Sans
  CJK SC` (or matching body sans) at matched optical height.
- **Prevent `python-pptx` placeholder collapse:** when resizing a title
  placeholder inherited from a slide layout, **always set `left`, `top`,
  `width`, and `height` explicitly together**. Setting `width` alone on an
  inherited placeholder writes an incomplete `<a:xfrm>` that can zero out
  `height` and push the title off-canvas. Keep `left + width` clear of any
  top-right running logo.
- **Crop figures & set video posters:** before placing a high-resolution figure
  into a narrow column, crop redundant white margins to match the target
  container aspect ratio so the data stays legible. Whenever embedding video,
  explicitly supply the most informative keyframe as the poster image.
- **Toolchain fallback:** prefer `uv run --no-project --with python-pptx ...`,
  but in offline or sandboxed environments fall back cleanly to an existing
  local Python interpreter with `python-pptx` installed.

### Porting a Typst deck to PowerPoint

Keep titles, bullets, simple tables, native charts, and standard equations
(via OMML) editable in PowerPoint. Insert complex vector figures or
multi-layered equations cropped from the Typst PDF at 300 dpi (or
high-resolution SVG/PNG). Recreate bottom-left identity text and bottom-right
muted navigation cleanly at 12 pt, copy all speaker notes, and record any
deviations (Office fonts, static rasterized equations).

## LaTeX Beamer (minimalist guidance)

- `\documentclass[aspectratio=169]{beamer}` with the default theme and
  `\setbeamertemplate{navigation symbols}{}`.
- Enforce three-zone separation: keep content and frame titles pure black
  (`#141414`) with secondary text in `#47484C` on white (`#ffffff`). Reserve
  color for charts/data and, on external talks, an optional regular-weight
  institutional bottom-left footer or top-right logo.
- Use `fontspec` (XeLaTeX / LuaLaTeX) with `Inter` or `Noto Sans` (and
  `Noto Sans SC` via `xeCJK` for Simplified Chinese).
- Keep a clean single-layer topical frame title in the top-left (no decorative
  underline rules, no `Section: Subtitle` concatenation); add an optional
  `\framesubtitle{...}` in `#47484C` only when a subordinate takeaway line
  helps.
- Center the `[plain]` title frame and omit subtitles unless needed (for Chinese
  covers, omit `报告人：` and put bold name and date on two lines). For short
  talks, skip automatic `\AtBeginSection` divider frames.
- Footer: optional bottom-left regular-weight institution/group name (accent
  for external talks, `#5E616D` or omitted for internal talks) or independent
  second logo; quiet bottom-right unbolded `#5E616D` `\insertsectionhead` +
  fixed horizontal space + `\insertframenumber\,/\,\inserttotalframenumber` in
  tabular numerals. Put backup slides after `\appendix` with
  `appendixnumberbeamer`.
- Use `booktabs` for three-line tables, `biblatex` `\footfullcite` for slide
  citations, `minted` (or clean `listings` on `#F5F6F7`) for code, `\note{...}`
  with `\setbeameroption{show notes on second screen=bottom}` for notes
  handouts. Avoid boxed `beamercolorbox` headers and colored side-stripe
  `tcolorbox` cards.
