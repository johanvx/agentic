#!/usr/bin/env python3
"""Zero-dependency extractor that syncs TODO/TBD stubs from outline.md or draft.md into paper/gap_backlog.md.

Recognizes standardized placeholder tags (including multi-line tags):
  - [EXP_TODO: E1 | spec...]
  - [FIG_TBD: F4 | spec...]
  - [TAB_TBD: T2 | spec...]
  - [LIT_TODO: L1 | spec...]
  - [DATA_TBD: E1 | spec...]
  - [CITE_NEEDED: topic...]

Aggregates repeated IDs across sections (e.g., E1 appearing in Abstract, Sec 3.2, and
Conclusions), preserves existing `[x] Done` statuses, and preserves any human-written
`## 导师确认记录` / `## Advisor Priority & Notes` section in an existing backlog file.

Uses only the Python 3 standard library.

Usage:
  python3 extract_gap_backlog.py paper/outline.md --out paper/gap_backlog.md
  python3 extract_gap_backlog.py paper/draft.md --out paper/gap_backlog.md
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ID_TAG_PATTERN = re.compile(
    r"\[(EXP_TODO|FIG_TBD|TAB_TBD|LIT_TODO|DATA_TBD)\s*:\s*([A-Za-z0-9_-]+)\s*(?:\|\s*([^\]]+))?\]",
    flags=re.DOTALL,
)
CITE_TAG_PATTERN = re.compile(
    r"\[(CITE_NEEDED)\s*:\s*([^\]]+)\]",
    flags=re.DOTALL,
)
BARE_DATA_TBD_PATTERN = re.compile(r"\[(DATA_TBD)\](?!\s*:)")

HEADING_PATTERN = re.compile(r"^(#{1,4})\s+(.+?)\s*$", flags=re.MULTILINE)
FENCE_PATTERN = re.compile(r"^```.*?^```", flags=re.MULTILINE | re.DOTALL)

TARGET_FILE_MAP: dict[str, str] = {
    "EXP_TODO": "`paper/context/03_results.md`",
    "FIG_TBD": "`paper/context/03_results.md`",
    "TAB_TBD": "`paper/context/03_results.md`",
    "DATA_TBD": "`paper/context/03_results.md`",
    "LIT_TODO": "`paper/context/04_refs.bib` + `05_lit_matrix.md`",
    "CITE_NEEDED": "`paper/context/04_refs.bib`",
}

TAG_PRIORITY: dict[str, int] = {
    "EXP_TODO": 1,
    "FIG_TBD": 2,
    "TAB_TBD": 3,
    "LIT_TODO": 4,
    "DATA_TBD": 5,
    "CITE_NEEDED": 6,
}


@dataclass
class BacklogItem:
    item_id: str
    primary_tag: str
    tags: list[str] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)
    specs: list[str] = field(default_factory=list)
    status: str = "`[ ] Pending`"


def collapse_ws(text: str) -> str:
    """Collapses internal newlines and excess spaces into a single clean line."""
    return re.sub(r"\s+", " ", text).strip()


def clean_heading(raw: str) -> str:
    """Strips Pandoc section IDs like {#sec:intro} from headings."""
    return re.sub(r"\s*\{#[^}]+\}\s*$", "", raw).strip()


def mask_code_fences(text: str) -> str:
    """Replaces fenced code blocks with equal-length spaces so regex offsets remain valid."""
    return FENCE_PATTERN.sub(lambda m: " " * (m.end() - m.start()), text)


def collect_headings(masked_text: str) -> list[tuple[int, str]]:
    """Collects (offset, heading_label) pairs for section attribution."""
    headings: list[tuple[int, str]] = []
    for m in HEADING_PATTERN.finditer(masked_text):
        headings.append((m.start(), clean_heading(m.group(2))))
    return headings


def find_enclosing_section(offset: int, headings: list[tuple[int, str]]) -> str:
    """Finds the nearest preceding Markdown heading for a given character offset."""
    current = "Top / Front Matter"
    for h_pos, h_title in headings:
        if h_pos <= offset:
            current = h_title
        else:
            break
    return current


def parse_existing_backlog(path: Path) -> tuple[dict[str, str], str]:
    """Extracts previously marked statuses and human advisor notes from an existing backlog."""
    statuses: dict[str, str] = {}
    advisor_notes = (
        "## 导师确认记录 / Advisor Priority & Notes（人工填写）\n"
        "- *(在此记录导师对各 E#/F#/L# 优先级的批示与特殊要求，重跑脚本会自动保留本区块)*\n"
    )
    if not path.is_file():
        return statuses, advisor_notes

    existing = path.read_text(encoding="utf-8")

    # Preserve checked/custom statuses from table rows: | **E1** | `EXP_TODO` | `[x] Done` | ...
    for line in existing.splitlines():
        m = re.match(r"^\|\s*\*\*([A-Za-z0-9_-]+)\*\*\s*\|\s*[^|]+\|\s*([^|]+)\|", line)
        if m:
            statuses[m.group(1).strip()] = m.group(2).strip()

    # Preserve advisor notes section verbatim if present.
    notes_match = re.search(
        r"(^##\s+(?:导师确认记录|Advisor Priority).*)$",
        existing,
        flags=re.MULTILINE | re.DOTALL,
    )
    if notes_match:
        advisor_notes = notes_match.group(1).rstrip() + "\n"

    return statuses, advisor_notes


def extract_items(text: str, prev_statuses: dict[str, str]) -> list[BacklogItem]:
    """Scans Markdown text for all placeholder tags and aggregates by ID."""
    masked = mask_code_fences(text)
    headings = collect_headings(masked)
    items_by_id: dict[str, BacklogItem] = {}

    def register(item_id: str, tag: str, spec: str, pos: int) -> None:
        section = find_enclosing_section(pos, headings)
        clean_spec = collapse_ws(spec) if spec else "(No description provided)"
        if item_id not in items_by_id:
            items_by_id[item_id] = BacklogItem(
                item_id=item_id,
                primary_tag=tag,
                tags=[tag],
                sections=[section],
                specs=[clean_spec],
                status=prev_statuses.get(item_id, "`[ ] Pending`"),
            )
            return

        item = items_by_id[item_id]
        if tag not in item.tags:
            item.tags.append(tag)
            if TAG_PRIORITY.get(tag, 99) < TAG_PRIORITY.get(item.primary_tag, 99):
                item.primary_tag = tag
        if section not in item.sections:
            item.sections.append(section)
        if clean_spec not in item.specs and clean_spec != "(No description provided)":
            item.specs.append(clean_spec)

    for m in ID_TAG_PATTERN.finditer(masked):
        tag = m.group(1).strip()
        item_id = m.group(2).strip()
        spec = m.group(3) or ""
        register(item_id, tag, spec, m.start())

    cite_idx = 1
    for m in CITE_TAG_PATTERN.finditer(masked):
        tag = m.group(1).strip()
        spec = m.group(2)
        register(f"CITE_{cite_idx}", tag, spec, m.start())
        cite_idx += 1

    bare_idx = 1
    for m in BARE_DATA_TBD_PATTERN.finditer(masked):
        register(f"TBD_{bare_idx}", "DATA_TBD", "Unnumbered DATA_TBD placeholder", m.start())
        bare_idx += 1

    return sorted(
        items_by_id.values(),
        key=lambda x: (TAG_PRIORITY.get(x.primary_tag, 99), x.item_id),
    )


def render_backlog(
    source_path: Path,
    items: list[BacklogItem],
    advisor_notes: str,
) -> str:
    """Renders paper/gap_backlog.md."""
    pending = sum(1 for i in items if "Done" not in i.status and "[x]" not in i.status.lower())
    lines = [
        "# Paper Gap Backlog (实验、图表与文献对比缺口清单)",
        "",
        f"> Last synced: {date.today().isoformat()} | Source scanned: `{source_path}` | Open stubs: {pending} / {len(items)}",
        "",
    ]

    if not items:
        lines.extend([
            "All placeholder stubs (`EXP_TODO`, `FIG_TBD`, `TAB_TBD`, `LIT_TODO`, `DATA_TBD`, `CITE_NEEDED`) are **cleared (0 remaining)**.",
            "",
        ])
    else:
        lines.extend([
            "| ID | 类型 | 状态 | 涉及章节 | 具体补齐规格（供算例/文献执行） | 对应真值目标文件 |",
            "| :--- | :--- | :---: | :--- | :--- | :--- |",
        ])
        for it in items:
            tags_str = ", ".join(f"`{t}`" for t in it.tags)
            sec_str = "; ".join(it.sections).replace("|", "\\|")
            spec_str = " / ".join(it.specs).replace("|", "\\|")
            target = TARGET_FILE_MAP.get(it.primary_tag, "`paper/context/`")
            lines.append(
                f"| **{it.item_id}** | {tags_str} | {it.status} | {sec_str} | {spec_str} | {target} |"
            )
        lines.append("")

    lines.append(advisor_notes.rstrip())
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract standardized placeholder stubs from outline.md or draft.md into paper/gap_backlog.md."
    )
    parser.add_argument("source", help="Path to paper/outline.md or paper/draft.md.")
    parser.add_argument(
        "--out",
        default="paper/gap_backlog.md",
        help="Output backlog Markdown file (default: paper/gap_backlog.md).",
    )
    args = parser.parse_args()

    src_path = Path(args.source)
    if not src_path.is_file():
        print(f"[ERROR] Source file not found: {src_path}", file=sys.stderr)
        return 1

    out_path = Path(args.out)
    prev_statuses, advisor_notes = parse_existing_backlog(out_path)
    items = extract_items(src_path.read_text(encoding="utf-8"), prev_statuses)
    rendered = render_backlog(src_path, items, advisor_notes)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"[OK] Extracted {len(items)} stub(s) from {src_path} -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
