# Visual Style, Sizes, Geometry, and Layout

Read this reference when designing slide layouts, checking typography and contrast, or building slides from scratch.

## Three-zone separation and color discipline

Divide every slide into three zones with clear visual roles to prevent color
inflation:

1. **Content zone (pure grayscale frame; color belongs to charts and data):**
   - Slide titles and level-1 bullets: `#141414` (`ink`), bold or semibold.
   - Level-2 body prose, optional leads, and captions: `#47484C` (`secondary`),
     regular weight.
   - **Body emphasis modes (confirm in Brief; pure grayscale is default):**
     - *Pure grayscale (default):* pull key terms or headline numbers inside
       `#47484C` level-2 prose back to bold `#141414`, using luminance and
       weight contrast without color.
     - *Grayscale frame + surgical semantic emphasis (opt-in):* cap slide
       typography and tables to **at most 2 low-saturation semantic accent
       colors** (matching any supplied house master; e.g., deep forest
       `#1E5631` or slate blue `#1D4E89` for solutions/methods/deliverables/
       positive gains, and muted crimson `#8C1D18` for pain points/challenges/
       risks/unmeasured boundaries/high-severity defects). Keep **slide titles
       pure ink `#141414`**, enforce strict category consistency (same category
       = same color), at most **1 color anchor** in a topic/lead sentence,
       **neutral dark-ink monospace** for inline code identifiers, and **100%
       pure black inside bullet bodies and table cells**.
2. **Navigation zone (bottom-right):**
   - Section title + `n / N` (e.g., `02 Method    4 / 18`) in **unbolded muted
     gray** (`#5E616D`, `11–12.5 pt`: Typst default `12.5 pt`, PowerPoint
     default `12 pt`). Quiet progress tracking that never competes with body
     text.
   - Never repeat the section title as a `Section: Subtitle` prefix in the
     top-left title bar.
3. **Identity zone (top-right logo + bottom-left affiliation or second logo):**
   - **External talks** (conferences, salons, recruiting, invited seminars):
     bottom-left institution/group name may use the institutional accent color
     in **regular weight** (`11–12.5 pt`, never bold), creating a quiet
     diagonal brand echo with a top-right colored logo (and remaining legible
     when photographed). Alternatively, the bottom-left slot can hold an
     independent second logo (e.g., lab/group mark) distinct from the top-right
     institutional logo.
   - **Internal talks** (group meetings, course lectures, internal reviews):
     keep the bottom-left text in muted gray (`#5E616D`, regular) or omit it.

| Token | Hex | Role & contrast on white |
|---|---|---|
| `paper` | `#ffffff` | Slide background |
| `ink` | `#141414` | Slide titles, level-1 bullets, bold keywords (~18.5:1) |
| `secondary` | `#47484c` | Level-2 body prose, optional leads, captions (~9.1:1) |
| `muted` | `#5e616d` | Bottom-right nav (`section + n / N`), internal footer, footnotes, `#source`, list markers (~6.2:1) |
| `subtle` | `#b2bbbe` | Comparison/control chart series, inactive outline items |
| `rule` | `#c4cbcf` | Thin structural dividers (when enabled) |
| `surface` | `#f5f6f7` | Native code blocks and understated `callout` fill |

**Categorical chart palette** (restrained, high-contrast, colorblind-safe on white):
- Series 1: ink (`#141414`) or scientific cobalt blue (`#005A9C`, luminance
  `~0.097`, `7.1:1` on white)
- Comparison baseline: `subtle` (`#b2bbbe`) or black dashed (`#141414`)
- Contrasting / error / perturbed series: crimson (`#740003` or `#c21f30`),
  paired with line-style encoding (solid vs. dashed). Avoid pairing dark red
  and dark green on thin curves (low luminance separation + red-green
  colorblindness).
- Additional series: `#1661ab` (deep blue), `#806332` (bronze/ochre),
  `#1e9eb3` (cyan-blue), `#12aa9c` (teal).

All text tokens (`ink`, `secondary`, `muted`) exceed WCAG AA 4.5:1 contrast on
white. Never use `subtle` or `rule` for readable body text.

## Fonts

