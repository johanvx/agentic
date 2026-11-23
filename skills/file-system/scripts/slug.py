#!/usr/bin/env python3
"""Convert a title or filename into a safe lowercase ASCII slug.

Usage:
    python3 slug.py "Monte Carlo Particle Transport Methods"
    python3 slug.py "[Lux, 2001] Monte Carlo Particle Transport Methods.pdf"

The extension is kept if it is a known document extension. Chinese
characters are removed by the ASCII transliteration step; translate
them to English or pinyin first. The output is a suggestion, not an
automatic rename.
"""

from __future__ import annotations

import re
import sys
import unicodedata

REPLACEMENTS = {
    "c++": "cpp",
    "c#": "csharp",
    "f#": "fsharp",
    ".net": "dotnet",
    "&": " and ",
    "@": " at ",
    "%": " pct ",
}

KNOWN_EXTENSIONS = {
    "pdf", "md", "txt", "csv", "tsv", "json", "yaml", "yml",
    "png", "jpg", "jpeg", "gif", "svg", "webp",
    "docx", "doc", "xlsx", "xls", "pptx", "ppt", "odt", "ods", "odp",
    "typ", "tex", "html", "zip", "tar", "gz", "py", "sh", "rs", "c", "cpp", "h", "hpp",
}


def split_extension(name: str) -> tuple[str, str]:
    if "." not in name:
        return name, ""
    stem, suffix = name.rsplit(".", 1)
    if suffix.lower() in KNOWN_EXTENSIONS:
        return stem, "." + suffix.lower()
    return name, ""


def slug(text: str) -> str:
    text = text.lower()
    for old, new in REPLACEMENTS.items():
        text = text.replace(old, new)
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def slug_name(name: str) -> str:
    stem, extension = split_extension(name)
    body = slug(stem)
    return body + extension if body else ""


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: slug.py TEXT...", file=sys.stderr)
        return 2
    for arg in sys.argv[1:]:
        print(slug_name(arg))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
