# Visual Style, Sizes, Geometry, and Layout

Read this reference when designing slide layouts, checking typography/contrast, or building slides from scratch.

## Palette and type

- One primary color (default `#00561F`) for titles, highlighted section
  names, bullets, emphasis, links and the footer's section name.
  Near-black text (`#141414`). Gray `#6E6E6E` for labels and inactive
  sections; `#505050` for footnotes; `#3C3C3C` for slide
  numbers. A hairline (`luma(205)`) under titles. White background, no
  gradients, shadows or decoration.
- **Every text color keeps at least 4.5:1 contrast on white**, so people
  with weaker sight can read it from the back of the room. Don't use
  lighter grays for text.
- **Sans by default** for slides, as AE recommends (Noto Sans in Typst,
  Calibri in PowerPoint). Serif on request (Noto Serif, Cambria). Code in
  Noto Sans Mono or Consolas. Chinese in Noto Sans/Serif SC or TC (DengXian
  or SimSun in PowerPoint).
- Placeholders are green text in square brackets: `[Presenter name]`. This
  editing color is an exception to the uniform title-metadata rule for final content.

## Sizes

On the standard 16:9 page. Never enlarge the page to fit content; split the
slide.

| Element | Typst (474 pt high) | PowerPoint (540 pt high) |
|---|---|---|
| Slide title, bold, primary | 28 pt | 32 pt |
| Lead line, medium, near-black | 22 pt | 25 pt |
| Body, call-outs | 20 pt (18–24) | 23 pt |
| Code | 15 pt (dense listings down to 12) | 17 pt |
| Side-card text | 17 pt | 19.4 pt |
| Outline: section names | 26 pt | 29.6 pt |
| Footnote references | 13 pt | 14.8 pt |
| Footer: section (primary, medium) and number | 14 pt | 16 pt |
| Title page: title / optional subtitle | 34 / 22 pt | 38.8 / 25 pt |
| Title page: presenter, affiliation, date | 20 pt | 22.8 pt |

## Geometry (Typst page 841.89 × 473.56 pt; PowerPoint × 960 / 841.89)

- Side margins 40 pt. Show the small header logo on content, outline and
  section pages by default. `logo-on: "content"` omits it on outline, section
  and closing pages. `"title-closing"` keeps it on conclusion, contact and
  closing pages. `none` disables it. Use `show-logo: false` for one slide.
  Small monochrome marks suit `"all"` or `"content"`. Detailed multicolor
  crests usually suit `"title-closing"` or `none`. Configure title-page logos
  independently with `title-logos`.
- Title level with the logo, ending at y ≈ 49; hairline at y = 58; the
  lead follows at once. With `section-label: "top"` the band keeps room for
  the label: hairline at y = 80.
- Evidence fills the space below the lead and above any footnotes, centered
  vertically. Space goes between elements, not into wide margins.
- Footer: the locator "2 Results   5 / 7" sits at the bottom right. A fixed
  gap replaces the dot. The section is primary and the number dark gray.
  Section and content pages use the same number position. Footnotes sit at the
  bottom left with their rule, in a separate vertical region above the footer.
  Long references wrap before the page counter. No credit line sits below them.

## Layout

- **At most two columns.** The usual exceptions are a three-box pipeline
  and a row of map tiles or cards.
- **Every slide fits one page.** The PDF page count must equal the planned
  slides plus pause steps; an extra page means overflow.
- Columns start at the same top. Captions sit right under their picture.
  Plot legends never cover data.
- **Code panels:** light gray (`#F6F6F6`), syntax highlighting on, lines
  never wrap. A label above a panel (`Typst`, `Output`) is small, bold and
  gray.
- **Tables:** three-line style (rules above and below the header and at the
  end; on slides the top and bottom rules 2 pt, the one under the header
  0.6 pt, so the difference shows on screen too), no vertical lines, bold
  header.
- **Screenshots:** full window, as large as the slide allows, no border by
  default. Missing images show a placeholder with their expected path.
- **Cards:** a frame on one side only (solid for note, definition, intro;
  dashed for recap; dotted for reminder), filled with the primary color at
  95 % lightness.
