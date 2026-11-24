#!/usr/bin/env python3
"""Render a bilingual paragraph storyboard (`paper/outline.md`) as a draft-like DOCX.

The outline already reads like the draft: one English paragraph, then the same
paragraph in Chinese. This script only makes the Word file match that layout, and
marks the items an advisor must find quickly. It writes Markdown with pandoc raw
openxml runs and hands it to `build_docx.sh --literal-refs`.

Format contract, from `references/storyboard_template.md`:

  * The first unnumbered H1 is the paper title. It becomes the document title and
    no subtitle is produced.
  * The title carries the final name. A title that still says plan, draft, outline,
    storyboard, 待定, 草稿, or 提纲 stops the build instead of reaching an advisor.
  * Every English line and its Chinese line use the same body style, so line
    spacing, paragraph spacing, and indentation match. No blockquote.
  * Lists stay at one level. A nested item is flattened to level 0.
  * Section rules (`---`) and `***` are dropped, because a horizontal border is
    not part of the manuscript layout.
  * Stub tags (`[EXP_TODO: ...]` and its siblings) turn red bold.
  * Citation tags and `@eq:`, `@fig:`, `@tbl:`, `@sec:` anchors turn dark blue.
  * An HTML comment becomes a gray italic `注：` line, placed after the paragraph
    block it belongs to, so it lands below the Chinese line.

Colour lives on each run as raw openxml, not in a Word character style. Pandoc
creates one character style per requested style name, and a repeated name
produces a duplicate `styleId` in the package, so raw runs keep the file valid
and keep the marks when another reference template is used.

Older storyboards that still carry `[EN]` / `[ZH]` markers, `要点` / `占位` labels,
`P1` labels, char-count notes, or `>` blockquotes are converted on the fly, so no
label reaches the advisor copy. In a Highlights section only the English half of a
legacy pair is kept.

Usage:
  python3 storyboard_to_docx.py paper/outline.md --out paper/build/outline_v1.docx
  python3 storyboard_to_docx.py paper/outline.md --out paper/build/outline_v2.docx --keep-source

Exit codes: 0 on success, 2 when `pandoc` is missing, 1 on a build failure or an
unusable title.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
YAML_KEY_RE = re.compile(r"^([A-Za-z_]+):\s*(.*)$")

# A legacy support line such as `- **要点:** ...` or `- **占位 (按方向选用):** ...`.
LEGACY_LABEL_RE = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:\*\*)?\s*(?:要点|占位|Points?|Placeholders?)"
    r"\s*(?:[（(][^）)]*[）)])?\s*(?:\*\*)?\s*[:：]?\s*(?:\*\*)?\s*(?:·\s*)?",
    re.IGNORECASE,
)
# `- **P1 [EN]:** text`, `- [ZH]: text`, and the same lines inside a blockquote.
LEGACY_PAIR_RE = re.compile(
    r"^\s*(?:>\s*)*(?:[-*+]\s+)?\*{0,2}\s*(?:P\d+\s*)?\[(EN|ZH)\]\s*[:：]?\s*\*{0,2}\s*(.*)$",
    re.IGNORECASE,
)
# ``(42 chars)`` and ``(`42 chars`)`` count annotations in old Highlights lists.
CHAR_COUNT_RE = re.compile(r"\s*[（(]\s*`?\s*\d*\s*chars?\s*`?\s*[)）]", re.IGNORECASE)
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

# The tag patterns are assembled once, so the colouring below can match all of them
# in a single pass. A stub spec may itself hold a citekey, as in
# `[CITE_NEEDED: @boyd2014_openmoc]`, so the stub branch must win at that position.
STUB_PATTERN = r"\[(?:EXP_TODO|FIG_TBD|TAB_TBD|LIT_TODO|DATA_TBD|CITE_NEEDED)[^\]\n]*\]"
CITE_PATTERN = r"\[@[A-Za-z0-9_:.\-]+(?:\s*;\s*@[A-Za-z0-9_:.\-]+)*\]"
ANCHOR_PATTERN = r"(?<![\w\[@\\])@(?:fig|tbl|eq|sec|lst):[A-Za-z0-9_\-]+"
BARE_CITE_PATTERN = r"(?<![\w\[@\\])@[a-z][a-z0-9]*\d{4}_[A-Za-z0-9_]+"
TAG_UNIT = f"(?:{STUB_PATTERN}|{CITE_PATTERN}|{ANCHOR_PATTERN}|{BARE_CITE_PATTERN})"
# A code span that holds nothing but tags. Those backticks mark content, not code,
# so the span loses them and keeps the colour.
TAG_ONLY_RE = re.compile(rf"\s*{TAG_UNIT}(?:\s*[,;]?\s*{TAG_UNIT})*\s*")
# One pass, one pattern. re.sub never rescans its own replacement, so a run inserted
# for a citation cannot be matched again by a later pattern, and no XML is escaped
# twice. The code-span branch comes first, so inline code such as `Geometry.cpp` is
# protected from tag matching. Two chained passes used to keep the backticks of
# `[@a] [@b]` in the DOCX, and the span then swallowed the rest of the sentence.
TAG_RE = re.compile(
    rf"(?P<code>`(?P<codeinner>[^`\n]*)`)"
    rf"|(?P<stub>{STUB_PATTERN})"
    rf"|(?P<cite>{CITE_PATTERN})"
    rf"|(?P<anchor>{ANCHOR_PATTERN})"
    rf"|(?P<bare>{BARE_CITE_PATTERN})"
)
# A title that still says any of these is not a final name.
UNFINAL_TITLE_RE = re.compile(
    r"\b(plan|draft|provisional|tentative|outline|storyboard)\b|待定|草稿|提纲|草擬",
    re.IGNORECASE,
)
# An H1 that names the document type rather than the paper.
SECTION_LIKE_TITLE_RE = re.compile(r"outline|storyboard|提纲", re.IGNORECASE)

NOTE_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)
PLACEHOLDER_COLOR = "C00000"  # red, bold
REF_COLOR = "1F4E79"  # dark blue
NOTE_COLOR = "808080"  # gray, italic
HIGHLIGHTS_LIMIT = 85
# A legacy instruction line such as `- **Highlights (3-5 bullets, <= 85 chars):**`.
HIGHLIGHTS_INSTRUCTION_RE = re.compile(
    r"^\**\s*highlights?\b.*(?:bullet|chars?)", re.IGNORECASE
)


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Returns simple YAML key/value fields and the body. Complex YAML is ignored."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fields: dict[str, str] = {}
    for line in text[3:end].splitlines():
        match = YAML_KEY_RE.match(line.strip())
        if not match:
            continue
        value = re.sub(r"\s+#.*$", "", match.group(2).strip()).strip("\"'")
        if value:
            fields[match.group(1)] = value
    return fields, text[end + 4 :]


def xml_run(text: str, color: str, bold: bool = False, italic: bool = False) -> str:
    """Returns one Word run with a fixed colour, as a pandoc raw openxml inline."""
    escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    properties = (
        f"<w:rPr>{'<w:b/>' if bold else ''}{'<w:i/>' if italic else ''}"
        f'<w:color w:val="{color}"/></w:rPr>'
    )
    return f'`<w:r>{properties}<w:t xml:space="preserve">{escaped}</w:t></w:r>`{{=openxml}}'


def split_notes(line: str) -> tuple[str, list[str]]:
    """Removes HTML comments from a line and returns their texts.

    The note renders later, after the paragraph block it belongs to, so a note
    written beside the English line still lands below the Chinese line.
    """
    notes = [re.sub(r"\s+", " ", m.group(1)).strip() for m in NOTE_RE.finditer(line)]
    return NOTE_RE.sub("", line), [n for n in notes if n]


def colorize(text: str) -> str:
    """Marks stub tags red bold and citation or reference tags dark blue, in one pass.

    A code span protects its content. A span that holds only tags loses its
    backticks and keeps the colour, because those backticks mark a tag that an older
    outline wrapped in code style, not code.
    """

    def replace(match: re.Match[str]) -> str:
        if match.group("code") is not None:
            inner = match.group("codeinner")
            return colorize(inner) if TAG_ONLY_RE.fullmatch(inner) else match.group(0)
        if match.group("stub") is not None:
            return xml_run(match.group("stub"), PLACEHOLDER_COLOR, bold=True)
        return xml_run(match.group("cite") or match.group("anchor") or match.group("bare"), REF_COLOR)

    return TAG_RE.sub(replace, text)


def drop_legacy_markers(text: str) -> str:
    """Removes `[EN]` / `[ZH]` markers and `要点` / `占位` labels from older outlines."""
    text = text.replace("`[EN]`", "[EN]").replace("`[ZH]`", "[ZH]")
    text = LEGACY_LABEL_RE.sub("", text)
    for marker in ("[EN]", "[ZH]"):
        text = text.replace(marker, "")
    return text.strip()


def english_only(text: str) -> str:
    """Keeps the English half of a legacy pair and drops the char-count note."""
    text = CHAR_COUNT_RE.sub("", text)
    # A legacy pair joins the languages with `[ZH]` or with a spaced slash, so a
    # slash inside a word such as and/or survives.
    if CJK_RE.search(text):
        text = re.split(r"\[ZH\]|\s/\s", text, maxsplit=1)[0]
    text = drop_legacy_markers(text)
    text = CJK_RE.sub("", text)
    return re.sub(r"\s{2,}", " ", text).strip(" :-/，。；、")


class Renderer:
    """Collects paragraphs and list items, then emits Markdown in draft order."""

    def __init__(self) -> None:
        self.blocks: list[tuple[str, str]] = []  # ("para" | "list", Markdown)
        self.notes: list[str] = []
        self.out: list[str] = []
        self.title: str | None = None
        self.seen_h1 = False
        self.in_highlights = False
        self.highlight_lengths: list[int] = []

    # ------------------------------------------------------------------ output
    def flush(self) -> None:
        """Writes pending paragraphs, list items, and notes, then resets."""
        pending, notes = self.blocks, self.notes
        self.blocks, self.notes = [], []
        for kind, text in pending:
            if kind == "list" and self.out and self.out[-1].startswith("- "):
                self.out.append(text)  # keep consecutive items in one list
                continue
            if self.out:
                self.out.append("")
            self.out.append(text)
        for note in notes:
            if self.out:
                self.out.append("")
            self.out.append(xml_run("注：" + note, NOTE_COLOR, italic=True))

    def emit(self, kind: str, text: str) -> None:
        self.blocks.append((kind, text))

    # ------------------------------------------------------------------ parsing
    def feed(self, body: str) -> list[str]:
        for raw in body.splitlines():
            line = raw.strip()
            if not line:
                self.flush()
                continue

            line, notes = split_notes(line)
            for note in notes:
                self.notes.append(note)
            line = line.strip()
            if not line:
                continue

            if line in {"---", "***", "___"}:
                self.flush()
                continue

            if line.startswith(">"):
                line = line.lstrip(">").strip()
                if not line:
                    self.flush()
                    continue

            heading = HEADING_RE.match(line)
            if heading:
                self.heading(len(heading.group(1)), heading.group(2).strip())
                continue

            self.paragraph(line)

        self.flush()
        return self.out

    def heading(self, level: int, text: str) -> None:
        self.flush()
        if level == 1 and not self.seen_h1:
            self.seen_h1 = True
            numbered = bool(re.match(r"^\d", text))
            storyboard = bool(SECTION_LIKE_TITLE_RE.search(text))
            if not numbered and not storyboard:
                self.title = text
                self.in_highlights = False
                return
            if storyboard:
                # A document-type heading such as "Paper Storyboard Outline" is not
                # part of the manuscript, so it leaves no heading behind.
                return
        self.in_highlights = "highlight" in text.lower()
        if self.out and self.out[-1] != "":
            self.out.append("")  # or pandoc folds the heading into the previous item
        self.out.extend([f"{'#' * level} {colorize(text)}", ""])

    def paragraph(self, line: str) -> None:
        """Emits a line as a paragraph, converting legacy pair labels first."""
        pair = LEGACY_PAIR_RE.match(line)
        if pair:
            self.body_text(pair.group(2))
            return

        if "[EN]" in line and "[ZH]" in line:
            cleaned = line.replace("`[EN]`", "[EN]").replace("`[ZH]`", "[ZH]")
            english, _, chinese = cleaned.partition("[ZH]")
            item = LIST_RE.match(cleaned)
            if item:
                # A legacy Highlight pair keeps the bullet and drops the Chinese half.
                self.body_text("- " + item.group(1).split("[EN]")[-1].strip())
                return
            english = re.sub(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?", "", english)
            self.body_text(english.replace("[EN]", "").strip())
            if chinese.strip():
                self.body_text(chinese.strip().lstrip(":：").strip())
            return

        line = drop_legacy_markers(line)
        if line:
            self.body_text(line)

    def body_text(self, text: str) -> None:
        text = text.strip()
        if not text:
            return
        item = LIST_RE.match(text)
        if item:
            content = item.group(1).strip()
            if self.in_highlights:
                if HIGHLIGHTS_INSTRUCTION_RE.search(content):
                    return  # an old instruction line, not a Highlight
                content = english_only(content)
                if not content:
                    return
                self.highlight_lengths.append(len(content))
            self.emit("list", "- " + colorize(content))
            return
        if self.in_highlights:
            if HIGHLIGHTS_INSTRUCTION_RE.search(text):
                return  # an old instruction line, not a Highlight
            text = english_only(text)
            if not text:
                return
            self.highlight_lengths.append(len(text))
        self.emit("para", colorize(text))


def highlight_warnings(lengths: list[int]) -> list[str]:
    """Returns warnings for Highlights bullets that break the 3-5 and 85-char rule."""
    if not lengths:
        return []
    warnings = []
    if not 3 <= len(lengths) <= 5:
        warnings.append(f"Highlights has {len(lengths)} bullets; the journal requires 3 to 5")
    for index, length in enumerate(lengths, start=1):
        if length > HIGHLIGHTS_LIMIT:
            warnings.append(
                f"Highlights bullet {index} has {length} characters; the limit is {HIGHLIGHTS_LIMIT}"
            )
    return warnings


def build_source(outline: Path) -> tuple[str, list[str]]:
    """Returns the normalised Markdown and the warnings for one outline."""
    fields, body = split_frontmatter(outline.read_text(encoding="utf-8"))
    renderer = Renderer()
    lines = renderer.feed(body)

    title = (renderer.title or fields.get("title") or "").strip().strip("\"'").strip()
    if not title:
        raise ValueError("no title: the first unnumbered H1 must name the paper")
    if UNFINAL_TITLE_RE.search(title):
        raise ValueError(
            f"title is not final: {title!r}. Use the submitted paper title, without "
            "plan, draft, outline, storyboard, 待定, 草稿, or 提纲"
        )

    source = ["---", f'title: "{title.replace(chr(34), chr(39))}"', "---", ""]
    source.extend(collapse_blank(lines))
    source.append("")
    return "\n".join(source), highlight_warnings(renderer.highlight_lengths)


def collapse_blank(lines: list[str]) -> list[str]:
    """Drops repeated blank lines and leading or trailing blanks."""
    result: list[str] = []
    for line in lines:
        if line == "" and result and result[-1] == "":
            continue
        result.append(line)
    while result and result[0] == "":
        result.pop(0)
    while result and result[-1] == "":
        result.pop()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render paper/outline.md as a draft-like DOCX through build_docx.sh."
    )
    parser.add_argument("outline", help="Path to paper/outline.md.")
    parser.add_argument(
        "--out", required=True, help="Output .docx path, for example paper/build/outline_v1.docx."
    )
    parser.add_argument(
        "--keep-source", action="store_true", help="Keep the generated intermediate Markdown."
    )
    args = parser.parse_args()

    outline = Path(args.outline)
    if not outline.is_file():
        print(f"[ERROR] Outline not found: {outline}", file=sys.stderr)
        return 1

    if shutil.which("pandoc") is None:
        print(
            "[ERROR] Outline DOCX skipped: pandoc is not installed. "
            "Run: brew install pandoc pandoc-crossref",
            file=sys.stderr,
        )
        return 2

    try:
        source, warnings = build_source(outline)
    except ValueError as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"[WARN] {warning}", file=sys.stderr)

    out_docx = Path(args.out)
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    source_md = out_docx.parent / "_outline_source.md"
    source_md.write_text(source, encoding="utf-8")

    build = Path(__file__).resolve().parent / "build_docx.sh"
    result = subprocess.run(
        ["bash", str(build), str(source_md), str(out_docx), "--literal-refs"],
        check=False,
    )

    failed = result.returncode != 0
    if failed:
        # Keep the intermediate on failure, so the Pandoc error can be traced.
        print(f"[INFO] Intermediate Markdown kept at {source_md}", file=sys.stderr)
    elif not args.keep_source and source_md.exists():
        source_md.unlink()

    if failed:
        print(f"[ERROR] DOCX build failed with exit code {result.returncode}.", file=sys.stderr)
        return 1

    print(f"[OK] Outline DOCX -> {out_docx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
