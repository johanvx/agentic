---
name: scientific-presentation
description: Plan, write, build and review minimalist, high-signal scientific and engineering talks combining Edward R. Tufte's high data-ink, zero-chrome visual discipline with Michael Alley's message-driven structure in Typst (sci-propos-presentation 0.3.0), PowerPoint (9-layout pure-Python .potx templates), or LaTeX Beamer. Use for conference and seminar talks, thesis defences, course lectures, design reviews, group meetings, internship reports and outreach talks, including speaker scripts, cue sheets, notes handouts, slide critiques and ports between formats.
compatibility: Typst 0.15 with sci-propos-presentation 0.3.0 (Touying 0.8) for Typst decks; PowerPoint or LibreOffice for the .potx templates; poppler (pdftoppm, pdfinfo) to render and check pages; uv or local Python with python-pptx for PowerPoint building and inspection.
---

# Scientific presentations

This skill turns research and engineering material into clear, high-signal
talks that an audience can follow and verify. It combines **Edward R. Tufte's**
visual discipline (high data-ink ratio, zero-chrome layout, direct labeling,
small multiples, restrained neutral grays) with **Michael Alley's**
message-driven storytelling (clear claim flow, strong visual evidence, spoken
scripts rehearsed in your own words) — without rigid slide dogma:

- **Three-zone visual separation:** split every slide into a pure-grayscale
  **content zone** (color reserved primarily for charts and data), a quiet
  muted-gray **navigation zone** in the bottom-right (section title + `n / N`),
  and a restrained **identity zone** (top-right logo + optional bottom-left
  institution/group name or independent second logo).
- **Audience-matched genre (`Peer` vs `Broad` slider):** keep the same Tufte
  grayscale visual discipline in every venue, while adjusting title style,
  text density, and methodological depth to the audience — concise topical
  titles and structurally traceable verification chains for `Peer` venues,
  versus 3-second question/plain-conclusion headlines and single-visual
  anchors for `Broad` venues.
- **First-class visual + concise text layouts:** side-by-side figure-and-point
  splits (`cols`), small-multiple plot comparisons, clean three-line tables,
  and tight bullet lists are all first-class layouts — choose whichever form
  best serves the evidence.
- **Zero-chrome restraint (anti-AI-style decoration):** pure-black ink
  (`#141414`) on white paper (`#ffffff`) with low-chroma neutral grays by
  default. Never add default title underlines, colored side-stripe cards,
  dashed borders, pill badges, colored level-1 bullets or full sentences, or
  detached gray placeholder stickers.

| Format | What to use |
|---|---|
| Typst + Touying | `sci-propos-presentation:0.3.0` (with `sci-propos-core:0.3.0`), [references/typst.md](references/typst.md) |
| PowerPoint | `presentation-sans.potx` or `presentation-serif.potx` (9 layouts), [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md) |
| LaTeX Beamer | Minimalist guidance in [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md) |

## 1. Find the tools first

The packages and templates live in the **`sci-propos`** repository. They
aren't on Typst Universe yet, so check before building:

