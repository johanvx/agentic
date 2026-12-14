---
name: scientific-presentation
description: Plan, write, build and review minimalist, high-signal scientific and engineering talks combining Edward R. Tufte's high data-ink, zero-chrome visual discipline with Michael Alley's message-driven structure in Typst (sci-propos-presentation 0.2.0), PowerPoint (8-layout pure-Python .potx templates), or LaTeX Beamer. Use for conference and seminar talks, thesis defences, course lectures, design reviews, group meetings, internship reports and outreach talks, including speaker scripts, notes handouts, slide critiques and ports between formats.
compatibility: Typst 0.15 with sci-propos-presentation 0.2.0 (Touying 0.8) for Typst decks; PowerPoint or LibreOffice for the .potx templates; poppler (pdftoppm, pdfinfo) to render and check pages; uv with python-pptx for PowerPoint building and inspection.
---

# Scientific presentations

This skill turns research and engineering material into clear, high-signal
talks that an audience can follow and verify. It pragmatically combines
**Edward R. Tufte's** visual discipline (high data-ink ratio, zero-chrome
layout, direct labeling, small multiples, restrained neutral grays) with
**Michael Alley's** message-driven storytelling (clear claim flow, strong
visual evidence, spoken scripts rehearsed in your own words) — without rigid
slide dogma:

- **Single-layer titles** by default: use either a crisp topical title
  ("Governing equation and discrete conservation") or a concise finding
  headline ("AMG maintains 87% strong scaling to 4 096 cores"). Add an optional
  `#lead[...]` line beneath the title only when a short takeaway sentence adds
  genuine clarity.
- **First-class visual + concise text layouts:** side-by-side figure-and-point
  splits (`cols`), small-multiple plot comparisons, clean three-line tables,
  and tight bullet lists are all first-class layouts — choose whichever form
  best serves the evidence.
- **Zero-chrome restraint (anti-AI-style decoration):** pure-black ink
  (`#141414`) on white paper (`#ffffff`) with low-chroma neutral grays by
  default, plus an optional single institutional `accent` color used sparingly
  for titles and structural anchors. Never add default title underlines,
  colored side-stripe cards, dashed borders, pill badges, accent-colored
  bold/italic prose, or detached gray placeholder stickers.

| Format | What to use |
|---|---|
| Typst + Touying | `sci-propos-presentation:0.2.0` (with `sci-propos-core:0.2.0`), [references/typst.md](references/typst.md) |
| PowerPoint | `presentation-sans.potx` or `presentation-serif.potx` (8 layouts), [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md) |
| LaTeX Beamer | Minimalist guidance in [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md) |

## 1. Find the tools first

The packages and templates live in the **`sci-propos`** repository. They
aren't on Typst Universe yet, so check before building:

