#!/usr/bin/env python3
"""Zero-dependency extractor for Word Comments (C#) and Tracked Changes (TC#) from .docx files.

Parses `word/comments.xml` and `word/document.xml` directly using Python 3's standard
library (`zipfile` + `xml.etree.ElementTree`). Traverses both body paragraphs and tables
so no advisor comment or tracked edit is missed, captures the exact highlighted anchor text
plus surrounding paragraph context and enclosing section heading, and outputs structured
Markdown (`paper/review/comments.md`) ready for stage 05 revision.

Usage:
  python3 extract_comments.py paper/review/draft_v1_advisor.docx --out paper/review/comments.md
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = f"{{{W_NS}}}"
M = f"{{{M_NS}}}"


@dataclass
class WordComment:
    raw_id: str
    tracking_id: str = ""
    author: str = "Unknown"
    timestamp: str = ""
    text: str = ""
    section: str = "Top / Front Matter"
    anchor_quote: str = ""
    paragraph_context: str = ""


@dataclass
class TrackedChange:
    tracking_id: str
    kind: str  # INS or DEL
    author: str
    timestamp: str
    section: str
    change_text: str
    paragraph_context: str


def clean_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str, limit: int = 240) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def paragraph_style(p_el: ET.Element) -> str:
    ppr = p_el.find(f"{W}pPr")
    if ppr is None:
        return ""
    pstyle = ppr.find(f"{W}pStyle")
    return pstyle.get(f"{W}val", "") if pstyle is not None else ""


def extract_plain_text(el: ET.Element) -> str:
    """Extracts readable text from a paragraph or comment element, marking OMML math blocks."""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = node.tag
        if tag in {f"{M}oMath", f"{M}oMathPara"}:
            math_txt = "".join(t.text or "" for t in node.iter(f"{M}t"))
            parts.append(f" [Math: {math_txt}] " if math_txt else " [Math] ")
            return
        if tag == f"{W}t":
            parts.append(node.text or "")
            return
        if tag == f"{W}tab":
            parts.append(" ")
            return
        if tag in {f"{W}br", f"{W}cr"}:
            parts.append(" ")
            return
        if tag == f"{W}del":
            # Skip deleted text in plain paragraph view
            return
        for child in node:
            walk(child)

    walk(el)
    return clean_ws("".join(parts))


def extract_diff_context(p_el: ET.Element) -> str:
    """Renders a paragraph with inline [+inserted+] and [-deleted-] markers for tracked changes."""
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        tag = node.tag
        if tag in {f"{M}oMath", f"{M}oMathPara"}:
            math_txt = "".join(t.text or "" for t in node.iter(f"{M}t"))
            parts.append(f" [Math: {math_txt}] " if math_txt else " [Math] ")
            return
        if tag == f"{W}ins":
            ins_txt = clean_ws("".join(t.text or "" for t in node.iter(f"{W}t")))
            if ins_txt:
                parts.append(f" [+{ins_txt}+] ")
            return
        if tag == f"{W}del":
            del_txt = clean_ws("".join(t.text or "" for t in node.iter(f"{W}delText")))
            if del_txt:
                parts.append(f" [-{del_txt}-] ")
            return
        if tag == f"{W}t":
            parts.append(node.text or "")
            return
        if tag in {f"{W}tab", f"{W}br", f"{W}cr"}:
            parts.append(" ")
            return
        for child in node:
            walk(child)

    walk(p_el)
    return clean_ws("".join(parts))


def load_comments_xml(zf: zipfile.ZipFile) -> dict[str, WordComment]:
    """Reads word/comments.xml if present and returns map keyed by raw Word comment ID."""
    if "word/comments.xml" not in zf.namelist():
        return {}
    root = ET.fromstring(zf.read("word/comments.xml"))
    comments: dict[str, WordComment] = {}
    for c_el in root.findall(f"{W}comment"):
        cid = c_el.get(f"{W}id", "")
        author = c_el.get(f"{W}author", "Unknown")
        ts = c_el.get(f"{W}date", "")[:10]
        paras = [extract_plain_text(p) for p in c_el.findall(f"{W}p")]
        body = " ".join(p for p in paras if p)
        comments[cid] = WordComment(raw_id=cid, author=author, timestamp=ts, text=body)
    return comments


def iter_paragraphs_in_order(body: ET.Element):
    """Yields every <w:p> element in document order, descending cleanly into tables."""
    for child in body:
        if child.tag == f"{W}p":
            yield child, False
        elif child.tag == f"{W}tbl":
            for p_el in child.findall(f".//{W}p"):
                yield p_el, True


def parse_docx_review(docx_path: Path) -> tuple[list[WordComment], list[TrackedChange]]:
    """Extracts ordered comments and tracked changes from a reviewed .docx file."""
    with zipfile.ZipFile(docx_path, "r") as zf:
        comments_map = load_comments_xml(zf)
        doc_root = ET.fromstring(zf.read("word/document.xml"))

    body = doc_root.find(f"{W}body")
    if body is None:
        return [], []

    current_section = "Top / Front Matter"
    active_ranges: dict[str, list[str]] = {}
    ordered_comment_ids: list[str] = []
    tracked_changes: list[TrackedChange] = []
    tc_counter = 0

    for p_el, in_table in iter_paragraphs_in_order(body):
        style = paragraph_style(p_el)
        plain = extract_plain_text(p_el)

        if not in_table and plain and (style.startswith("Heading") or style == "Title"):
            current_section = plain

        sec_label = f"{current_section} (Table)" if in_table else current_section
        diff_ctx = extract_diff_context(p_el)

        # Walk paragraph subtree to capture comment ranges and tracked changes in order.
        def walk_p(node: ET.Element) -> None:
            nonlocal tc_counter
            tag = node.tag

            if tag == f"{W}commentRangeStart":
                cid = node.get(f"{W}id", "")
                if cid in comments_map:
                    active_ranges[cid] = []
                    if cid not in ordered_comment_ids:
                        ordered_comment_ids.append(cid)
                    comments_map[cid].section = sec_label
                    if not comments_map[cid].paragraph_context:
                        comments_map[cid].paragraph_context = truncate(diff_ctx or plain)
                return

            if tag == f"{W}commentRangeEnd":
                cid = node.get(f"{W}id", "")
                if cid in active_ranges and cid in comments_map:
                    quote = clean_ws("".join(active_ranges.pop(cid)))
                    if quote:
                        comments_map[cid].anchor_quote = truncate(quote, 180)
                return

            if tag == f"{W}commentReference":
                cid = node.get(f"{W}id", "")
                if cid in comments_map and cid not in ordered_comment_ids:
                    ordered_comment_ids.append(cid)
                    comments_map[cid].section = sec_label
                    comments_map[cid].paragraph_context = truncate(diff_ctx or plain)
                return

            if tag == f"{W}ins":
                ins_txt = clean_ws("".join(t.text or "" for t in node.iter(f"{W}t")))
                if ins_txt:
                    tc_counter += 1
                    tracked_changes.append(
                        TrackedChange(
                            tracking_id=f"TC{tc_counter}",
                            kind="INS",
                            author=node.get(f"{W}author", "Unknown"),
                            timestamp=node.get(f"{W}date", "")[:10],
                            section=sec_label,
                            change_text=ins_txt,
                            paragraph_context=truncate(diff_ctx),
                        )
                    )
                    for buf in active_ranges.values():
                        buf.append(ins_txt)
                return

            if tag == f"{W}del":
                del_txt = clean_ws("".join(t.text or "" for t in node.iter(f"{W}delText")))
                if del_txt:
                    tc_counter += 1
                    tracked_changes.append(
                        TrackedChange(
                            tracking_id=f"TC{tc_counter}",
                            kind="DEL",
                            author=node.get(f"{W}author", "Unknown"),
                            timestamp=node.get(f"{W}date", "")[:10],
                            section=sec_label,
                            change_text=del_txt,
                            paragraph_context=truncate(diff_ctx),
                        )
                    )
                return

            if tag == f"{W}t" and active_ranges:
                txt = node.text or ""
                for buf in active_ranges.values():
                    buf.append(txt)
                return

            if tag in {f"{M}oMath", f"{M}oMathPara"} and active_ranges:
                for buf in active_ranges.values():
                    buf.append(" [Math] ")
                return

            for child in node:
                walk_p(child)

        walk_p(p_el)

    # Flush any unclosed ranges and include any orphan comments present in comments.xml
    for cid, buf in active_ranges.items():
        if cid in comments_map and not comments_map[cid].anchor_quote:
            comments_map[cid].anchor_quote = truncate(clean_ws("".join(buf)), 180)
    for cid in comments_map:
        if cid not in ordered_comment_ids:
            ordered_comment_ids.append(cid)

    ordered_comments: list[WordComment] = []
    for idx, cid in enumerate(ordered_comment_ids, start=1):
        c = comments_map[cid]
        c.tracking_id = f"C{idx}"
        ordered_comments.append(c)

    return ordered_comments, tracked_changes


def render_markdown(
    docx_path: Path,
    comments: list[WordComment],
    changes: list[TrackedChange],
) -> str:
    """Renders extracted Word comments and tracked changes into paper/review/comments.md."""
    lines = [
        "# Advisor Review Extraction (`comments.md`)",
        "",
        f"> Extracted: {date.today().isoformat()} | Source DOCX: `{docx_path}`",
        f"> Totals: **{len(comments)} Comments (`C#`)** | **{len(changes)} Tracked Changes (`TC#`)**",
        "",
        "---",
        "",
        "## 1. Word Sidebar Comments (`C#`)",
        "",
    ]

    if not comments:
        lines.append("_No Word comments found in this document._")
        lines.append("")
    else:
        lines.extend([
            "| ID | Author / Date | Section | Highlighted Anchor | Advisor Comment | Triage (`A`/`B`) |",
            "| :---: | :--- | :--- | :--- | :--- | :---: |",
        ])
        for c in comments:
            who = f"{c.author} ({c.timestamp})" if c.timestamp else c.author
            anchor = (c.anchor_quote or "_[Point comment]_").replace("|", "\\|")
            comment_txt = c.text.replace("|", "\\|")
            sec = c.section.replace("|", "\\|")
            lines.append(f"| **{c.tracking_id}** | {who} | {sec} | \"{anchor}\" | {comment_txt} | `[ ]` |")
        lines.append("")

        lines.append("### Comment Paragraph Contexts")
        lines.append("")
        for c in comments:
            lines.append(f"- **{c.tracking_id}** ({c.section}): {c.text}")
            if c.anchor_quote:
                lines.append(f"  - **Highlighted:** `{c.anchor_quote}`")
            if c.paragraph_context:
                lines.append(f"  - **Paragraph:** `{c.paragraph_context}`")
        lines.append("")

    lines.extend([
        "---",
        "",
        "## 2. Word Tracked Changes (`TC#`)",
        "",
    ])

    if not changes:
        lines.append("_No Tracked Changes (`w:ins` / `w:del`) found in this document._")
        lines.append("")
    else:
        lines.extend([
            "| ID | Type | Author / Date | Section | Changed Text | Paragraph Context (`[+ins+]` / `[-del-]`) |",
            "| :---: | :---: | :--- | :--- | :--- | :--- |",
        ])
        for tc in changes:
            who = f"{tc.author} ({tc.timestamp})" if tc.timestamp else tc.author
            sec = tc.section.replace("|", "\\|")
            chg = tc.change_text.replace("|", "\\|")
            ctx = tc.paragraph_context.replace("|", "\\|")
            lines.append(f"| **{tc.tracking_id}** | `{tc.kind}` | {who} | {sec} | `{chg}` | {ctx} |")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract Word comments and tracked changes from a reviewed .docx into Markdown."
    )
    parser.add_argument("docx", help="Path to advisor-reviewed .docx file.")
    parser.add_argument(
        "--out",
        default=None,
        help="Optional output Markdown path (e.g., paper/review/comments.md).",
    )
    args = parser.parse_args()

    docx_path = Path(args.docx)
    if not docx_path.is_file():
        print(f"[ERROR] DOCX file not found: {docx_path}", file=sys.stderr)
        return 1

    try:
        comments, changes = parse_docx_review(docx_path)
    except zipfile.BadZipFile:
        print(f"[ERROR] Not a valid .docx (ZIP) archive: {docx_path}", file=sys.stderr)
        return 1

    rendered = render_markdown(docx_path, comments, changes)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"[OK] Extracted {len(comments)} comments & {len(changes)} tracked changes -> {out_path}")
    else:
        print(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())