1. **Typst package.** Compile a two-line test file:
   `#import "@preview/sci-propos-presentation:0.3.0": *` then
   `#show: presentation-theme`. If it fails with "package not found", look for
   a `sci-propos` checkout in the user's folders and run
   `./scripts/install-local.sh` from its root. On macOS/Linux, that script
   symlinks `core/`, `presentation/`, `writing/`, and `poster/` into Typst's
   local `preview/sci-propos-<name>/0.3.0/` folder; on Windows, copy or symlink
   them to `%APPDATA%\typst\packages\preview\sci-propos-<name>\0.3.0\`. Ask
   before modifying system folders.
2. **PowerPoint templates** are in the checkout's `powerpoint/` folder, built
   and validated in pure Python (`uv run --with python-pptx ...`).
3. **Nothing found?** Ask the user for the repository. If they prefer, build
   from the rules in this file and say so.

Work files (renders, contact sheets, extracted text) go in the session scratch
directory (when available) or the project's `tmp/` folder, never beside the
user's sources. For Python steps, prefer `uv` (`uv run --no-project --with
python-pptx ...`); in offline or restricted environments, fall back directly to
a local Python environment that already has `python-pptx` installed. If neither
is available, ask the user which Python to use.

## 2. Settle the brief

Before designing anything, know the following. Ask only for what the request
and files don't already tell you.

- **Audience & genre tier (`Peer` vs `Broad`):** field, level, what they
  already know, and any skepticism toward the claim. Infer the tier from the
  occasion and **confirm with the presenter**:
  - **`Peer`** — formal specialist or review venues (thesis defence, group
    meeting, design review, specialist conference session).
  - **`Broad`** — relaxed or cross-level venues (undergraduate salon,
    recruiting talk, cross-disciplinary exchange, broad plenary, outreach).
- **External vs. internal occasion (orthogonal to tier):** external talks
  (conferences, salons, recruiting, invited seminars) vs. internal talks
  (group meetings, course lectures, internal reviews) — determines bottom-left
  identity color or logo treatment independently of `Peer`/`Broad`.
- **Delivery vs. offline readability:** confirm whether the deck is a **live
  visual anchor** (default) or an explicitly requested **offline leave-behind
  document**. Never cram prose onto live slides for offline readability; use
  a Notes Handout (§6) or companion document when offline reading is needed.
- **Scope boundary:** which modules or topics are covered by other speakers in
  the same session and must **not** be expanded in this deck.
- **Length:** minutes, hard or soft limit, and time for questions.
- **Central message:** the one sentence the audience should remember.
- **Format, language, emphasis mode, and style:**
  - **Format & locale:** Typst, PowerPoint, or Beamer; `en` or `zh-Hans`; sans
    (default) or serif.
  - **Emphasis & identity accent:** **pure grayscale (default)** vs.
    **grayscale frame + surgical low-saturation semantic emphasis (opt-in)**,
    plus an optional institutional accent color for the external bottom-left
    identity footer.
  - **User-supplied template and sample precedence:** when the presenter
    supplies an existing `.pptx` or `.potx` template alongside a reference
    sample deck, treat that template and sample as the highest-priority visual
    baseline. Inherit its color palette, borderless layout habits, table
    font-size floor, and header/footer chrome over the default `sci-propos`
    grayscale frame, and do not introduce an unapproved third semantic accent
    color or extra gray note boxes, because mismatched chrome breaks visual
    continuity with the team's house deck (see
    [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md)).
- **Placeholders:** presenter, affiliation, date, optional top-right and/or
  independent bottom-left logo, photos, and data the presenter will supply.
  Never invent private details or fabricated numbers; keep reusable files free
  of them.

## 3. Plan from messages

Plan the logical arc before building slides:

1. **Message outline.** Write each slide's intended point as a concise
   sentence in a plain list. Read the list alone: it must tell the talk's story
   without gaps, scope creep, or repetition. Agree on this outline with the
   presenter.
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

**Audience–genre slider (`Peer` vs `Broad`)** — dial between these two poles
rather than forcing one density everywhere:

| Dimension | `Peer` (specialist / review) | `Broad` (cross-level / engaging) |
|---|---|---|
| **Slide role** | Live anchor, **structurally traceable** (not paper-like prose; full offline detail goes to Notes Handout) | Strictly **live visual anchor**; never pad slides for offline reading (use Notes Handout if needed) |
| **Titles** | Concise noun-phrase topics by default; finding headlines & `#lead` opt-in | 3-second **question** or **plain-language conclusion** headlines; avoid niche jargon in titles |
| **Text density** | 1–2 concise bullet levels (3–5 items, 1–2 lines each) | **1 core visual + 1–2 short phrases**; no 2-level nested bullet lists |
| **Methods & equations** | Full method evolution intact; skip mechanical algebra, state method/assumption bridging A → B; schematics + key equations | Core intuition + 1–2 representative results on main path; move full derivations & secondary benchmarks to Backup; iconic equations allowed **only** as annotated visual anchors (2–3 labeled physical terms, no derivation) |
| **Opening bridge** | Direct entry into domain problem, gap, and research question | Bridge from the audience's existing courses, physical intuition, or familiar examples |

