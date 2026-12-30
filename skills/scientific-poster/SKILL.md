---
name: scientific-poster
description: Plan, write, build and review minimalist Swiss-grid scientific and engineering posters combining Edward R. Tufte's high data-ink, zero-chrome design with clear research hierarchy (compatible with both traditional structured posters and conclusion-headed posters) in Typst (sci-propos-poster 0.3.0) or PowerPoint (pure-Python .potx templates) for A0, A1, 48 x 36 in and 16:9 e-posters. Use for conference and student research posters, e-posters, poster critiques, and turning a talk or paper into a poster.
compatibility: Typst 0.15 with sci-propos-poster 0.3.0 for Typst posters; PowerPoint or LibreOffice for the .potx poster templates; poppler (pdftoppm, pdfinfo) to render and check; uv with python-pptx for PowerPoint building and inspection.
---

# Scientific posters

A poster must work in two modes: with you beside it as a visual anchor for a
conversation, and alone when a visitor scans it in passing. Most visitors give
it a few seconds; interested readers stop for thirty; specialists talk for ten
minutes. This skill builds high-signal posters on a **clean Swiss column
grid**, pragmatically combining **Edward R. Tufte's** data-ink discipline
(large direct-labeled figures, small multiples, zero-chrome typography) with
**Michael Alley's** and **Zen Faulkes's** clarity principles:

- **Clear visual hierarchy without decorative clutter:** generous white space,
  strict column alignment (with optional thin vertical `column-rules`), and
  pure-black typography on white paper by default (with optional restrained
  two-color semantic `accent` + `warn` while titles and headings stay pure
  ink `#141414`).
- **Compatible with both poster styles:** works cleanly for **traditional
  numbered academic posters** (`1. Motivation`, `2. Formulation`, `3. Spatial
  Accuracy`) and **conclusion-headed posters** where each heading states a
  finding sentence.
- **Large, legible evidence first:** quantitative plots, diagrams, equations,
  and compact three-line tables carry the argument; prose stays concise.
- **Optional summary strip & footer:** include an understated `summary` band
  under the header, top-right institutional `logos`, or a bottom band (QR code,
  contact, key references, acknowledgments) only when they genuinely serve the
  poster — nothing is forced, and empty bands disappear cleanly.

| Format | What to use |
|---|---|
| Typst | `sci-propos-poster:0.3.0` (with `sci-propos-core:0.3.0`), [references/formats.md](references/formats.md) |
| PowerPoint | `poster-a0-*.potx`, `poster-48x36-*.potx`, `poster-16x9-*.potx`, [references/formats.md](references/formats.md) |

## 1. Find the tools first

The package and templates live in the **`sci-propos`** repository; the Typst
package isn't on Typst Universe yet.

1. **Typst.** Compile a two-line test file:
   `#import "@preview/sci-propos-poster:0.3.0": *` then `#show: poster`. If
   the package is missing, look for a `sci-propos` checkout in the user's
   folders and run `./scripts/install-local.sh` from its root. On macOS and
   Linux this symlinks `core/`, `presentation/`, `writing/`, and `poster/` into
   Typst's local `preview/sci-propos-<name>/0.3.0/` folder; on Windows, copy or
   symlink them to `%APPDATA%\typst\packages\preview\sci-propos-<name>\0.3.0\`.
   Ask before modifying system folders.
2. **PowerPoint.** Templates live in `powerpoint/posters/`, built in pure
   Python with `uv run --with python-pptx python powerpoint/source/make_poster.py ...`.
3. **Nothing found?** Ask for the repository, or build from the rules in this
   file and say so.

Work files (renders, crops, test prints) go in the session scratch directory
(when available) or the project's `tmp/` folder. For Python steps use `uv`
(`uv run --no-project --with python-pptx ...`); if `uv` is missing, stop and
ask.

## 2. Settle the brief

Ask only for what the request and files don't already say.

- **Occasion & board size:** conference, student symposium, department open
  day, or e-poster. Confirm exact dimensions and orientation from the call for
  posters (A0 portrait in much of Europe and Asia, 48 × 36 in landscape in
  much of North America, 16:9 screen for e-posters).
- **Audience:** usually mixed (specialists, adjacent researchers, students).
  Keep the title and opening section accessible to the widest reader.
- **Main finding:** the single quantitative takeaway a visitor should remember.
- **Source material:** paper, talk, or shared figure script (`figures.typ`).
- **Language, palette, and style:** `en` or `zh-Hans` (built-in `sci-propos`
  locales); pure-black minimalist default or restrained two-color semantic
  accents (`accent` + optional `warn`, e.g., `#1E5631` / `#8C1D18`); sans
  (default) or serif.