- **Typst (`sci-propos-core:0.3.0` zero-config stacks):**
  - Sans (slide default): `Inter`, `Noto Sans`, `Helvetica Neue`, `Arial` + CJK `Noto Sans SC`, `Noto Sans CJK SC`, `PingFang SC`, `Microsoft YaHei`.
  - Serif (optional `style: "serif"`): `Libertinus Serif` + CJK `Noto Serif SC`, `Noto Serif CJK SC`, `Songti SC`, `SimSun`.
  - Code: `Noto Sans Mono`, `DejaVu Sans Mono`. Math: `New Computer Modern Math`.
- **PowerPoint (Office-native, no font install needed):**
  - `presentation-sans.potx`: `Arial` + `DengXian`, code `Consolas`, native math `Cambria Math`.
  - `presentation-serif.potx`: `Georgia` + `SimSun`, code `Consolas`, native math `Cambria Math`.
- **Emphasis & symbols:** keep bold and italic in crisp ink; in Chinese
  (`zh-Hans`), use semibold weight instead of synthetic italics. Physical
  variables are italic with upright Roman text subscripts ($k_{\mathrm{eff}}$);
  never use plain-text underscores (`k_eff`).

## Sizes

Standard 16:9 canvas. Note the **`0.877×` physical canvas ratio** between Typst
(`841.89 × 473.56 pt`) and PowerPoint (`960 × 540 pt`): `14 pt` in Typst
projects at the exact same screen height (`2.96%` of slide height) as `16 pt`
in PowerPoint. Enforce this **hard projected readability floor (`≥ 14 pt` in
Typst / `≥ 16 pt` in PowerPoint)** on all body text, bullets, and table cells;
cut tiny gray margin notes and redundant parenthetical glosses rather than
shrinking text, or split the slide instead.

| Element | Typst (`841.89 × 473.56 pt`, `peer` / `broad`) | PowerPoint (`960 × 540 pt`) |
|---|---|---|
| Title slide: title | 1.75 em (~29.75 / 33.25 pt), bold (`ink`) | 36 pt (`Title`), 34 pt (`Title Split`), bold (`#141414`) |
| Title slide: optional subtitle | 1.05 em (~17.85 / 20 pt), `secondary` | 20 pt, `secondary` |
| Title slide: author / metadata | 0.95 em (~16.15 / 18 pt) | 17 pt |
| Section divider: number / title | Outline highlight (1.25 em; `01` + hairline in `peer`) | 16 pt (`muted`) / 34 pt, bold (`#141414`) |
| Slide title | 23 pt (`peer`) / 25 pt (`broad`), bold (`ink`) | 26 pt, bold (`#141414`) |
| Optional lead / assertion subtitle | 16 pt semibold `ink` (`peer`) / 17 pt regular `secondary` (`broad`) | 17 pt, bold, `#141414` |
| Level-1 bullets / body text | 17 pt (`peer`) / 19 pt (`broad`), `ink` | 18 pt, `ink` |
| Level-2 body prose | 15–17 pt, regular, `secondary` | 16 pt, regular, `secondary` (all levels `≥ 16 pt`) |
| Code blocks | 13.5 pt (`peer`) / 14 pt (`broad`, `surface` fill) | 14–16 pt (`Consolas`) |
| Bottom-right nav (`section + n / N`) | 12.5 pt, regular, `muted` (appendix: `Appendix  A1`) | 12 pt, regular, `muted` |
| Bottom-left identity footer | 12.5 pt, regular (`muted` / accent / ≤ 16 pt logo) | 12 pt, regular (`muted` / `--accent` / master logo) |
| Footnote entries | 11.5–13 pt, `muted` | 12–13 pt, `muted` (footnotes only; avoid tiny gray margin notes) |

## Geometry

- **Typst (16:9):** side margins `42 pt`, top margin `66 pt` (`84 pt` when
  `section-label: "top"`), bottom margin `32 pt`. `profile: "peer"` (default)
  anchors bodies to `content-align: top` with `header-ascent: 18 pt` so
  multi-block slides keep a steady top baseline; `profile: "broad"` uses
  `content-align: horizon`. Title sits cleanly in the header band in pure ink
  (`#141414`) with **no underline by default** (`title-rule: false`); when a
  top-right `logo` is active, the title automatically reserves `96 pt` on the
  right. Concise titles stay on one line (scaling gently down to 80% before
  wrapping cleanly to two lines).