1. **Typst package.** Compile a two-line test file:
   `#import "@preview/sci-propos-presentation:0.2.0": *` then
   `#show: presentation-theme`. If it fails with "package not found", look for
   a `sci-propos` checkout in the user's folders and run
   `./scripts/install-local.sh` from its root (macOS/Linux symlinks `core/`,
   `presentation/`, `writing/`, and `poster/` into Typst's local
   `preview/sci-propos-<name>/0.2.0/` folder; on Windows, copy or symlink them
   to `%APPDATA%\typst\packages\preview\sci-propos-<name>\0.2.0\`). Ask before
   modifying system folders.
2. **PowerPoint templates** are in the checkout's `powerpoint/` folder, built
   and validated in pure Python (`uv run --with python-pptx ...`).
3. **Nothing found?** Ask the user for the repository. If they prefer, build
   from the rules in this file and say so.

Work files (renders, contact sheets, extracted text) go in the session scratch
directory (when available) or the project's `tmp/` folder, never beside the
user's sources. For Python steps, use `uv` (`uv run --no-project --with
python-pptx ...`). If `uv` is missing, stop and ask which Python to use.

## 2. Settle the brief

Before designing anything, know the following. Ask only for what the request
and files don't already tell you.

- **Audience:** field, level, what they already know, why they came, and any
  skepticism toward the claim.
- **Purpose and occasion:** inform, persuade, or teach; conference session,
  defence, lecture, design review, group meeting, outreach.
- **Length:** minutes, hard or soft limit, and time for questions.
- **Central message:** the one sentence the audience should remember.
- **Format, language, palette, and style:** Typst, PowerPoint, or Beamer;
  `en` or `zh-Hans` (built-in `sci-propos` locales); pure-black default or one
  institutional accent color (e.g., `#00561F`); sans (default) or serif.
- **Placeholders:** presenter, affiliation, date, optional logo, photos, and
  data the presenter will supply. Never invent private details or fabricated
  numbers; keep reusable files free of them.

## 3. Plan from messages

Plan the logical arc before building slides:

1. **Message outline.** Write each slide's intended point as a concise
   sentence in a plain list. Read the list alone: it must tell the talk's story
   without gaps or repetition. Agree on this outline with the presenter.
2. **Evidence.** Match each point to the figure, small-multiple comparison,
   equation, table, or concise bullet list that proves it (§5.2). A point with
   no useful visual or structural takeaway belongs in the spoken script, not on
   its own slide.
3. **Sections.** Group the talk into two to four parts with short names. For
   short talks (10–15 min), turning off automatic section divider slides
   (`section-slides: false`) keeps momentum high.
4. **Time.** Budget roughly one minute per content slide in a research talk.
   Script at about 140 spoken words per minute (or ~200–240 Chinese characters
   per minute) and keep a running total with checkpoints.

Talk recipes — adapt to the occasion and state which one you used:

| Talk | Opening | Body | Ending |
|---|---|---|---|
| Conference talk (10–20 min) | Clean `title-slide` (centered or `image:` split); brief outline or jump straight in (`section-slides: false`) | Problem & significance, method, 2–3 quantitative results (small multiples or figure + takeaways) | `closing-slide` with 2–3 key takeaways & contact; backup slides after `#show: appendix` |
| Invited seminar (45–60 min) | `title-slide`; `outline-slide`; shared background | 3–4 parts with `section-slides: true`, mixing plots, equations, and `focus-slide` transitions | `closing-slide` with summary, contact, and optional QR code; backup slides |
| Thesis defence | `title-slide`; `"thesis"` outline with subsections and slide numbers; scope of covered chapters | One part per chapter or paper; quantitative comparisons and limitations | Brief acknowledgments, then `closing-slide` summarizing contributions; backup slides |
| Course lecture | `title-slide`; `outline-slide`; learning goals | Short sections; equations with `callout`, code beside output, worked examples | `closing-slide` with summary, readings, or homework pointers |
| Group meeting | `title-slide`; the week's core question | Latest plots/tables side by side (`cols`); open issues and failure modes | `closing-slide` stating the decision or help needed |
| Team design review | `title-slide`; requirement or specification | Trade-off matrix (three-line table), prototype plots, verification results | `closing-slide` with the recommendation and next milestone |
| Internship / industry report | `title-slide`; business or engineering problem | Method, measured latency/cost/accuracy gains | `closing-slide` with recommendation and deliverables |
| Outreach | `title-slide(image: ...)` with a clear visual | Full-canvas visuals (`empty-slide`) and short plain statements | `closing-slide` with one memorable takeaway and QR link |

## 4. Structure

- **Title slide.** Specific title, presenter, affiliation, and date. Centered
  by default; omit the subtitle unless it adds real context (e.g., defence
  designation, course session, venue). Logos are omitted unless supplied
  (`logo: none`, `logo-on: "title-only"` by default) — never render empty
  `[Logo]` placeholder boxes. Use `title-slide(image: ...)` (PowerPoint
  `Title Split`) when a strong visual clarifies the domain or apparatus.
- **Outline.** Call the slide "Outline" (`目录` in Chinese). Two built-in
  styles:
  - `"parts"` (default): clean numbered section list;
  - `"thesis"`: sections and subsections with dotted leaders and slide numbers.
  Do not add explanatory paragraphs below section names — speak them instead.
- **Section dividers.** Automatic section pages open each `= Section` by
  default (`section-slides: true`), highlighting the active section in ink or
  the institutional accent and muting inactive ones. Set `section-slides: false`
  for tight conference talks where extra divider slides break flow.
- **One clear purpose per slide.** Prefer two uncluttered slides over one
  cramped page, or pair two directly comparable plots as small multiples using
  `cols`.
- **Emphasis transitions.** Use `focus-slide[...]` sparingly for a single
  pivotal question or transition statement on a solid dark (ink or accent)
  canvas.
- **Ending (`closing-slide`).**
  - **Research & technical talks** end on a `closing-slide(title: [Summary], contact: ..., qr: ...)[...]`
    holding two to four concise quantitative takeaways (optionally beside a
    small figure or QR code) plus contact details. Leave this slide visible
    during Q&A.
  - **Minimal thank-you / Q&A** works by calling `#closing-slide(contact: ...)`
    without a title or body when a summary slide precedes it.
  - **Backup slides** follow `#show: appendix`: they show their own slide
    number without inflating the main slide total.
- **Numbering & footer.** The title slide counts as slide 1 with its number
  hidden (`count-title: true`), so slide 2 shows `2 / N`. Pause steps do not
  advance the number. The right-aligned footer shows a quiet section locator
  and `n / N` at consistent coordinates across slides.

## 5. Writing and designing a slide

### 5.1 Titles and optional leads

- **Single-layer title first:** write either a concise topical title (e.g.,
  "Spatial accuracy and runtime at matched error") or a direct finding title
  (e.g., "AMG maintains 87% strong scaling to 4 096 cores"). Keep titles crisp
  (typically 1 line; at most 2 lines for a finding headline). Sentence case, no
  final period (no trailing `。` in Chinese).
- **Optional `#lead[...]`:** add a subordinate takeaway line below the title
  only when the title is a short topic label and a one-sentence finding
  genuinely helps the audience scan the evidence. Keep it to one or two lines;
  never force a lead on every slide.

### 5.2 Evidence, layouts, and concise text

Choose the visual or structural form that maximizes data-ink ratio:

| What you need to show | Preferred form |
|---|---|
| Two related plots or conditions | Small multiples side by side (`cols` / `Two Columns`) |
| Plot or equation + key takeaways | Balanced two-column figure + concise bullet list (`cols`) |
| Parts of a rig, system, or geometry | Image with direct call-out labels (`annotate`, ≤ 4 labels) |
| Trend or convergence | Direct-labeled vector plot (label curves directly; avoid detached legends) |
| Comparison across methods or metrics | Clean three-line booktabs table with tabular numerals (≤ 5 columns) |
| Key governing equation or theorem | Equation + quiet `callout` block |
| Software / algorithm behavior | Native syntax-highlighted code block beside output |
| Structured takeaways or constraints | Concise bullets: 3–5 items, 1–2 lines each, parallel grammar |

- **Direct labeling & provenance:** label curves, bars, and axes directly on
  plots. Attach quiet provenance right under a figure or table with
  `#source[...]` (e.g., "256-core reference ($1.2 \times 10^7$ DOFs).") instead
  of detached corner disclaimers or gray sample-data badges.
- **References:** attach a numbered `#footnote[...]` or `#footcite(<key>)`
  directly to the cited claim or figure, formatted cleanly (`Author, Journal
  vol, pages (year)`). Reserve full reference lists for `bibliography-slide`
  when needed.
- **Keep emphasis clean:** bold and italic stay in crisp ink (Chinese uses
  semibold weight, never synthetic italics). Use `#hl[...]` sparingly for one
  critical number or phrase. Never flood prose with accent color.
- **Anti-AI-chrome rules:** do not draw horizontal title rules unless requested
  (`title-rule: false` default); do not wrap bullets in tinted cards, colored
  side-stripe boxes, dashed frames, or pill tags; do not leave placeholder
  boxes or verbose instructional text on slides.

### 5.3 Facts and data

- Verify every number, equation, unit, version, and citation against the
  primary source. Never fabricate data; if mock data is needed for a layout
  prototype, state so clearly in the conversation or speaker notes rather than
  plastering repeated badges across slides.
- Code shown next to its output must match the code that produced it.
- Reuse one shared figure source (e.g., `figures.typ`) across the talk, report,
  and poster so numbers and visual style never drift.

## 6. Notes, rehearsal and handout

- **Rehearsal script** in `#speaker-note[...]` (or PowerPoint Notes) for every
  slide: written for the ear in short sentences, with estimated duration and a
  running time total.
- **Key phrases:** list 3–5 cue phrases under the script so the presenter speaks
  naturally rather than reading verbatim. Mark the opening and closing
  sentences to memorize.
- **Secondary details** (caveats, extra derivations, full experimental
  settings) belong in the speaker notes, keeping the slide uncluttered.
- **Notes handout:** compile Typst with `handout: "notes"` (or
  `--input handout=notes`) to place each slide above its notes; in PowerPoint,
  export Notes Pages to PDF. Distribute the PDF rather than raw slides.

## 7. Visual style & format references

Default to pure-black ink (`#141414`) on white paper (`#ffffff`) with low-chroma
neutral grays, optional single institutional accent (`accent`), sans-serif by
default, and one PDF page per planned slide/step. Read the matching reference
before building or reviewing layout:

- **Palette, font stacks, sizes, geometry, and layout:** [references/visual-style.md](references/visual-style.md)
- **Typst (`sci-propos-presentation:0.2.0` API, options, helpers, pitfalls):** [references/typst.md](references/typst.md)
- **PowerPoint (8-layout pure-Python `.potx`), porting, and LaTeX Beamer:** [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md)

## 8. Workflow

1. **Brief** (§2) and **message outline** (§3), agreed with the presenter.
2. **Spec** (optional for multi-author builds): a concise `DESIGN.md` listing
   global settings and per-slide title, optional lead, visual/evidence, source
   notes, script, and timing.
3. **Build** with `sci-propos-presentation:0.2.0`, the PowerPoint `.potx`, or
   Beamer using the references above.
4. **Render and visually inspect.** Render every page to PNG
   (`pdftoppm -r 50 -png deck.pdf tmp/p`) and inspect every image with the
   file-read tool (for PowerPoint, convert a copy first with
   `soffice --headless --convert-to pdf --outdir tmp deck.pptx`). Never judge
   slides from source alone. If you cannot view images, ask the user to check.
5. **Review** against §9 with slide-numbered findings (and what works well).
   Repeat until clean.
6. **Rehearsal pack:** notes handout PDF plus scripts with running times.

## 9. Acceptance checks

Build and fit:
1. Compiles cleanly with zero errors or missing-font warnings; page count
   equals planned slides plus pause steps.
2. Zero overflow, clipping, or awkward empty bottom halves; footnotes and
   footer elements never collide.

Content and flow:
3. Slide titles (and any optional leads), read in sequence, tell a coherent
   story.
4. Opening establishes problem, scope, and credibility; each slide has one
   clear job supported by quantitative or visual evidence.
5. Terms are defined at first use; limitations are stated honestly; citations
   are formatted cleanly with `#footnote` / `#footcite` and verified.
6. Ending leaves the audience with clear quantitative takeaways and contact
   info (`closing-slide`); backup slides follow `#show: appendix` without
   inflating the main slide total.

Visual discipline:
7. Pure-black minimalist default (or one institutional accent used only on
   titles and structural anchors); bold/italic text remains in ink.
8. Zero AI-chrome clutter: no unrequested title rules, tinted bullet cards,
   dashed boxes, pill badges, `[Logo]` boxes, or detached gray sample-data
   stickers.
9. High data-ink ratio: direct curve labels, clean three-line tables with
   tabular numerals, small multiples aligned cleanly, native syntax-highlighted
   code without awkward wrapping.
10. Typography and geometry match [references/visual-style.md](references/visual-style.md);
    no top-level `#set` leaks across slides; PowerPoint builds pass
    `powerpoint/source/validate.py`.

Script and facts:
11. Every slide has a speaker note, timing, and cue phrases fitting the time
    budget.
12. All numbers, units, versions, and references match the source; private
    details stay marked placeholders.

## Related skills

- `scientific-poster` adapts the same figures and findings into a Swiss-grid
  poster (`sci-propos-poster:0.2.0`).
- `scientific-writing` handles the accompanying paper, technical report, memo,
  and cover letter (`sci-propos-writing:0.2.0`).

## Sources

Rules are paraphrased; no text, slides, or templates of the sources are copied.
- E. R. Tufte, *The Visual Display of Quantitative Information* (2nd ed.,
  Graphics Press, 2001), *Envisioning Information* (1990), and *Beautiful
  Evidence* (2006).
- M. Alley, *The Craft of Scientific Presentations*, 2nd ed., Springer, 2013.
- craftscicom.org and assertion-evidence.com (message-driven planning and
  rehearsal practices).
