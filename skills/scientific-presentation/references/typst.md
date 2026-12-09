# Typst: `sci-propos-presentation`

Read this reference when building, editing, or compiling a Typst/Touying presentation with `sci-propos-presentation`.

## Minimal deck

```typst
#import "@preview/sci-propos-presentation:0.1.0": *
#show: presentation-theme.with(
  config-info(title: [A specific title],
    author: [#ph[Presenter name]], institution: [#ph[Department] · #ph[University]],
    date: datetime.today()),
  lang: "en",               // "fr", "zh-Hans", "zh-Hant"
  style: "sans",            // or "serif"
  contact: (lines: [#ph[Group] · #ph[email\@example.org]], qr: "https://example.org"),
  files: p => path(p),      // lets the theme open your logo and screenshots
)
#title-slide()  // centered and no subtitle; `image:` is the explicit alternative
#speaker-note[First sentence, learnt by heart. …]
#outline-slide()

= Results
#section-image(image("results.png", width: 100%, height: 100%, fit: "cover"))

== Heat transfer
#lead[At 20 % turbulence, heat transfer rises by 35 %, which the correlations miss#footnote[Author. Title. Journal (Year).]]
#image("stanton.svg", height: 220pt)
#speaker-note[Script … Key phrases: 20 % · 35 % · correlations miss it.]

#conclusion-slide(
  lead: [In summary, high turbulence raises heat transfer well beyond the correlations],
  points: ([First point], [Second point], [Third point]),
  figures: (mini-1, mini-2, mini-3),     // optional miniatures
)
#show: appendix
== Backup: uncertainty
#lead[The rise exceeds the uncertainty at every level]
```

`typst init @preview/sci-propos-presentation:0.1.0 my-talk` starts from the
package's template. The repository's `examples/river-sensor/` is a complete
10-minute talk, with its notes handout and PowerPoint port. The package
README is the full reference; the essentials follow.

## Theme options

Misspelled options stop the build.

- Language and fonts: `lang`, `style`, `font`, `cjk-font`, `code-font`,
  `math-font`, `math-align`.
- Look: `primary`, `base-size`, `lead-size`, `lead-weight`, `title-color`,
  `title-rule`, `content-align`.
- Structure: `slide-level` (2, or 3 for subsections), `outline-style`
  (`"parts"`, `"thesis"`, `"map"`), `numbering`, `section-label`
  (`"footer"`, `"top"`, `none`), `count-title`. Section descriptions are not
  rendered.
- Logo and files: `logo` for the header, `title-logos` for independent title
  logos, `logo-on` (`"all"`, `"content"`, `"title-closing"`, or `none`), `files`,
  `shots`, `frame-images`. A `title-logos` dictionary takes `items`, `layout`
  (`"horizontal"`, `"vertical"`, `"grid"`), `fit` (`"height"`, `"width"`),
  `size`, `columns` and `gutter`.
- Ending and checks: `contact: (photo:, lines:, qr:)`, `checks` (the lead
  flag).
- Handout: `handout: true` (no pause steps) or `"notes"` (slide above its
  notes).

## Slides and helpers

- **Slides:** `title-slide()` centers the title and hides the subtitle.
  Use `title-slide(subtitle: auto)` to opt into `config-info`. Use
  `title-slide(image:)` for left text and a right picture. Override its logo
  group with `logos:`. Other slides are `outline-slide()`, automatic section
  pages from `= Section`, and `== Title`. Use `slide(title:, section-label:,
  text-size:, show-logo:, …)[…]` for direct control. Use
  `conclusion-slide(lead:, points:, figures:, image:, contact:, questions:)`
  and `contact-slide(lead:, photo:, lines:, qr:)` for endings. Utility slides
  are `black-slide()`, `focus-slide[…]`, `empty-slide[…]`,
  `thanks-slide(title:, qr:)[links]`, `resources-slide(qr:)[links]`, and
  `bibliography-slide(bib:)`. Backup slides follow `#show: appendix`.
- **Helpers:** `lead` and built-in `footnote` handle slide messages and
  references. `footcite(<key>)` inserts a full bibliography-style reference.
  Other helpers are `annotate(picture, (x:, y:, dx:, dy:,
  label:), …)` for call-outs, `two-columns`, `aside`, `card`, `term`,
  `card-deck`, `code-panel`, `labelled`, `demo`, `numbered`,
  `algorithm-figure`, `shot`, `step`, `pipeline`, `remaining`, `qr-code`,
  `ph`, `pkg`, `small`, `tiny`, and `large`. Reserve `citet` and `citep` for
  prose or notes, not slide sources.

## Building and pitfalls

- **Building:** `typst compile deck.typ` always works; missing files show as
  placeholders. Tell the theme what exists with options or inputs:
  `logo: image("header.svg")` or `--input logo=header.svg`; `shots: ("win-1",)`
  or `--input shots=win-1,win-2`; installed fonts with
  `--input fonts="$(typst fonts | paste -sd, -)"` (PowerShell:
  `"fonts=$((typst fonts) -join ',')"`); fonts carried with the deck with
  `--font-path fonts`.
- **Pitfalls learnt:**
  - A top-level `#set` or `#show` inside a slide applies to **every later
    slide**. Scope it: `#[ #set text(17pt) … ]`, `slide(text-size:)` or
    `slide(setting: body => { … })`. Deck-wide rules go right after the
    theme's `#show`.
  - `lead` moves to the top only at the top level of a slide body, not inside
    grids. Keep each footnote attached to its cited content.
  - `#section-image(…)` immediately after `= Section` sets its picture. Section
    explanations belong in `#speaker-note[…]`, not in paragraphs on the slide.
  - `layout` gives the whole slide body; use `remaining(size => …)` to fill
    what is left.
  - Dense code: shrink one panel's `size:` (down to 12 pt), widen its column,
    or split the slide. `code-panel(size:)` works; a surrounding
    `#set text(…)` doesn't.
  - Noto CJK names differ: "Noto Sans SC" on macOS and Windows, "Noto Sans
    CJK SC" on Linux. On Linux set `cjk-font:` or pass `--input fonts`.
