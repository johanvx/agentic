# Poster Format Guides: Typst and PowerPoint

Read this reference when building or modifying a poster in Typst (`sci-propos-poster:0.3.0`) or PowerPoint (`powerpoint/posters/*.potx`).

## Typst: `sci-propos-poster` (0.3.0)

```typst
#import "@preview/sci-propos-poster:0.3.0": *

#show: poster.with(
  size: "a0",            // "a0-landscape", "a1", "48x36", "36x48", "16:9", or (width:, height:, columns:)
  title: [Second-Order Implicit Transport Solver Halves Runtime and Scales to 4 096 Cores],
  authors: [First Author#inst(1), Second Author#inst(2)],
  affiliation: [#inst(1)Institute of Computational Engineering · #inst(2)National HPC Center],
  // accent: rgb("#1E5631"), // optional primary semantic accent (titles & headings stay pure ink)
  // warn: rgb("#8C1D18"),   // optional warning semantic accent
  // column-rules: true,     // optional thin neutral vertical hairlines between columns
  // logos: image("logo.svg"),
  summary: [Locally conservative finite-volume BDF2 with AMG preconditioning attains exact order 2.00, cuts runtime by 2.3×, and holds 87% strong scaling at 4 096 cores.],
  qr: "https://example.org/paper",
  qr-caption: [Paper, data and code],
  contact: [First Author · author\@institution.edu],
  references: [[1] Doe & Smith, _J. Comput. Eng._ 48, 112–128 (2024).],
  acknowledgments: [Computing allocation provided by the National HPC Center.],
)

= 1. Motivation
Explicit time integration wastes compute cycles on stiff meshes where the
stability step falls orders of magnitude below the accuracy threshold.

= 2. Spatial Accuracy
#figure(
  image("convergence.svg", width: 100%),
  caption: [Measured $L_2$ error across four grid refinements ($32^2$ to $256^2$).],
)

#colbreak()

= 3. Parallel Scaling
#figure(
  image("scaling.svg", width: 100%),
  caption: [Strong-scaling efficiency from 256 to 4 096 cores ($1.2 times 10^7$ DOFs).],
)
```

- **Starter & example:** `typst init @preview/sci-propos-poster:0.3.0 my-poster`
  creates a clean starter file. See `examples/solver-benchmark/poster.typ` in
  `sci-propos` for an end-to-end A0 poster sharing vector plots (`figures.typ`)
  and optional `--input accent=... --input warn=...` with the talk and technical
  report.
- **Options (`poster/src/poster.typ`):**
  - Layout & grid: `size` (`"a0"` 2 cols, `"a0-landscape"` 3, `"a1"` 2,
    `"48x36"` 3, `"36x48"` 2, `"16:9"` 4, or `(width:, height:, columns:)`),
    `columns` (`auto`), `keep-sections` (`true` keeps each level-1 section in
    one column), `header-rule` (`auto` — shown when `summary == none`, or set
    `true`/`false` explicitly), `column-rules` (`false` default; `true` draws
    centered `0.8pt` scaled `#c4cbcf` vertical hairlines between grid columns).
  - Header & optional summary: `title`, `authors`, `affiliation`, `logos`
    (`none`; accepts single image or array, placed top right and omitted when
    `none`), `summary` (`none`; optional subtle takeaway strip with `#f5f6f7`
    fill and thin left rule).
  - Optional bottom band (omitted entirely when all fields are `none`): `qr`,
    `qr-caption` (`auto` prints the cleaned URL), `contact`, `references`,
    `acknowledgments`.
  - Look & typography: `lang` (`"en"` or `"zh-Hans"`), `style` (`"sans"`
    default or `"serif"`), `accent` (`none` pure black by default, or primary
    semantic `color` such as `rgb("#1E5631")`; titles & headings stay pure ink),
    `warn` (`none` or secondary warning `color` such as `rgb("#8C1D18")`),
    `table-style` (`"booktabs"` default or `"tinted"`), `code-inline-surface`
    (`false` default), `scale` (`auto`, area-scaled relative to A0), and font
    overrides (`font`, `cjk-font`, `code-font`, `math-font`).
- **Helpers (from `sci-propos-core:0.3.0`):** `cols(..., divider: true)`
  (side-by-side panels, hairline splits, and small multiples), `hrule`,
  `subhead(role:)`, `symbol-legend`, `hl(role:)`, `callout(role:)`, `source`,
  `annotate` (poster-weight direct call-out labels), `scale-to-fit`, `fit-logo`,
  `qr-code`, `inst`, `citet`, `citep`, `small`, `tiny`, `large`, `compact`,
  `vfill`, `hfill`. Use `#colbreak()` to force a new column. Native code blocks
  (and neutral inline monospace with unbroken `->`/`::`) and three-line or
  tinted tables work directly without wrapper helpers.
- **Zero-boilerplate compilation:** compile directly with
  `typst compile poster.typ` (cross-platform font fallback stacks require no
  font-detection shell flags).
- **One page, always:** content spilling onto page 2 triggers a visible
  overflow banner on page 2+. Verify `pdfinfo poster.pdf` reports `Pages: 1`
  for every size you plan to print.

## PowerPoint: Swiss-grid poster templates

`powerpoint/posters/` contains pure-Python generated Swiss-grid templates in
sans (`Arial` + `DengXian`) and serif (`Georgia` + `SimSun`):

- `poster-a0-sans.potx`, `poster-a0-serif.potx` — A0 portrait (841 × 1189 mm, 2 columns)
- `poster-48x36-sans.potx`, `poster-48x36-serif.potx` — 48 × 36 in landscape (3 columns)
- `poster-16x9-sans.potx`, `poster-16x9-serif.potx` — 48 × 27 in e-poster (4 columns)

### Using and rebuilding them

- The slide is sized at **full print dimensions**, so PowerPoint point sizes
  match printed sizes directly (e.g., 78 pt title, 40 pt headings, 28 pt body
  on A0). Print at 100%.
- All titles and section headings stay pure ink (`#141414`), matching Typst
  `sci-propos-poster`; `--accent` and `--warn` populate Theme Colors `accent1`
  and `accent4`. Pass `--lang zh-Hans` for localized CJK scaffolding with
  explicit East Asian font bindings (`DengXian` / `SimSun`), and
  `--column-rules` for thin vertical column hairlines.
- Header, thin structural rules, section text boxes, figure placeholders, and
  bottom band are plain shapes you can edit, move, or delete cleanly. Replace
  figure boxes with high-resolution vector/PNG plots (*Insert › Pictures*).
- Generate QR codes externally (e.g., via Typst's `qr-code` / `tiaoma` or a
  Python QR library) and insert them as images.
- Rebuild or validate in pure Python (no Node.js required):

```sh
cd powerpoint/source
uv run --with python-pptx python make_poster.py a0 ../posters/poster-a0-sans.potx
uv run --with python-pptx python make_poster.py 48x36 --style serif ../posters/poster-48x36-serif.potx
uv run --with python-pptx python make_poster.py 16:9 --lang zh-Hans --accent 1E5631 --warn 8C1D18 --column-rules ../posters/poster-16x9-zh.potx
python3 validate.py ../posters/*.potx
```

To build a poster programmatically from a `.potx`, open a copy with
`python-pptx` (switching `presentationml.template.main+xml` to
`presentationml.presentation.main+xml` in `[Content_Types].xml`) or adapt
`powerpoint/source/make_poster.py`.
