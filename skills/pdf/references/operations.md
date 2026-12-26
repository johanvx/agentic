# Reading, rendering, and editing PDFs

Use this reference for ordinary PDF operations. Verify dependencies on the machine; these examples do not install system tools or change the user's project environment.

## Extract and inspect

`pdfinfo input.pdf` reports page count and document metadata when Poppler is installed. For a text sample, use `pdftotext -f 1 -l 3 -layout input.pdf tmp/pdf-sample.txt`, then open the result with the file-read tool (or read short PDFs directly when the host supports native PDF reading). Remove `-layout` if its spacing obscures reading order. For large files, extract only relevant pages rather than dumping the whole document into context.

When `pdftotext` is unavailable, write a short task-specific script to `tmp/pdf-text.py`:

```python
from pathlib import Path
import sys
from pypdf import PdfReader

source, destination = sys.argv[1:3]
document = PdfReader(source)
if document.is_encrypted:
    raise SystemExit("Encrypted PDF: arrange authorized access first")

sections = []
for number, page in enumerate(document.pages, start=1):
    sections.append(f"[Page {number}]\n{page.extract_text() or ''}")
Path(destination).write_text("\n\n".join(sections), encoding="utf-8")
```

Run `uv run --no-project --with pypdf tmp/pdf-text.py input.pdf tmp/pdf-text.txt` (or use the project's established Python tooling). Read the output file. Empty text does not imply an empty page: check a rendered page for scans, text drawn as outlines, or unusual layout.

For tables in a digitally generated PDF, write a task-specific `pdfplumber` script and run it with `uv run --no-project --with pdfplumber ...`. Its `page.extract_tables()` returns candidate rows and cells, not a verified spreadsheet. Record page numbers and compare headers, merged cells, blank entries, and totals against a rendered page before exporting CSV. Scanned tables need OCR and extra manual checking.

## See the page

Inspect rendered images whenever visual layout or form appearance matters:

- **Poppler (`pdftoppm`):** Render only the needed pages with `pdftoppm -f 2 -l 2 -r 160 -png input.pdf tmp/pdf-page`, check the generated filename, and open the PNG with the file-read tool. Raise `-r` only when finer detail is needed, because high-resolution renders consume more time and image context.
- **Python fallback (`pypdfium2`):** If Poppler is absent, render selected pages to PNG with a small `pypdfium2` script via `uv run --no-project --with pypdfium2 --with pillow ...`.
- **Form rendering pitfall:** With `pypdfium2`, always call `PdfDocument.init_forms()` **before** retrieving a page, or saved form field values may render blank.
- **Verification honesty:** Never claim visual verification until an image or native PDF page has actually been examined.

## Reorganize or produce pages

Use these targeted routes for page manipulation, extraction, protection, and generation:

- **Reorder, slice, or merge pages (`pypdf` / `qpdf`):** Use `PdfWriter.append(source)` to copy pages and `PdfWriter.append(source, pages=(start - 1, end))` for an inclusive 1-based range `start`–`end` (Python end indices are exclusive). Append inputs in order, write to a new file, and verify the output page count. If `qpdf` is installed, check its `--help` for version-specific syntax instead of assuming flags.
- **Document-level metadata and redaction limits:** Copying pages does not automatically preserve bookmarks, attachments, annotations, or interactive forms. When merging forms with colliding field names, namespace them with `add_form_topname()` (see the [pypdf merging guide](https://pypdf.readthedocs.io/en/stable/user/merging-pdfs.html)). Visually verify rotations and overlays, and never treat cropping or a black rectangle as secure redaction—underlying content remains in the PDF.
- **Extract embedded raster images (`pdfimages`):** List candidates with `pdfimages -list input.pdf`, then extract originals with `pdfimages -all input.pdf tmp/pdf-image`. Unlike page rendering, this extracts only embedded bitmaps (not vector graphics or text); inspect each extracted file and its page association before naming figures.
- **Overlays and watermarks:** `pypdf` can merge a PDF page over or under existing content. Check orientation, page dimensions, stacking order, and the rendered result, and get agreement before altering a signed document.
- **Password protection:** Follow the [pypdf encryption guide](https://pypdf.readthedocs.io/en/stable/user/encryption-decryption.html) and explicitly choose a supported AES algorithm (installing `cryptography` if needed), because `pypdf`'s default algorithm is too weak for new secure PDFs. Work only on authorized documents, pass passwords safely outside commands, scripts, or chat logs, and never claim PDF passwords replace proper access control.
- **Create a new PDF:** Prefer the project's existing export or build pipeline when one exists. For a standalone generated report, use `reportlab` via `uv run --no-project --with reportlab ...`, choose page size and fonts deliberately (especially for non-Latin text), and render the output to verify that text actually fits on the page.

## Public API documentation

- [pypdf documentation](https://pypdf.readthedocs.io/en/stable/) (page operations, extraction, and forms)
- [pdfplumber documentation](https://github.com/jsvine/pdfplumber#readme) (text positions and table detection)
- [ReportLab user guide](https://www.reportlab.com/docs/reportlab-userguide.pdf) (PDF generation)
- [pypdfium2 documentation](https://pypdfium2.readthedocs.io/) (rendering)
