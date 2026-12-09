# Poster Format Guides: Typst and PowerPoint

Read this reference when building or modifying a poster in Typst (`sci-propos-poster`) or PowerPoint (`poster-*.potx`).

## Typst: `sci-propos-poster`

```typst
#import "@preview/sci-propos-poster:0.1.0": *

#show: poster.with(
  size: "a0",            // "a0-landscape", "a1", "48x36", "36x48", "16:9"
  title: [A \$120 optical sensor records storm-driven river turbidity within 5 % of a laboratory instrument],
  authors: [#ph[First Author]#inst(1), #ph[Second Author]#inst(2)],
  affiliation: [#inst(1)#ph[Department, University] · #inst(2)#ph[Organization]],
  graphic: image("site.jpg", width: 100%),
  points: ([Weekly samples miss the storms], [The reading is linear to 1000 NTU], [Six months within 5 %]),
  qr: "https://example.org/paper",
  qr-caption: [Paper, data and code],
  contact: [#ph[Name] · #ph[email\@example.org]],
  references: [[1] Author, title, journal (year).],
  acknowledgments: [#ph[Funding agency, grant number.]],
  logos: image("logos.svg", height: 40mm),
)

= Weekly samples miss the storms that carry most of the sediment
Between storms, the river runs near 20 NTU; weekly samples land on quiet days [1].
#figure(image("storms.svg", width: 100%), caption: [One month of turbidity.])
```

- `typst init @preview/sci-propos-poster:0.1.0 my-poster` starts from a
  template whose comments say what each part needs. The repository's
  `examples/river-sensor/poster.typ` is a complete poster built from a
  talk's figures, in three sizes from one source.
- **Options:** `size`, `columns`, `title`, `authors`, `affiliation`,
  `graphic`, `points`, `orient` (`"band"` or `"column"`; `auto` follows the
  orientation), `qr`, `qr-caption`, `contact`, `references`,
  `acknowledgments`, `logos`, `keep-sections` (each section in one
  column; default on), `lang`, `style`, `primary`, `scale`, font overrides.
- **Helpers:** `highlights(..)`, `message(msg, body)`, `annotate` (call-outs
  with poster-weight lines), `two-columns`, `code-panel`, `qr-code`,
  `credit`, `ph`, `inst`. `#colbreak()` forces a new column.
- **Enlarging slide figures:**
  `scale(170%, reflow: true, figure-content)`, with some space above when
  the figure's axis title sits above its box.
- **One page, always:** too much content spills onto a second page that
  carries a red flag. Check `pdfinfo poster.pdf` shows one page, for every
  size you will print.
- Fonts: pass `--input fonts="$(typst fonts | paste -sd, -)"` to avoid
  warnings; Noto fonts must be installed.

## PowerPoint: the poster templates

`powerpoint/posters/` holds `poster-a0-*.potx` (A0 portrait, two
columns), `poster-48x36-*.potx` (landscape, three columns) and
`poster-16x9-*.potx` (e-poster, four columns), each in sans and serif.

- The slide **is** the poster at full size: type sizes are the printed
  ones. Print at 100 %.
- Title, authors and affiliation are placeholders; sections, highlights,
  gray picture boxes and the bottom band are ordinary shapes to edit, move
  or delete. Replace each gray box with a picture (Insert › Pictures).
- Replace the QR code (it points to example.org) and the logo box. Make QR
  codes elsewhere (Typst's tiaoma package, for instance); PowerPoint can't.
- The speaker notes repeat the size ladder and the checks.
- Building in code: open the `.potx` with `python-pptx` (switch its content
  type to a presentation), or adapt `source/build_poster.js`.