Talk recipes — adapt to the occasion and state which one you used:

| Talk | Opening | Body | Ending |
|---|---|---|---|
| Conference talk (10–20 min) | Clean `title-slide` (centered or `image:` split); brief outline or jump straight in (`section-slides: false`) | Problem & significance, method, 2–3 quantitative results (small multiples or figure + takeaways) | `closing-slide` with 2–3 key takeaways & contact; backup slides after `#show: appendix` |
| Invited seminar (45–60 min) | `title-slide`; `outline-slide`; shared background | 3–4 parts with `section-slides: true`, mixing plots, equations, and `focus-slide` transitions | `closing-slide` with summary, contact, and optional QR code; backup slides |
| Thesis defence | `title-slide`; `"thesis"` outline with subsections and slide numbers; scope of covered chapters | One part per chapter or paper; quantitative comparisons and limitations | Brief acknowledgments, then `closing-slide` summarizing contributions; backup slides |
| Course lecture | `title-slide`; `outline-slide`; learning goals | Short sections; equations with `callout`, code beside output, worked examples | `closing-slide` with summary, readings, or homework pointers |
| Group meeting (short check-in) | `title-slide`; the week's core question | Latest plots/tables side by side (`cols`); open issues and failure modes | `closing-slide` stating the decision or help needed |
| Engineering / architecture review (30–60 min `Peer`) | `title-slide`; ruled `01` `outline-slide`; problem & explicit **Scope / Non-Goals** slide | Architecture diagram, pipeline/memory strip, direct-labeled comparison bars, aggregated test tables, defect root-cause code block, explicit unmeasured/deferred boundaries | Two-column `closing-slide` (`cols(divider: true)` / `Two Columns Divided`): **Decisions Needed** \| **Next Steps**; backup slides after `#show: appendix` (`A1`, `A2`) |
| Team design review | `title-slide`; requirement or specification | Trade-off matrix (three-line table), prototype plots, verification results | `closing-slide` with the recommendation and next milestone |
| Internship / industry report | `title-slide`; business or engineering problem | Method, measured latency/cost/accuracy gains | `closing-slide` with recommendation and deliverables |
| Outreach | `title-slide(image: ...)` with a clear visual | Full-canvas visuals (`empty-slide`) and short plain statements | `closing-slide` with one memorable takeaway and QR link |

## 4. Structure

- **Title slide.** Specific title, presenter, affiliation, and date. Centered
  by default; omit the subtitle unless it adds real context (e.g., defence
  designation, course session, venue). For Chinese covers, keep metadata in
  pure black ink (no accent color on names): for solo talks, omit `报告人：`
  and place name and date on separate lines; for multi-role team/defence
  covers, align role–name pairs in a centered two-column block (`项目负责人 /
  项目成员 / 指导老师`) with the school/college on its own centered line.
  Keep clear separation between any top-right logo and the title block. Logos
  are omitted unless supplied (`logo: none`, `logo-on: "title-only"` by
  default) — never render empty `[Logo]` placeholder boxes. Use
  `title-slide(image: ...)` (PowerPoint `Title Split`) when a strong visual
  clarifies the domain or apparatus.
- **Speaker / team profile slide (resume-list layout).** Omit portraits unless
  explicitly requested. Never pack prose paragraphs into bullet items; use a
  minimalist resume layout — bold section headers + `1 pt` thin horizontal
  rules + aligned columns, with **dates/periods right-aligned in the rightmost
  column**. Keep technical depth for the body slides and spoken narration
  rather than crowding the profile slide.
- **Outline.** Call the slide "Outline" (`目录` in Chinese). Two built-in
  styles:
  - `"parts"` (default): clean numbered section list;
  - `"thesis"`: sections and subsections with dotted leaders and slide numbers.
  Do not add explanatory paragraphs below section names — speak them instead.
- **Section dividers.** Automatic section pages open each `= Section` by
  default (`section-slides: true`), highlighting the active section and muting
  inactive ones. Set `section-slides: false` for tight conference talks where
  extra divider slides break flow.