- **PowerPoint (16:9, 960 × 540 pt):** side margins `48 pt` (`w = 864 pt`),
  content title bar at `x = 48, y = 26, w = 744, h = 42` (reserving `120 pt`
  on the right via `--logo-reserve 120` for a top-right master logo), content
  canvas top-anchored at `y = 86 pt` (`y = 126 pt` on `Content with Subtitle`),
  two-column gutter `28 pt` (with centered `0.75 pt` `#C4CBCF` vertical
  hairline at `x = 480 pt` on `Two Columns Divided`). Bottom bar
  (`y = 506, h = 18`) is symmetrically split:
  - Bottom-left identity (`Footer`): `x = 48..468 pt` (`w = 420 pt`);
  - Center gutter: `24 pt` (`468..492 pt`);
  - Bottom-right navigation (`Slide Number`): `x = 492..912 pt` (`w = 420 pt`,
    wide enough for `section title + n / N`).
- **Logos:** omitted by default (`logo: none`, `logo-on: "title-only"` in
  Typst; clean Slide Master with zero `[Logo]` boxes in PowerPoint). Top-right
  and bottom-left logos are independent: Typst `footer-left` accepts a second
  logo (`image(...)`) and auto-fits anything taller than `16 pt`; in PowerPoint,
  leave `Footer` empty and paste the second logo in the bottom-left zone
  (`x = 48..468, y = 504..524`) on the Slide Master.
- **Footer & footnotes:** bottom-right muted section locator + `1.6 em` gap +
  tabular `n / N` at consistent coordinates across content and section slides.
  Footnotes sit cleanly above the footer with a short thin separator (`rule`).

## Common slide patterns

- **Title slide (Chinese & English):** omit redundant prefixes (`报告人：`) on
  Chinese covers; place bold `#141414` presenter name and `#141414` date on two
  separate lines, keeping generous clearance between any top-right logo and the
  title block.
- **Speaker / team profile slide:** no portrait photo unless requested; avoid
  prose paragraphs inside bullets. Use bold category headers + `1 pt` thin
  horizontal rules + aligned columns, with dates/periods right-aligned in the
  rightmost column.

## Layout and anti-chrome rules

- **Columns, dividers & small multiples:** use `cols` (2 columns for figure +
  text or before/after; 2–3 equal columns for Tufte small multiples). For
  borderless `Peer` comparisons and decision splits, set `divider: true` (or
  PowerPoint `Two Columns Divided`) to draw a centered `0.5–0.75 pt` `#C4CBCF`
  vertical hairline instead of wrapping columns in tinted cards. Use `hrule()`
  for clean horizontal separation between stacked thematic blocks.
- **One PDF page per slide/step:** extra pages indicate vertical overflow.
- **Tables:** three-line booktabs style (`1.5 pt` outer rules in `ink`,
  `0.55 pt` midrule in `secondary`) by default, or opt-in borderless neutral
  `tinted` style (`#f5f6f7` header + subtle alternating rows) for wide 4–5
  column `Peer` tables; zero vertical rules, bold header row, tabular numerals
  (`number-width: "tabular"`), left-aligned text columns and right-aligned
  numeric columns.
- **Code blocks & inline code:** native `#raw` blocks automatically use
  `#f5f6f7` fill, subtle `2 pt` corners, syntax highlighting, and no line
  wrapping. Keep inline code identifiers in neutral dark-ink monospace (never
  tinted with semantic accent color), with member/scope operators (`->`, `::`)
  unbroken.
- **Callouts (restraint):** `callout(title:, role:)[...]` uses a quiet `#f5f6f7`
  fill and a thin `1.5 pt` left rule for one pivotal equation, theorem, or
  boundary warning — never stack multiple tinted cards, dashed boxes, or pill
  badges across a slide.
- **Figures, UI wireframes & symbol legends:** direct-label curves and bars on
  the figure itself; use `annotate` for ≤ 4 clean pointer labels on diagrams or
  photographs. Render software/web UI schematics as **black-line wireframes on
  white** (minimal data/status color only) with explanatory text placed
  **outside the frame** (callout lines or left-wireframe / right-bullets
  split). Render variable definitions beside equations with `symbol-legend`
  (headerless, bulletless, colonless `Symbol   Meaning` grid using the same
  serif math font as the equation and body sans for meanings). Avoid tiny gray
  annotation strips under figures or tables; keep essential provenance at
  readable body size or in Speaker Notes.
- **Companion handouts & guides:** keep exported PDF/DOCX scripts, cue sheets,
  and student reference guides restrained and monochrome (minimal accent color,
  bold reserved for headings and labels, zero tiny explanatory notes, and
  separate short list items rather than long inline comma/semicolon chains).
