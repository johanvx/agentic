# Typst: `sci-propos-presentation` (0.2.0)

Read this reference when building, editing, or compiling a Typst/Touying presentation with `sci-propos-presentation:0.2.0`.

## Minimal deck

```typst
#import "@preview/sci-propos-presentation:0.2.0": *

#show: presentation-theme.with(
  title: [Second-Order Implicit Transport Solver],
  author: [Author One and Author Two],
  institution: [Institute of Computational Engineering],
  date: datetime.today(),
  // Pure-grayscale content + external institutional identity footer:
  // footer-left: auto,
  // footer-left-color: rgb("#00561F"),
  // Or independent top-right and bottom-left logos:
  // logo: image("univ-logo.svg"),
  // logo-on: "content",
  // footer-left: image("lab-logo.svg"),
  section-slides: false,
)

#title-slide()
#speaker-note[Open by stating the bottleneck: explicit time steps shrink quadratically with mesh refinement.]

#outline-slide()

= Formulation

== Governing equation and discrete conservation
#cols(ratios: (1.25fr, 1fr), align: left + horizon)[
  $ frac(partial u, partial t) + nabla dot bold(F)(u) = nabla dot (D nabla u) + S(bold(x), t) $

  #callout(title: [Conservation property])[
    Interface fluxes cancel identically across interior faces ($< 10^(-15)$).
  ]
][
  - Second-order cell-centered finite volume
  - Implicit BDF2 time integration
  - GMRES with Chebyshev-smoothed AMG#footnote[Doe & Smith, _J. Comput. Eng._ 48, 112–128 (2024).]
]

= Verification

== Strong scaling to 4 096 cores
#lead[AMG maintains 87% efficiency as subdomain size shrinks]
#cols(ratios: (1.2fr, 1fr), align: left + horizon)[
  #image("scaling.svg", width: 100%)
][
  #table(
    columns: 3,
    align: (left, right, right),
    table.header([Solver], [Iters], [Solve (s)]),
    [Block Jacobi], [312], [14.80],
    [ILU(0)], [118], [6.20],
    [AMG], [31], [1.92],
  )
  #source[256-core reference ($1.2 times 10^7$ DOFs).]
]

#closing-slide(title: [Summary], contact: [author\@institution.edu])[
  - Second-order accuracy ($p = 2.00$) verified across four grid levels.
  - Wall-clock runtime cut by $2.3 times$ relative to explicit RK4.
  - Strong scaling holds at $87%$ on 4 096 cores.
]

#show: appendix
== Backup: solver tolerances and hardware
- IEEE-754 double precision; relative GMRES residual $10^(-10)$.
```

`typst init @preview/sci-propos-presentation:0.2.0 my-talk` starts from a clean
template. See `examples/solver-benchmark/talk.typ` in `sci-propos` for a
complete end-to-end deck with pure-black, `--input accent=00561F`, and
`--input handout=notes` builds.

## Three-zone usage patterns in Typst

- **Pure-grayscale content + colored external identity footer (recommended for
  external talks):** leave `accent: none` (so titles, headings, and outline
  anchors stay pure ink `#141414`), and set
  `footer-left: auto` (or `[核芯课题组]`) with
  `footer-left-color: rgb("#00561F")`. Note: passing `accent: rgb("#...")` at
  theme level still tints titles and outline anchors for backward
  compatibility, so keep `accent: none` whenever you want strictly grayscale
  content.
- **Internal talks:** leave `footer-left: none` (default) or set
  `footer-left: auto` with default `footer-left-color: "muted"`.
- **Two distinct logos (top-right + bottom-left):** pass the institutional logo
  to `logo: image("univ.svg")` (with `logo-on: "content"` or `"all"`) and pass
  the separate group/lab logo to `footer-left: image("lab.svg")`. Any
  `footer-left` graphic taller than `16 pt` is automatically aspect-ratio
  scaled via `fit-logo` to `16 pt` so it aligns cleanly with the muted
  bottom-right navigation (`section + n / N`) without overflowing the bottom
  margin.

## Theme options

Misspelled options fail fast at compile time (`reject-unknown`).