- **One clear purpose per slide.** Prefer two uncluttered slides over one
  cramped page, or pair two directly comparable plots as small multiples using
  `cols`.
- **Emphasis transitions.** Use `focus-slide[...]` sparingly for a single
  pivotal question or transition statement on a solid dark canvas.
- **Ending (`closing-slide`).**
  - **Research & technical talks** end on a `closing-slide(title: [Summary], contact: ..., qr: ...)[...]`
    holding two to four concise quantitative takeaways (optionally beside a
    small figure or QR code) plus contact details. Leave this slide visible
    during Q&A.
  - **Minimal thank-you / Q&A** works by calling `#closing-slide(contact: ...)`
    without a title or body when a summary slide precedes it. Never tuck a tiny
    thank-you line into the bottom corner of a dense final content slide —
    give it a standalone closing slide with large centered text.
  - **Backup slides** follow `#show: appendix`: they show their own appendix
    number (`A1`, `A2` under `Appendix` / `附录`) without inflating the main
    slide total.
- **Three-zone header, footer & numbering.** The title slide counts as slide 1
  with its number hidden (`count-title: true`), so slide 2 shows `2 / N`. Pause
  steps do not advance the number. Across Typst, PowerPoint, and Beamer:
  - **Top-left:** concise slide subtitle/topic (clear of the top-right logo);
    avoid concatenating `Section: Subtitle` in the top-left.
  - **Bottom-right (navigation zone):** unbolded muted gray (`#5E616D`) section
    title immediately left of `n / N` at consistent coordinates.
  - **Bottom-left (identity zone):** optional regular-weight institution/group
    name (institutional accent color for external talks, muted gray or omitted
    for internal talks) **or** an independent second logo distinct from the
    top-right logo.

## 5. Writing and designing a slide

### 5.1 Titles and optional leads

- **Match title style to tier:**
  - **`Peer`:** default to a crisp, restrained noun-phrase topic or subtitle
    (e.g., "Spatial accuracy and runtime at matched error") in pure ink
    (`#141414`, bold/semibold). Finding headlines and `#lead[...]` takeaway
    lines are opt-in when they genuinely sharpen scanning.
  - **`Broad`:** default to a 3-second **question headline** (framing an
    intuitive conflict or puzzle) or **plain-language conclusion** without
    niche jargon, keeping the audience listening rather than decoding.
- **Length & hygiene (both tiers):** keep titles to 1 line when possible (at
  most 2 lines), sentence case, no final period (no trailing `。` in Chinese),
  and never prefix them with the section title (`Section: Topic` duplicates
  the bottom-right locator and crowds the top-right logo).

### 5.2 Evidence, layouts, emphasis, and academic typography

Choose the visual or structural form that maximizes data-ink ratio:

| What you need to show | Preferred form |
|---|---|
| Two related plots or conditions | Small multiples side by side (`cols` / `Two Columns`) |
| Borderless side-by-side comparison or decisions | Open two columns separated by a thin neutral hairline (`cols(divider: true)` / `Two Columns Divided`) |
| Plot or equation + key takeaways | Balanced two-column figure + concise bullet list (`cols`) |
| Architecture, pipeline, or memory layout | Crisp box-and-arrow dependency graph, numbered pipeline strip, or segmented bit/index strip above concise bullets (`hrule()` separator) |
| Parts of a rig, system, or geometry | Image with direct call-out labels (`annotate`, ≤ 4 labels) |
| Trend, convergence, or baseline vs. proposed | Direct-labeled vector plot or axis-free horizontal comparison bars (gray baseline vs. semantic proposed bar) |
| Comparison across methods or metrics | Clean three-line booktabs table (or borderless neutral `tinted` table for dense 4–5 col `Peer` grids) with tabular numerals |
| Key governing equation or theorem | Equation + headerless `symbol-legend` or quiet `callout` block |
| Software / algorithm behavior or defect root cause | Native syntax-highlighted neutral code block (`#f5f6f7`) with aligned inline comments |
| Structured takeaways or constraints | Concise bullets: 3–5 items, 1–2 lines each, parallel grammar |

