#!/usr/bin/env python3
"""Zero-dependency extractor for author inline `<!-- AI: ... -->` directives in paper/draft.md.

Recognizes single-line and multi-line HTML comments placed by the author during reading:
  - <!-- AI: Add physical rationale for local damping factor, cite @smith2023 -->
  - <!-- AI[Pass1]: Reorder paragraphs 2 and 3 for clarity -->
  - <!-- AI-PENDING-CLASS-B: Waiting for 128-core run -->

Outputs a deterministic Markdown worklist (`D1`, `D2`, ...) with exact line numbers,
enclosing Markdown section heading, and surrounding paragraph anchors so stage 05
executes surgical minimal-diff edits without missing a single author directive.

Uses only the Python 3 standard library.

Usage:
  python3 extract_inline_directives.py paper/draft.md --out paper/review/_inline_directives.md
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

DIRECTIVE_PATTERN = re.compile(
    r"<!--\s*(AI(?:-PENDING-CLASS-B)?)(?:\s*\[([^\]]+)\])?\s*:\s*(.*?)\s*-->",
    flags=re.IGNORECASE | re.DOTALL,
)
HEADING_PATTERN = re.compile(r"^(#{1,4})\s+(.+?)\s*$", flags=re.MULTILINE)


@dataclass
class InlineDirective:
    directive_id: str
    kind: str  # AI or AI-PENDING-CLASS-B
    tag: str
    line_start: int
    line_end: int
    section: str
    instruction: str
    prev_anchor: str
    next_anchor: str


def mask_code_fences_preserving_lines(text: str) -> str:
    """Masks fenced code blocks with spaces while keeping newlines and offsets identical."""
    def blank(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    return re.sub(r"^```.*?^```", blank, text, flags=re.MULTILINE | re.DOTALL)


def clean_heading(raw: str) -> str:
    """Strips Pandoc section IDs like {#sec:results}."""
    return re.sub(r"\s*\{#[^}]+\}\s*$", "", raw).strip()


def collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def truncate(text: str, max_len: int = 160) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def find_section(offset: int, headings: list[tuple[int, str]]) -> str:
    current = "Top / Front Matter"
    for h_pos, h_title in headings:
        if h_pos <= offset:
            current = h_title
        else:
            break
    return current


def get_neighbor_line(lines: list[str], start_idx: int, step: int) -> str:
    """Finds the nearest non-empty non-comment line before (step=-1) or after (step=+1)."""
    idx = start_idx + step
    while 0 <= idx < len(lines):
        stripped = lines[idx].strip()
        if stripped and not stripped.startswith("<!--"):
            return truncate(stripped)
        idx += step
    return "(none)"


def extract_directives(raw_text: str) -> list[InlineDirective]:
    """Extracts all inline AI directives with section and surrounding context."""
    masked = mask_code_fences_preserving_lines(raw_text)
    headings = [(m.start(), clean_heading(m.group(2))) for m in HEADING_PATTERN.finditer(masked)]
    lines = raw_text.splitlines()

    directives: list[InlineDirective] = []
    for idx, m in enumerate(DIRECTIVE_PATTERN.finditer(masked), start=1):
        kind = m.group(1).upper()
        tag = (m.group(2) or "General").strip()
        instruction = collapse_ws(raw_text[m.start(3) : m.end(3)])
        line_start = raw_text.count("\n", 0, m.start()) + 1
        line_end = raw_text.count("\n", 0, m.end()) + 1
        section = find_section(m.start(), headings)

        prev_anchor = get_neighbor_line(lines, line_start - 1, -1)
        next_anchor = get_neighbor_line(lines, line_end - 1, +1)

        directives.append(
            InlineDirective(
                directive_id=f"D{idx}",
                kind=kind,
                tag=tag,
                line_start=line_start,
                line_end=line_end,
                section=section,
                instruction=instruction,
                prev_anchor=prev_anchor,
                next_anchor=next_anchor,
            )
        )
    return directives


def render_markdown(draft_path: Path, directives: list[InlineDirective]) -> str:
    """Renders extracted directives into a structured Markdown worklist."""
    active = [d for d in directives if d.kind == "AI"]
    pending_b = [d for d in directives if d.kind != "AI"]

    lines = [
        "# Extracted Author Inline Directives (`_inline_directives.md`)",
        "",
        f"> Source: `{draft_path}` | Active `<!-- AI: ... -->`: **{len(active)}** | Pending Class B: **{len(pending_b)}**",
        "",
    ]

    if not directives:
        lines.append("_No inline `<!-- AI: ... -->` directives found in manuscript._")
        lines.append("")
        return "\n".join(lines)

    lines.extend([
        "| ID | Status | Tag | Lines | Section | Directive Instruction |",
        "| :--- | :--- | :--- | :---: | :--- | :--- |",
    ])
    for d in directives:
        ln = f"{d.line_start}" if d.line_start == d.line_end else f"{d.line_start}-{d.line_end}"
        safe_sec = d.section.replace("|", "\\|")
        safe_inst = d.instruction.replace("|", "\\|")
        lines.append(f"| **{d.directive_id}** | `{d.kind}` | `{d.tag}` | {ln} | {safe_sec} | {safe_inst} |")

    lines.extend(["", "## Context Anchors (For Surgical Minimal-Diff Edits)", ""])
    for d in directives:
        ln = f"L{d.line_start}" if d.line_start == d.line_end else f"L{d.line_start}-L{d.line_end}"
        lines.append(f"### {d.directive_id} ({ln} · {d.section} · `{d.tag}`)")
        lines.append(f"- **Instruction:** {d.instruction}")
        lines.append(f"- **Before:** `{d.prev_anchor}`")
        lines.append(f"- **After:** `{d.next_anchor}`")
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract inline <!-- AI: ... --> directives from paper/draft.md."
    )
    parser.add_argument("draft", help="Path to paper/draft.md.")
    parser.add_argument(
        "--out",
        default=None,
        help="Optional output Markdown path (e.g., paper/review/_inline_directives.md).",
    )
    args = parser.parse_args()

    draft_path = Path(args.draft)
    if not draft_path.is_file():
        print(f"[ERROR] File not found: {draft_path}", file=sys.stderr)
        return 1

    raw_text = draft_path.read_text(encoding="utf-8", errors="replace")
    directives = extract_directives(raw_text)
    rendered = render_markdown(draft_path, directives)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"[OK] Extracted {len(directives)} inline directive(s) from {draft_path} -> {out_path}")
    else:
        print(rendered)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