| Option | Default | Notes |
|---|---|---|
| `aspect-ratio` | `"16-9"` | `"16-9"` or `"4-3"` |
| `lang` | `"en"` | `"en"` or `"zh-Hans"` |
| `style` | `"sans"` | `"sans"` or `"serif"` |
| `accent` | `none` | Pure black (`#141414`) by default, or a single `color` (tints titles/outline anchors; keep `none` for pure-grayscale content) |
| `font`, `cjk-font`, `code-font`, `math-font` | `auto` | Override individual font roles |
| `math-align` | `center` | `center`, `left`, or `right` |
| `base-size`, `title-size`, `lead-size`, `code-size` | `19pt`, `auto` | Global type scale (`auto` scales proportionally from `base-size`) |
| `slide-level` | `2` | `2` (`= Section`, `== Slide`) or `3` (adds `== Subsection`, `=== Slide`) |
| `section-slides` | `true` | `false` skips automatic section divider slides |
| `outline-style` | `"parts"` | `"parts"` (numbered list) or `"thesis"` (subsections + dotted leaders + slide numbers) |
| `numbering` | `(section: true, subsection: true, title: false)` | Toggle section, subsection, and slide-title numbering |
| `section-label` | `"footer"` | `"footer"` (muted gray beside `n / N`), `"top"`, or `none` |
| `title-rule` | `false` | Optional thin horizontal rule below slide titles |
| `content-align` | `horizon` | Default body alignment (`horizon` or `top`) |
| `count-title` | `true` | Count the title slide (number hidden; slide 2 shows `2 / N`) |
| `logo` | `none` | Optional top-right header/title logo (`image("logo.svg")`); omitted cleanly when `none` |
| `title-logos` | `auto` | Reuses `logo`, or accepts content, an array, or `(items:, layout:, fit:, size:, columns:, gutter:)` |
| `logo-on` | `"title-only"` | `"title-only"`, `"content"`, `"all"`, or `none` |
| `footer-left` | `none` | Optional bottom-left identity text (`auto` reuses `institution`) or independent logo (auto-fits to `16pt` max height) |
| `footer-left-color` | `"muted"` | `"muted"` (`#5E616D`), `"accent"`, or any Typst `color` (e.g., `rgb("#00561F")`) |
| `handout` | `auto` | `false`, `true` (no pause steps), `"notes"` (slide above notes), or `--input handout=...` |
| `title`, `subtitle`, `author`, `institution`, `date`, `extra` | `none` | Direct metadata shorthands (`config-info(...)` also works and takes precedence if passed) |

## Slides and helpers

- **Slides:**
  - `title-slide(title:, subtitle:, author:, authors:, institution:, institutions:, date:, extra:, image:, logos:, show-logo:, align:)`: centered by default; pass `image:` for a clean left-metadata / right-visual split.
  - `outline-slide(title:, style:)`: section overview in `"parts"` or `"thesis"` style.
  - `= Section`: inserts an automatic section divider when `section-slides: true`.
  - `== Title` or `slide(title:, align:, section-label:, text-size:, show-logo:, logo-role:, show-footer-left:, page-number:, count:, repeat:, setting:, composer:)[...]`: content slide; place optional `#lead[...]` at the top level of the body.
  - `focus-slide[...]` — high-contrast statement slide on solid ink (or `accent`) background.
  - `closing-slide(title:, lead:, contact:, qr:, qr-size:, qr-caption:, show-logo:)[...]` — unified ending slide: renders a summary/conclusion page when `title`, `lead`, or body is given, or a minimal centered thank-you/Q&A slide when omitted.
  - `empty-slide(count:, show-logo:, show-footer-left:, page-number:, align:)[...]` — full-canvas slide with no title band (`show-footer-left: auto` follows `page-number`).
  - `bibliography-slide(title:, bib:, style:, full:, size:)` — references slide (pass `bib: read("refs.bib")`).
  - `#show: appendix` — starts backup slides excluded from the main slide total.
- **Helpers (from `sci-propos-core:0.2.0` and `presentation`):**
  - Layout & sizing: `cols(..bodies, ratios:, gutter:, align:)` (2-column splits and multi-column small multiples), `remaining(size => ...)`, `scale-to-fit(body, width:, height:)`, `vfill`, `hfill`.
  - Visuals & attribution: `annotate(figure, (x:, y:, dx:, dy:, label:), ..)`, `source[...]`, `fit-logo(item, height:, width:)`, `qr-code(url, size:, caption:)`.
  - Emphasis & citations: `hl[...]` (accent semibold when `accent` is set, bold ink otherwise), `callout(title:, fill:, rule:)[...]`, `footcite(<key>)`, `citet`, `citep`, `inst(..n)`.
  - Text rhythm: `small`, `tiny`, `large`, `compact(spacing:)[...]`.
  - Native `#raw` code blocks and `#table(...)` are styled automatically (neutral `#f5f6f7` surface, booktabs three-line rules, tabular numerals) with no wrapper helper needed.

## Building and pitfalls

- **Zero-boilerplate compilation:** run `typst compile main.typ` directly. No
  wrapper scripts, no `files:` callback, and no font-detection shell pipeline
  are needed; cross-platform font fallback stacks are built into
  `sci-propos-core:0.2.0`. Pass `--input handout=notes` for a notes handout, or
  wire `--input accent=00561F` as shown in `examples/solver-benchmark/talk.typ`.
- **Pitfalls to avoid:**
  - **Scope `#set` / `#show` rules:** a top-level `#set` inside a slide leaks
    into every later slide. Scope locally with `#[ #set text(17pt); ... ]`,
    `slide(text-size: 17pt)[...]`, or `slide(setting: body => { ... })`.
  - **Top-level `#lead[...]`:** `compose` lifts `#lead[...]` beneath the title
    only when it sits at the top level of the slide body (not nested inside
    `cols` or a `grid`).
  - **Dynamic remaining height:** `layout` sees the full slide body; use
    `remaining(size => ...)` or `scale-to-fit(...)` to fit content into the
    remaining vertical space.
  - **Keep slides within one page:** overflow silently creates an extra PDF
    page. Verify page count with `pdfinfo deck.pdf` and inspect rendered PNGs.