- **Text density, pacing & equations by tier:**
  - **`Peer`:** default to top-aligned vertical rhythm (`profile: "peer"`,
    `content-align: top`) so multi-block technical slides hold a steady top
    baseline across transitions; keep 1–2 concise bullet levels (3–5 items,
    1–2 lines each) and one cohesive topic per slide (avoid multi-topic
    grab-bags). In long talks (20–40 slides), break up consecutive text-only
    slides (≤ 2–3 in a row) with a diagram, pipeline/memory strip, comparison
    bar, table, or annotated code block. For internal group meetings, avoid
    stretching flat inventories of ten or more filenames or checklist rows
    across consecutive main slides; group those items by functional
    responsibility on the main path and move the full table to Backup slides or
    Speaker Notes, because line-by-line inventories stall live discussion and
    force undersized table fonts.
  - **`Broad`:** default to vertically centered spacious anchors (`profile:
    "broad"`, `content-align: horizon`), cap each content slide to **1 core
    visual + 1–2 short phrases**, and avoid 2-level nested bullet lists. Iconic
    governing equations are allowed sparingly **as annotated visual anchors**
    (point directly to the physical meaning of 2–3 key terms; never show raw
    multi-line derivations).
- **Two body-emphasis modes (set in Brief; pure grayscale by default):**
  - **Pure grayscale (default):** slide titles and level-1 bullets use bold or
    semibold `#141414`; level-2 prose uses regular `#47484C`. Emphasize key
    terms or headline numbers inside level-2 prose by pulling them back to
    bold `#141414` — luminance and weight carry hierarchy without color.
  - **Grayscale frame + surgical semantic emphasis (opt-in):** cap the deck to
    **at most two low-saturation semantic accent colors** (`accent` for
    solutions/methods/deliverables/positive gains and `warn` for pain
    points/legacy limits/risks/unmeasured boundaries/high-severity defects;
    matching any supplied house master). Keep **slide titles pure ink
    `#141414`**, enforce strict category consistency (same category = same
    color), at most **1 color anchor** in any topic/lead sentence, and **100%
    pure black inside bullet bodies and table cells**. Keep chart series
    colorblind-safe (prefer crimson vs. cobalt blue + line-style encoding over
    dark red vs. dark green).
- **Abbreviations, equations & symbol legends:**
  - Spell out domain acronyms at their **first appearance in body text** (e.g.,
    `中文全称（English Full Name，ACRONYM）` or `English Full Name (ACRONYM)`).
    If an acronym first appears in a **slide title**, keep the title concise
    and defer expansion to the first body appearance (exempt only under severe
    space constraints).
  - Strictly distinguish italic physical variables from upright Roman text
    subscripts (e.g., $k_{\mathrm{eff}}$, $\Sigma_{\mathrm{tr}}$). Never
    render math subscripts with plain-text underscores (`k_eff`) on slides.
  - When listing symbol definitions beside an equation, drop redundant headers
    (e.g., "核心物理量"), bullets, and colons; use a clean **two-column
    left-aligned `Symbol   Meaning` block** (`symbol-legend`) with wide
    spacing, rendering symbols in the **same serif math font** as the equation
    and meanings in the body sans font.
  - In non-English technical decks (such as Simplified Chinese), keep code
    identifiers, API names, and established domain terms in their original
    English in **neutral dark-ink monospace** (do not tint inline code
    identifiers with the semantic accent color, which creates visual speckle on
    code-dense slides). Keep compound code operators such as `->` or `::`
    unbroken on one line, and check rendered pages for orphan CJK closing
    punctuation (`。`, `，`, `；`, `、`, `)`) wrapping alone onto a new line
    after an inline monospace run.
- **UI / system schematics decoupled from prose:** keep software or web UI
  mockups as crisp **black-line wireframes on white** (color only on data
  curves or essential status markers), and move explanatory text **outside the
  frame** (callout lines or left-wireframe / right-bullets split at readable
  body size).