- **Placeholders:** authors, affiliations, optional logos, QR target, funding.
  Never invent details; mark missing items `[like this]`.

## 3. Plan, select, and sketch

1. **Scope ruthlessly.** Too much content is the most common failure. Show the
   one or two experiments or derivations that carry the main claim; push full
   derivations, datasets, and extended tables behind a QR link or handouts.
2. **Draft the title and optional summary.** Write either a crisp finding
   sentence ("Second-Order Implicit Transport Solver Halves Runtime and Scales
   to 4 096 Cores") or a sharp topical title paired with a 1–2 sentence
   `summary` strip carrying the key numbers.
3. **Order the sections** cleanly down each column, left to right (typically
   4–5 sections: Motivation, Formulation/Method, Key Results, Conclusions).
4. **Match figures to space.** Give results figures the largest real estate
   and reuse one shared figure source (e.g., `figures.typ`) scaled up for
   poster legibility.
5. **Layer the reading:** title in 5 seconds; summary/headings and figures in
   30 seconds; concise text, equations, and captions for deeper discussion.

## 4. Structure

From top to bottom on a clean Swiss grid:

1. **Header band:** title, authors (with `#inst(1)` superscripts), and
   affiliations on the left; optional institutional `logos` aligned neatly on
   the top right (rendered only when provided — never leave placeholder boxes).
2. **Optional summary strip (`summary`):** a single quiet, understated
   takeaway bar (`#f5f6f7` surface with a thin left accent/ink rule) directly
   below the header when a 1–2 sentence quantitative abstract helps passers-by
   grasp the result in seconds. Omit it when the title and Section 1 already
   do the job.
3. **Swiss column grid:** 2 columns on portrait A0 / A1 / 36 × 48 in, 3 on
   landscape A0 / 48 × 36 in, 4 on 16:9 e-posters. Columns fill top to bottom,
   left to right; sections stay intact within one column (`keep-sections: true`)
   unless broken explicitly with `#colbreak()`.
4. **Optional bottom band:** compact footer separated by a thin neutral rule
   carrying any subset of QR code + caption, contact details, brief key
   references, and 1–2 line acknowledgments. When none are provided, the bottom
   band is omitted completely so columns gain extra height.

Leave out:
- **Dense text walls and lengthy abstracts** copied verbatim from a paper.
- **Boxed cards around every section**, heavy tinted banners, gradients, drop
  shadows, or decorative icons — white space and typographic scale separate
  sections cleanly.
- **Exhaustive reference lists** (keep only 1–3 essential citations on the
  poster; link the rest via QR code).

## 5. Writing

### 5.1 Title and headings

- **Title:** sentence case or crisp title case, no final period, **never all
  capitals** (all caps obscures word shapes). Keep to 1–2 lines; break cleanly
  between phrases.
- **Section headings (`=`):** choose one style consistently across the poster —
  either classic numbered headings (`1. Motivation`, `2. Formulation`,
  `3. Spatial Accuracy`) or concise finding sentences ("Over six months, daily
  means stayed within 5% of reference"). Subheadings (`==`) handle secondary
  splits inside a section.

### 5.2 Concise text

- Keep paragraphs to **2–4 short sentences** (mean sentence length under 20
  words) or **3–5 crisp bullets** (1–2 lines each), aiming for **300–500 words**
  of running text on A0 and fewer on a 16:9 e-poster.
- **Lists, parenthetical restraint, and hierarchy depth:** use bullets for
  3+ parallel points and numbered lists for ordered steps rather than inline
  semicolon chains, keep both heading depth and list nesting at most 3 levels
  deep, and avoid stacking multiple parenthetical explanations in one sentence
  or caption.
- **Cohesion, connectors, and entity anchoring:** open short prose blocks with
  a full-scope claim, pair `this`/`these` with concrete shell nouns (`this
  bottleneck`, `these bounds`) rather than bare `this` or cross-column `the
  same ...`, and match connectors to the actual relation (`because` cause vs.
  `to ...` purpose vs. `helped limit` partial attribution). Anchor recurring
  entities on first mention and expand acronyms at first body appearance
  rather than crowding the title.
- **Certainty conservation:** preserve the source paper's hedging strength
  across the title, optional `summary` strip, section headings, and
  conclusions—never turn a hedged finding (`point to`, `helped limit`) into an
  unqualified claim (`proved`, `eliminated`) for punch.
- State what to notice in each figure in the accompanying text or caption, and
  cite sources by number `[1]` with short bottom-band references.

## 6. Evidence and data-ink discipline

- **Large and print-legible.** Figures take the majority of the canvas. Plot
  labels, tick numbers, and direct annotations must be at least caption size
  (`23 pt` on A0). When reusing slide figures, scale fonts and stroke widths up
  explicitly (or pass poster `w`/`h`/`fs` parameters to shared vector plots)
  rather than blurring low-resolution bitmaps.
- **Direct labeling & small multiples:** label curves and bars directly inside
  plots instead of distant legend boxes; align comparable panels side by side
  (`cols`) on shared axes.
- **One clear job per figure:** drop redundant series or unreferenced panels.
  Use `annotate` for ≤ 4 clean pointer labels on apparatus or diagrams.
- **Tables:** clean three-line booktabs tables with tabular numerals (≤ 4–5
  columns); convert larger numerical grids into plots.
- **Contrast and accessibility:** dark ink on white; at most one accent color
  plus restrained categorical chart colors (`#1661ab`, `#c21f30`, `#806332`,
  `#1e9eb3`, `#12aa9c`); never rely on red-vs-green alone.
- **Provenance:** attach brief source or condition notes directly below a
  figure or table with `#source[...]`; credit any borrowed image in its caption.

## 7. Visual style

- **Pure-black minimalist default:** `#141414` ink on `#ffffff` paper with
  low-chroma neutral grays (`#47484c` secondary, `#5e616d` muted, `#c4cbcf`
  thin rules, `#f5f6f7` surface). All titles and section headings stay pure
  ink (`#141414`), matching `sci-propos-presentation` and `sci-propos-writing`.
  Optional restrained semantic accents (`accent` + `warn`) apply strictly to
  the summary left rule, QR caption, links, `tinted` table headers, and
  explicit `hl(role:)`, `subhead(role:)`, or `callout(role:)` anchors. Bold
  and italic stay in crisp ink (semibold in Chinese).
- **Anti-AI-chrome discipline:** no colored border boxes around every section,
  no heavy tinted banners, no dashed frames, no pill tags, no gradients or drop
  shadows, and no detached gray sample-data stickers. Use optional
  `column-rules: true` (`0.8 pt` scaled `#c4cbcf` hairlines) and `hrule()`
  when thin structural separation helps scan dense multi-column grids.
- **Fonts:** sans-serif by default (`Inter` / `Noto Sans` + `Noto Sans SC` in
  Typst; `Arial` + `DengXian` in PowerPoint); serif on request (`Libertinus
  Serif` + `Noto Serif SC`; `Georgia` + `SimSun`).
- **Type ladder on A0** (automatically scaled by $\sqrt{\text{area} / A_0}$
  for other sizes so apparent reading size matches across formats):

  | Element | Size on A0 |
  |---|---|
  | Title, bold (`ink`) | 78 pt (readable from ~5 m) |
  | Authors, semibold (`ink`) | 34 pt |
  | Affiliation (`secondary`) | 27 pt |
  | Section heading `=`, bold (`ink`) | 40 pt |
  | Subheading `==`, bold (`ink`) | 32 pt |
  | Body | 28 pt (readable from ~1.5 m) |
  | Captions, figure labels (`secondary`) | 23 pt |
  | Bottom band / `#source` (`secondary`) | 20 pt |

- **Grid:** 2 columns on portrait A0 / A1 / 36 × 48 in, 3 on landscape A0 /
  48 × 36 in, 4 on 16:9 e-posters.
- **Strictly one page:** if content spills onto page 2, cut text or rebalance
  figures — never shrink body text below the size ladder.

## 8. Building in Typst or PowerPoint

Read [references/formats.md](references/formats.md) before writing Typst code
(`sci-propos-poster:0.3.0` API, options, helpers, one-page check) or editing
and rebuilding the PowerPoint `.potx` poster templates (`powerpoint/posters/`).

## 9. At the session

- Prepare a **30-second pitch** (title + one decisive figure) and a
  **two-minute walkthrough** (problem, method, quantitative result, impact).
  Ask visitors their background and pick the right depth.
- Stand beside the poster, not blocking it; point directly at curves and
  numbers.
- For an e-poster, verify screen resolution and viewing distance; keep text
  even tighter than on printed A0.
- Test the QR URL before printing; bring a few A4 summary handouts for visitors
  who prefer paper.

## 10. Workflow and checks

1. Agree on brief (§2), section outline, and figure list (§3).
2. Build with `sci-propos-poster:0.3.0` or `powerpoint/posters/*.potx`
   ([references/formats.md](references/formats.md)).
3. **Render and visually inspect** at two scales:
   - full poster at ~10 dpi (`pdftoppm -r 10 -png poster.pdf tmp/far`): verify
     reading order, column balance, whitespace, and across-the-room legibility;
   - crops at ~40 dpi: verify axis labels, equations, captions, and bottom band.
   For PowerPoint, convert a copy to PDF first (`soffice --headless
   --convert-to pdf --outdir tmp poster.pptx`). Open rendered PNGs with the
   file-read tool; if you cannot view images, ask the user to inspect them.
4. **Arm's-length test:** print the PDF scaled to A4 or US Letter — if body
   text and axis labels read comfortably at arm's length, they will read at
   ~1.5 m on printed A0.
5. Check before delivering:
   - **One page:** `pdfinfo poster.pdf` shows `Pages: 1` with no red overflow flag.
   - **Hierarchy and flow:** The title fits in ≤ 2 lines, and column flow plus section hierarchy read cleanly from across the room.
   - **Figures:** Figures dominate the canvas with direct labels at ≥ caption size (`23 pt` on A0), and borrowed images are credited.
   - **Text economy:** Running text stays tight (~300–500 words on A0) in short paragraphs or bullets.
   - **Visual restraint:** Type sizes follow the §7 ladder, contrast is ≥ 4.5:1, and zero AI-chrome box or banner clutter appears.
   - **Footer and logos:** Any QR code resolves cleanly and states its destination, and logos remain unobtrusive.
   - **Grounding:** All numbers, units, references, and hedging/certainty levels match the primary source, with missing details marked as placeholders.

## Related skills

- `scientific-presentation` builds the matching slide deck (`sci-propos-presentation:0.3.0`)
  sharing the same vector figures and palette.
- `scientific-writing` handles the accompanying abstract, report, and paper
  (`sci-propos-writing:0.3.0`).

## Sources

Rules are paraphrased; no text or templates of the sources are copied.
- E. R. Tufte, *The Visual Display of Quantitative Information* (2nd ed.,
  Graphics Press, 2001) and *Beautiful Evidence* (2006).
- M. Alley, *The Craft of Scientific Presentations*, 2nd ed., Springer, 2013,
  and craftscicom.org (poster clarity and audience layering).
- Z. Faulkes, *Better Posters* (Pelagic, 2021).
