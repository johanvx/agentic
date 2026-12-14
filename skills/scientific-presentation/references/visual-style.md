# Visual Style, Sizes, Geometry, and Layout

Read this reference when designing slide layouts, checking typography and contrast, or building slides from scratch.

## Palette and color discipline

Default to **pure-black minimalist ink on white paper**, paired with Lettepa
low-chroma neutral grays (`core/src/config.typ`). An optional single
institutional `accent` color (for example `accent: rgb("#00561F")` in Typst or
`--accent 00561F` in PowerPoint) may be enabled sparingly for slide titles,
active outline/section anchors, links, and explicit `#hl[...]` callouts — never
for body text, bold/italic emphasis, or tinted card backgrounds.

| Token | Hex | Role & contrast on white |
|---|---|---|
| `paper` | `#ffffff` | Slide background |
| `ink` | `#141414` | Body text, bold, italic, default headings (~18.5:1) |
| `secondary` | `#47484c` | Optional leads, captions, secondary metadata (~9.1:1) |
| `muted` | `#5e616d` | Page numbers, footnotes, `#source`, list markers (~6.2:1) |
| `subtle` | `#b2bbbe` | Comparison/control chart series, inactive outline items |
| `rule` | `#c4cbcf` | Thin structural dividers (when enabled) |
| `surface` | `#f5f6f7` | Native code blocks and understated `callout` fill |

**Categorical chart palette** (restrained, high-contrast series on white):
- Series 1: ink (`#141414`) or institutional `accent`
- Comparison baseline: `subtle` (`#b2bbbe`)
- Additional series: `#1661ab` (deep blue), `#c21f30` (crimson), `#806332`
  (bronze/ochre), `#1e9eb3` (cyan-blue), `#12aa9c` (teal).

All text tokens (`ink`, `secondary`, `muted`) exceed WCAG AA 4.5:1 contrast on
white. Never use `subtle` or `rule` for readable body text.

## Fonts

- **Typst (`sci-propos-core:0.2.0` zero-config stacks):**
  - Sans (slide default): `Inter`, `Noto Sans`, `Helvetica Neue`, `Arial` + CJK `Noto Sans SC`, `Noto Sans CJK SC`, `PingFang SC`, `Microsoft YaHei`.
  - Serif (optional `style: "serif"`): `Libertinus Serif` + CJK `Noto Serif SC`, `Noto Serif CJK SC`, `Songti SC`, `SimSun`.
  - Code: `Noto Sans Mono`, `DejaVu Sans Mono`. Math: `New Computer Modern Math`.
- **PowerPoint (Office-native, no font install needed):**
  - `presentation-sans.potx`: `Arial` + `DengXian`, code `Consolas`.
  - `presentation-serif.potx`: `Georgia` + `SimSun`, code `Consolas`.
- **Emphasis:** keep bold and italic in crisp ink; in Chinese (`zh-Hans`), use
  semibold weight instead of synthetic italics.

## Sizes

Standard 16:9 canvas. Never enlarge the page or shrink text below readable
limits to cram content — split the slide instead.

| Element | Typst (841.89 × 473.56 pt) | PowerPoint (960 × 540 pt) |
|---|---|---|
| Title slide: title | 1.75 em (~33.25 pt), bold | 36 pt (`Title`), 34 pt (`Title Split`), bold |
| Title slide: optional subtitle | 1.05 em (~20 pt), `secondary` | 20 pt, `secondary` |
| Title slide: author / metadata | 0.95 em (~18 pt) | 17 pt |
| Section divider: number / title | Outline highlight (1.25 em) | 16 pt (`muted`) / 34 pt, bold |
| Slide title | 25 pt, bold (`ink` or `accent`) | 26 pt, bold (`ink` or `accent`) |
| Optional lead / content subtitle | 17 pt, regular, `secondary` | 17 pt, regular, `secondary` |
| Body text / bullets | 19 pt (`base-size`), `ink` | 18 pt, `ink` |
| Code blocks | 14 pt (`surface` fill) | 14–16 pt (`Consolas`) |
| `#source` / footer / slide number | 12.5 pt, `muted` | 12 pt, `muted` |
| Footnote entries | 0.68 em (~13 pt), `muted` | 12–13 pt, `muted` |

## Geometry

- **Typst (16:9):** side margins `42 pt`, top margin `66 pt` (`84 pt` when
  `section-label: "top"`), bottom margin `32 pt`. Title sits cleanly in the
  header band with **no underline by default** (`title-rule: false`); concise
  titles stay on one line (scaling gently down to 80% before wrapping cleanly
  to two lines).
- **PowerPoint (16:9, 960 × 540 pt):** side margins `48 pt` (`w = 864 pt`),
  title bar at `y = 26 pt` (`h = 42 pt`), content canvas starts at `y = 86 pt`
  (`y = 126 pt` on `Content with Subtitle`), two-column gutter `28 pt`, footer
  and right-aligned slide number at `y = 506 pt`.
- **Logos:** omitted by default (`logo: none`, `logo-on: "title-only"`). When a
  logo is supplied, `logo-on` supports `"title-only"` (default), `"content"`,
  `"all"`, or `none`; use `title-logos` for multi-institution title groups
  normalized cleanly by height or width. Never draw empty `[Logo]` boxes.
- **Footer & footnotes:** right-aligned quiet section locator + `1.6 em` gap +
  tabular `n / N` at consistent coordinates across content and section slides.
  Footnotes sit cleanly above the footer with a short thin separator (`rule`).

## Layout and anti-chrome rules

- **Columns & small multiples:** use `cols` (2 columns for figure + text or
  before/after; 2–3 equal columns for Tufte small multiples). Keep columns
  aligned cleanly (`left + horizon` or `center + horizon`).
- **One PDF page per slide/step:** extra pages indicate vertical overflow.
- **Tables:** three-line booktabs style (`1.5 pt` outer rules in `ink`,
  `0.55 pt` midrule in `secondary`), no vertical rules, bold header row,
  tabular numerals (`number-width: "tabular"`), left-aligned text columns and
  right-aligned numeric columns.
- **Code blocks:** native `#raw` blocks automatically use `#f5f6f7` fill,
  subtle `2 pt` corners, syntax highlighting, and no line wrapping.
- **Callouts (restraint):** `callout(title:)[...]` uses a quiet `#f5f6f7` fill
  and a thin `1.5 pt` left rule for one pivotal equation, theorem, or result —
  never stack multiple tinted cards, dashed boxes, or pill badges across a
  slide.
- **Figures & annotations:** direct-label curves and bars on the figure itself;
  use `annotate` for ≤ 4 clean pointer labels on diagrams or photographs.
  Attach provenance directly underneath with `#source[...]`.