- **Direct labeling & provenance:** label curves, bars, and axes directly on
  plots. Do not scatter tiny `< 16 pt` gray annotation notes across slides;
  keep essential benchmark provenance in readable body text or move full
  environment details to Speaker Notes.
- **References:** attach a numbered `#footnote[...]` or `#footcite(<key>)`
  directly to the cited claim or figure, formatted cleanly (`Author, Journal
  vol, pages (year)`). Reserve full reference lists for `bibliography-slide`
  when needed.
- **Anti-AI-chrome rules:**
  - **Readability & list depth:** enforce a hard projected floor equivalent to
    **`≥ 16 pt` on PowerPoint's 960 × 540 pt canvas** (`≥ 14 pt` on Typst's
    `841.89 × 473.56 pt` canvas, `0.877×` ratio) across all body text and table
    cells; cut tiny gray notes and redundant parenthetical glosses, split
    inline comma/semicolon lists into bullets, and keep list nesting at ≤ 2
    levels (`Peer`) or 1 level (`Broad`).
  - **No decorative chrome:** do not draw horizontal title rules unless
    requested (`title-rule: false` default), and never wrap bullets in tinted
    cards, colored side-stripe boxes, dashed frames, or pill tags; use open
    borderless columns with thin neutral hairlines (`cols(divider: true)`,
    `hrule()`, `Two Columns Divided`) instead.
  - **Clean canvas:** never leave placeholder boxes or verbose instructional
    text on slides.

### 5.3 Facts, data, and visual integrity

- Verify every number, equation, unit, version, and citation against the
  primary source, and **conserve certainty across slides and scripts**: never
  escalate hedged findings (`point to`, `helped limit`) into unqualified
  claims (`proved`, `eliminated`) in `Broad` headlines, `#lead` lines,
  `closing-slide` takeaways, or spoken narration. Never fabricate data; if
  mock data is needed for a layout prototype, state so clearly in the
  conversation or speaker notes rather than plastering repeated badges across
  slides.
- **Like-for-like comparisons and provenance:** verify that every ratio or
  improvement claim compares identical metrics under matching scope. Never
  divide one method's measured peak memory delta by another's estimated
  resident structure to claim a peak-memory reduction, and state the scale
  precondition whenever a summary range omits small cases. When attributing
  refactor changes, separate the upstream main baseline from intermediate
  prototypes, and verify cited commit hashes and source line anchors against
  the exact reviewed snapshot and raw logs rather than intermediate drafts.
- **1-to-1 case-to-figure verification (both tiers):** for every experimental
  or numerical benchmark, verify slide-by-slide that the described case,
  geometry/apparatus schematic (any cross-section must pair with a
  planar/radial locator view), operating-condition/parameter figure, and
  result curves belong to the exact same case. Never borrow figures across
  cases.
- **Methodological depth by tier:**
  - **`Peer`:** preserve the complete method evolution chain (baseline →
    refinement A → refinement B) without skipping steps; omit mechanical
    algebra, but state clearly what method/assumption bridges A to B and pair
    core mechanism slides with schematics and key equations so the logic is
    structurally traceable.
  - **`Broad`:** keep the main path lean (core intuition + 1–2 representative
    results) and move full derivations and secondary benchmarks to Backup.
- Code shown next to its output must match the code that produced it.
- Reuse one shared figure source (e.g., `figures.typ`) across the talk, report,
  and poster so numbers and visual style never drift.

## 6. Notes, cue sheets, rehearsal, and handout

- **Rehearsal script** in `#speaker-note[...]` (or PowerPoint Notes) for every
  slide: written for the ear in short sentences with **Given–New transitions**
  bridging each slide from the previous takeaway, core causal points in main
  clauses with accurate connectors (cause vs. purpose vs. partial attribution),
  estimated duration, and a running time total.
- **Key phrases:** list 3–5 cue phrases under the script so the presenter speaks
  naturally rather than reading verbatim. Mark the opening and closing
  sentences to memorize.
- **Standalone Cue Sheet (no Presenter View):** when the venue mirrors screens
  and Speaker Notes cannot be seen live, optionally produce a compact
  slide-numbered cue sheet (1–2 short lines per slide: opening hook + key
  numbers + transition phrase + target duration).
