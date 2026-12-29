# Inspect and verify a PowerPoint deck

Use this reference to read a PPTX or validate an edited/generated one. Text extraction, file integrity, and visual review answer different questions; report which were actually performed.

## Map the slide content

For a one-off script, write `tmp/pptx-outline.py` (or a script in the session scratch directory) with the file-write tool:

```python
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def nested_shapes(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from nested_shapes(shape.shapes)
        else:
            yield shape


deck = Presentation(sys.argv[1])
for slide_number, slide in enumerate(deck.slides, start=1):
    print(f"\n[Slide {slide_number}]")
    for shape in nested_shapes(slide.shapes):
        if shape.has_text_frame and shape.text.strip():
            print(shape.text)
        if shape.has_table:
            for row in shape.table.rows:
                print(" | ".join(cell.text for cell in row.cells))
        if shape.has_chart:
            print("[Chart: inspect labels and data separately]")
    if slide.has_notes_slide:
        notes = slide.notes_slide.notes_text_frame
        if notes and notes.text.strip():
            print("[Notes]", notes.text)
```

Run `uv run --no-project --with python-pptx tmp/pptx-outline.py input.pptx > tmp/pptx-outline.txt` outside existing Python projects. Open the text file with the file-read tool. Checking `has_notes_slide` before accessing `notes_slide` matters: merely accessing that property can create notes in an otherwise note-free presentation. If the deck contains sensitive content, keep the outline project-local and remove it when finished.

This outline omits visuals, inherited master elements, many chart labels, and some embedded objects. A screenshot of each slide is needed to describe layout or chart appearance; the PowerPoint application may be needed for complex animations. To extract an actual picture from a shape, inspect supported picture shapes with `python-pptx` (`shape.image.blob` and `shape.image.ext`) rather than unpacking arbitrary external archives into the project. Keep slide numbers when reporting findings.

`python-pptx` does not expose a high-level comments API, so read review comment XML in memory from the `.pptx` archive with Python's `zipfile` and `xml.etree.ElementTree`. Inspect both legacy parts (`ppt/comments/comment*.xml` paired with `ppt/commentAuthors.xml`) and modern threaded parts, which live in `ppt/comments/modernComment_*.xml` alongside `ppt/authors.xml`. Resolve each comment part back to its slide number through `ppt/slides/_rels/slide*.xml.rels`.

## Verify the result

- Reopen the output with `Presentation(output_path)` and compare slide count, notes, visible text, table entries, and editable charts with the request. `unzip -t output.pptx` checks container integrity, not whether PowerPoint renders it correctly.
- **Render slides locally when tools exist:** Create a fresh directory per deck (`mkdir -p tmp/pptx-preview`), convert to PDF with `soffice --headless --convert-to pdf --outdir tmp/pptx-preview output.pptx`, and render PNGs with `pdftoppm -png -r 120 tmp/pptx-preview/output.pdf tmp/pptx-preview/slide`. Open **every** slide image with the file-read tool on a full build. After a targeted in-place patch, re-render and inspect at least every modified slide via `pdftoppm -png -r 120 -f P -l P` (or `-r 150` for dense tables and diagrams).
- **Configure fonts and sandbox profiles for headless LibreOffice:** On macOS and Linux, missing East Asian template fonts render as blank boxes or wrap mixed CJK–Latin lines differently from PowerPoint, so point `FONTCONFIG_FILE` to a temporary `fonts.conf` referencing installed Office or system CJK fonts. When a sandbox blocks writes to the default user profile, pass an absolute profile URI via `-env:UserInstallation=file:///path/to/lo_profile`.
- **Renderer fallbacks and boundaries:** If the host supports native PDF reading, you can inspect the PDF directly, though per-slide PNGs remain clearest for detailed layout checks. If `pdftoppm` is missing, render PNGs with a local Python renderer such as `pypdfium2` via `uv`. Never silently install an office suite or upload the presentation to a web converter. Remember that a LibreOffice preview may substitute fonts and does not prove identical rendering in Microsoft PowerPoint.
- **Inspect layout defects on rendered PNGs:** Check each rendered slide for visual defects that text extraction cannot catch:
  - Cropping, off-slide text, and leftover empty placeholders (deliberate edge bleed can be intentional, so treat bounds warnings in context).
  - Overlapping shapes, connector or arrow labels crossing lines, and table bottom rules colliding with following headings.
  - Compound code operators breaking across lines (such as `->`), illegible projection sizes, and inconsistent spacing.
  - Missing chart scale, units, or colliding data labels.
- If no local rendering path exists, say visual QA was unavailable and ask the user to check the output in their presentation app. Do not claim the deck is polished based only on a successful save, archive test, or outline extraction.

Public API documentation: [python-pptx shape objects](https://python-pptx.readthedocs.io/en/latest/api/shapes.html) and [speaker notes](https://python-pptx.readthedocs.io/en/latest/user/notes.html).
