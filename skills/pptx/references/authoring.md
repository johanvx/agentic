# Authoring and changing slides

Use this reference for new editable decks and ordinary updates to existing PPTX files. Work from the user's content and visual requirements; do not fill gaps with invented metrics, citations, or images.

## Start with structure

A new `Presentation()` uses a default theme and size. Set `slide_width` and `slide_height` *before* adding slides if the requested aspect ratio differs. When starting from a deck, keep its master, dimensions, and theme unless the user requests a change. Inspect the actual `slide_layouts` and their names; indexes in a branded template need not match the defaults. Add slides with an appropriate layout and fill the existing title/content placeholders before drawing everything as independent text boxes.

When the user supplies a template alongside a reference deck, inspect the reference deck's layout choices, typography scale, palette, and container style first. Match that visual system using the template's native layouts and placeholders instead of overlaying custom `add_textbox` annotations or filled cards. On any template-based slide, remove unused inherited placeholders via `ph._element.getparent().remove(ph._element)` after populating the slide. Removing an unreferenced shape node in memory leaves ZIP relationships intact and prevents empty placeholders that stay hidden in headless PDF exports from appearing as overlapping edit prompts in PowerPoint.

Write a one-off script in the session scratch directory or under `tmp/` using the file-write tool. For example:

```python
import sys

from pptx import Presentation
from pptx.util import Inches

output = sys.argv[1]
deck = Presentation()
deck.slide_width = Inches(13.333)
deck.slide_height = Inches(7.5)

title = deck.slides.add_slide(deck.slide_layouts[0])
title.shapes.title.text = "Facilities update"
title.placeholders[1].text = "Operations · September 2026"

status = deck.slides.add_slide(deck.slide_layouts[5])
status.shapes.title.text = "Readiness"
body = status.shapes.add_textbox(Inches(1), Inches(2), Inches(10), Inches(2))
body.text_frame.text = "Two sites are ready for inspection."
status.notes_slide.notes_text_frame.text = "Confirm site names before presenting."

deck.save(output)
```

Run `uv run --no-project --with python-pptx tmp/pptx-task.py facilities-update.pptx` if no established Python project workflow applies. The example's layout indexes refer only to `python-pptx`'s default presentation; for an existing theme, inspect its layouts first. Replace sample text with supplied facts and remove unneeded placeholder content.

## Keep it editable and readable

Design slides so the user can edit every element cleanly in PowerPoint:

- **Native text and charts:** Use real paragraphs for lists, size and align text boxes to the chosen canvas, and prefer native PowerPoint charts (`CategoryChartData` and `slide.shapes.add_chart()`) with units, labeled axes, and verified data. Choose tables or diagrams over crowded charts, and treat rasterized charts as a last resort when editability matters.
- **Font availability:** Naming a font in `python-pptx` does not embed it in the file. Check font availability on the target machine and leave room for font substitution in the user's editor.
- **Authorized images and real editability:** Pictures inserted with `slide.shapes.add_picture()` must come from authorized assets, with image credits documented when required. Avoid external asset services without approval, and never paste a full-slide PDF or image as a background while calling the result an editable deck.
- **Readable visual hierarchy:** Include meaningful headings and source context on the slide or in speaker notes, keep contrast and typography legible at projection size, and vary layouts to match each slide's argument.

## Edit a copy, not the ZIP

Make targeted high-level edits rather than raw XML surgery:

- **Patch in place for comment-driven or incremental revisions:** When revising a deck that contains PowerPoint comments or manual adjustments, extract all comments first (see [inspection.md](inspection.md)). Load the latest `.pptx`, patch only the affected slides and shapes, and save to a new versioned path (such as `deck_v2.pptx` to `deck_v3.pptx`) rather than re-running a generator script that could overwrite manual tweaks or regress untouched layouts. Rebuild from a script only after confirming no manual layout edits exist, and report whether addressed comments were kept or removed.
- **Preserve run-level formatting:** Load a regular `.pptx` with `Presentation(input_path)`, edit the target slide and shape, and save to a new path. Assigning `shape.text` or `shape.text_frame.text` clears existing paragraphs and run-level styling, so inspect paragraphs and runs for small text substitutions.
- **Check non-obvious containers:** Inspect groups, tables, charts, speaker notes, and master-derived elements before claiming a slide is fully updated.
- **Respect `python-pptx` API limits:** `python-pptx` can append new slides, but it has no fidelity-preserving public API to duplicate, reorder, or combine arbitrary slides across decks. Do not copy slide XML or delete relationship parts by hand, because manual ZIP edits break links to layouts, notes, charts, and media.
- **Handle templates and legacy formats properly:** A `.potx` template or legacy `.ppt` file needs a verified conversion or compatible application, not a renamed file extension. If exact duplication or complex template surgery is needed, discuss using PowerPoint or another tested tool.

Public documentation: [python-pptx presentations](https://python-pptx.readthedocs.io/en/latest/user/presentations.html), [slides and layouts](https://python-pptx.readthedocs.io/en/latest/user/slides.html), [charts](https://python-pptx.readthedocs.io/en/latest/user/charts.html), and [speaker notes](https://python-pptx.readthedocs.io/en/latest/user/notes.html).
