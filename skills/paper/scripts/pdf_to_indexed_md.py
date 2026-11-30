#!/usr/bin/env python3
"""Batch-converts literature PDFs into page-indexed Markdown files for anchored extraction.

Inserts explicit `<!-- PAGE N -->` markers so LLMs can cite exact page numbers in
`05_lit_matrix.md` and `verify_queue.md`. Supports incremental Append mode by skipping
PDFs whose parsed Markdown is newer than the source PDF (unless `--force` is given).

Extraction backend priority:
  1. `pdftotext` (Poppler CLI — install on macOS via `brew install poppler`)
  2. `fitz` (PyMuPDF, if installed)
  3. `pypdf` (if installed)

Usage:
  python3 pdf_to_indexed_md.py paper/lit/pdfs paper/lit/parsed
  python3 pdf_to_indexed_md.py paper/lit/pdfs paper/lit/parsed --force
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def extract_with_pdftotext(pdf_path: Path) -> list[str]:
    """Extracts per-page text using Poppler's pdftotext (form-feed delimited)."""
    proc = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", str(pdf_path), "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    raw_pages = proc.stdout.split("\x0c")
    if raw_pages and not raw_pages[-1].strip():
        raw_pages.pop()
    return raw_pages


def extract_with_pymupdf(pdf_path: Path) -> list[str]:
    """Fallback extractor using PyMuPDF (fitz)."""
    import fitz  # type: ignore[import-not-found]

    pages: list[str] = []
    with fitz.open(str(pdf_path)) as doc:
        for page in doc:
            pages.append(page.get_text("text"))
    return pages


def extract_with_pypdf(pdf_path: Path) -> list[str]:
    """Fallback extractor using pypdf."""
    from pypdf import PdfReader  # type: ignore[import-not-found]

    reader = PdfReader(str(pdf_path))
    return [(page.extract_text() or "") for page in reader.pages]


def detect_backend() -> str | None:
    """Detects the best available PDF text extraction backend."""
    if shutil.which("pdftotext"):
        return "pdftotext"
    try:
        import fitz  # noqa: F401
        return "pymupdf"
    except ImportError:
        pass
    try:
        import pypdf  # noqa: F401
        return "pypdf"
    except ImportError:
        pass
    return None


def clean_page_text(text: str) -> str:
    """Normalizes excessive blank lines while preserving paragraph boundaries."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def convert_pdf(pdf_path: Path, out_md: Path, backend: str) -> int:
    """Converts a single PDF to a page-indexed Markdown file and returns page count."""
    if backend == "pdftotext":
        pages = extract_with_pdftotext(pdf_path)
    elif backend == "pymupdf":
        pages = extract_with_pymupdf(pdf_path)
    else:
        pages = extract_with_pypdf(pdf_path)

    chunks = [
        f"# Parsed Source: `{pdf_path.name}`",
        "",
        f"> Total pages: {len(pages)} | Extractor: `{backend}`",
        "",
    ]
    for page_num, content in enumerate(pages, start=1):
        chunks.append(f"<!-- PAGE {page_num} -->")
        chunks.append(f"## Page {page_num}")
        chunks.append("")
        cleaned = clean_page_text(content)
        chunks.append(cleaned if cleaned else "_[No extractable text on this page]_")
        chunks.append("")

    out_md.write_text("\n".join(chunks), encoding="utf-8")
    return len(pages)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert PDFs into page-indexed Markdown files for anchored literature review."
    )
    parser.add_argument("pdf_dir", help="Input directory containing PDF files.")
    parser.add_argument("out_dir", help="Output directory for indexed Markdown files.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-parse all PDFs even if an up-to-date parsed Markdown file exists.",
    )
    args = parser.parse_args()

    backend = detect_backend()
    if not backend:
        print(
            "[ERROR] No PDF extractor found. On macOS, install Poppler via:\n"
            "  brew install poppler",
            file=sys.stderr,
        )
        return 1

    pdf_dir = Path(args.pdf_dir)
    out_dir = Path(args.out_dir)
    if not pdf_dir.is_dir():
        print(f"[ERROR] Input directory not found: {pdf_dir}", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(p for p in pdf_dir.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    if not pdf_files:
        print(f"[WARN] No PDF files found in {pdf_dir}")
        return 0

    converted = 0
    skipped = 0
    index_rows: list[str] = [
        "# Parsed Literature Corpus Index",
        "",
        "| Source PDF | Parsed File | Pages | Status |",
        "| :--- | :--- | :---: | :--- |",
    ]

    for pdf_path in pdf_files:
        out_md = out_dir / f"{pdf_path.stem}.md"
        if not args.force and out_md.is_file() and out_md.stat().st_mtime >= pdf_path.stat().st_mtime:
            skipped += 1
            page_count = out_md.read_text(encoding="utf-8").count("<!-- PAGE ")
            index_rows.append(f"| `{pdf_path.name}` | `{out_md.name}` | {page_count} | skipped (up-to-date) |")
            continue

        try:
            page_count = convert_pdf(pdf_path, out_md, backend)
            converted += 1
            index_rows.append(f"| `{pdf_path.name}` | `{out_md.name}` | {page_count} | parsed |")
        except Exception as err:  # noqa: BLE001
            print(f"[ERROR] Failed to parse {pdf_path.name}: {err}", file=sys.stderr)
            index_rows.append(f"| `{pdf_path.name}` | N/A | 0 | **FAILED** |")

    index_path = out_dir / "_index.md"
    index_path.write_text("\n".join(index_rows) + "\n", encoding="utf-8")
    print(f"[OK] Backend={backend} | Converted={converted} | Skipped={skipped} | Index={index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())