- **Spoken register discipline:** keep delivery serious, restrained, and
  high-signal. Occasional understated, deadpan humor is fine when it arises
  naturally; **never** use hype, cheesy motivational phrasing, or gamified
  buzzwords on slides or in scripts/cue sheets.
- **Secondary details** (caveats, extra derivations, full experimental
  settings) belong in the speaker notes, keeping the slide uncluttered.
- **Notes handout:** compile Typst with `handout: "notes"` (or
  `--input handout=notes`) to place each slide above its notes; in PowerPoint,
  export Notes Pages to PDF. Distribute the PDF rather than raw slides.
- **Companion handouts, guides, and printed scripts:** apply the same visual
  restraint as the deck — monochrome ink (`#121212` / `#141414`) on white with
  minimal or zero accent color, restrained inline bolding (headings and labels
  only), zero tiny explanatory footnotes or gray captions, and short separate
  bullet items instead of long inline comma/semicolon-chained lists.

## 7. Visual style & format references

Default to three-zone separation with a pure-grayscale content canvas (`#141414`
and `#47484C` on `#ffffff`), muted-gray bottom-right navigation (`#5E616D`),
optional identity zone (top-right logo + bottom-left regular-weight unit name
or independent second logo), sans-serif by default, and one PDF page per
planned slide/step. Read the matching reference before building or reviewing
layout:

- **Palette, three-zone rules, sizes, geometry, and common slide types:** [references/visual-style.md](references/visual-style.md)
- **Typst (`sci-propos-presentation:0.3.0` API, options, helpers, pitfalls):** [references/typst.md](references/typst.md)
- **PowerPoint (9-layout pure-Python `.potx`, `--audit-deck`, engineering pitfalls), porting, and LaTeX Beamer:** [references/powerpoint-and-beamer.md](references/powerpoint-and-beamer.md)

## 8. Workflow

1. **Brief** (§2, including scope boundaries and emphasis mode) and **message
   outline** (§3), agreed with the presenter.
2. **Spec** (optional for multi-author builds): a concise `DESIGN.md` listing
   global settings and per-slide title, optional lead, visual/evidence, source
   notes, script, and timing.
3. **Build** with `sci-propos-presentation:0.3.0`, the PowerPoint `.potx`, or
   Beamer using the references above.
4. **Render and visually inspect.** Render every page to PNG
   (`pdftoppm -r 50 -png deck.pdf tmp/p`) and inspect every image with the
   file-read tool (for PowerPoint, convert a copy first with
   `soffice --headless --convert-to pdf --outdir tmp deck.pptx`). Never judge
   slides from source alone. If you cannot view images, ask the user to check.
5. **Review** against §9 with slide-numbered findings prioritized from logic,
   facts, and certainty conservation down to structure, density, and visual
   polish (plus what works well), giving concise Before → After rewrites for
   title or bullet fixes. Repeat until clean.
6. **Rehearsal pack:** notes handout PDF (or standalone cue sheet) plus scripts
   with running times.

## 9. Acceptance checks

Build and fit:
1. Compiles cleanly with zero errors or missing-font warnings; page count
   equals planned slides plus pause steps.
2. Zero overflow, clipping, or awkward empty bottom halves; footnotes,
   top-right logo, and bottom left/right footer elements never collide.

Content, scope, and academic rigor:
3. Slide titles (and any optional leads), read in sequence, tell a coherent
   story and respect agreed scope boundaries (no encroachment on co-presenters'
   sections).
4. **1-to-1 case-to-figure match (both tiers):** every numerical/experimental
   case matches its geometry schematic (cross-sections paired with
   planar/radial locators), operating-condition plot, and result curves with
   zero cross-case borrowing.
5. **Tier-specific rigor & density:**
   - **`Peer`:** progressive methods/corrections show every step without gaps,
     mechanism slides pair schematics with key equations, and methodology is
     structurally traceable (without turning slides into dense paper prose).
     Internal group meetings aggregate large filename inventories by role on
     the main path and move full per-item tables to Backup slides or Speaker
     Notes.
   - **`Broad`:** main path is trimmed (full derivations and secondary
     benchmarks moved to Backup), slides stay within 1 visual + 1–2 short
     phrases (no 2-level nested lists), titles are 3-second questions or plain
     conclusions, iconic equations are annotated, and the opening bridges from
     audience knowledge.
6. Acronyms are expanded at first body appearance (deferred cleanly from
   titles), physical variables use italic symbols with upright text subscripts
   (no plain-text `_`), and citations are formatted cleanly and verified. In
   mixed-language decks, code identifiers stay in original English neutral-ink
   monospace (not tinted with semantic accent color), compound operators stay
   unbroken on one line, and rendered PNGs show zero orphan CJK closing
   punctuation after inline monospace runs.
7. Ending leaves the audience with clear quantitative takeaways or actionable
   two-column decisions/next steps (`closing-slide`); backup slides follow
   `#show: appendix` (`A1`, `A2`) without inflating the main slide total.

Visual discipline:
8. When the presenter supplies a template and sample deck, that house visual
   contract takes precedence: match its palette, borderless layout,
   header/footer chrome, and table font-size floor without adding an unapproved
   third semantic accent or extra gray note boxes. Otherwise, three-zone
   separation and color restraint hold: pure grayscale default (or at most two
   strictly categorized semantic accents with pure-ink `#141414` titles, ≤ 1
   anchor per topic sentence, and 100% pure black bullet/table bodies),
   colorblind-safe chart curves (no dark-red vs. dark-green), unbolded
   muted-gray bottom-right navigation (`#5E616D`), and occasion-matched
   identity elements.
9. Zero AI-chrome clutter: hard projected readability floor (`≥ 16 pt` in
   PowerPoint `960 pt` canvas / `≥ 14 pt` in Typst `841.89 pt` canvas; zero
   tiny gray notes or parenthetical clutter), no unrequested title rules,
   tinted bullet cards, dashed boxes, pill badges, `[Logo]` boxes, detached
   sample-data stickers, or leftover empty PowerPoint layout placeholders.
10. High data-ink ratio: direct curve labels, clean three-line (or borderless
    neutral tinted) tables with tabular numerals, small multiples and
    hairline-divided borderless columns aligned cleanly, black-frame UI
    wireframes decoupled from outside explanations, matching-font `Symbol
    Meaning` legends beside equations, and native syntax-highlighted code
    (or editable OMML / serif math in PowerPoint). Long `Peer` decks break up
    consecutive text-only slides (≤ 2–3 in a row).
11. Typography and geometry match [references/visual-style.md](references/visual-style.md),
    with no top-level `#set` leaks across slides. PowerPoint builds pass
    `python3 powerpoint/source/validate.py --audit-deck` and preserve user
    edits via in-place patching when iterating on a manually adjusted `.pptx`.

Script and facts:
12. Every slide has a speaker note (or cue-sheet entry), timing, and cue
    phrases fitting the time budget, in a restrained, hype-free register.
13. All numbers, units, versions, references, and **certainty/hedging levels**
    match the source across titles, summaries, and scripts. Comparative ratios
    pair identical metrics under matching scope, refactor attributions
    distinguish upstream main baselines from intermediate prototypes, cited
    source line anchors match the exact reviewed commit, and private details
    stay marked placeholders.

## Related skills

- `scientific-poster` adapts the same figures and findings into a Swiss-grid
  poster (`sci-propos-poster:0.3.0`).
- `scientific-writing` handles the accompanying paper, technical report, memo,
  and cover letter (`sci-propos-writing:0.3.0`).

## Sources

Rules are paraphrased; no text, slides, or templates of the sources are copied.
- E. R. Tufte, *The Visual Display of Quantitative Information* (2nd ed.,
  Graphics Press, 2001), *Envisioning Information* (1990), and *Beautiful
  Evidence* (2006).
- M. Alley, *The Craft of Scientific Presentations*, 2nd ed., Springer, 2013.
- craftscicom.org and assertion-evidence.com (message-driven planning and
  rehearsal practices).
