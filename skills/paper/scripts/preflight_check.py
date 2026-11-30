#!/usr/bin/env python3
"""Zero-dependency deterministic preflight auditor for ANE/PNE Markdown manuscripts.

Checks:
  1. Placeholder stubs (EXP_TODO, FIG_TBD, TAB_TBD, LIT_TODO, DATA_TBD, CITE_NEEDED)
     and cross-checks them against paper/gap_backlog.md.
  2. BibTeX citation keys ([@key] / @key) against paper/context/04_refs.bib.
  3. Pandoc-crossref labels ({#fig:}, {#tbl:}, {#eq:}, {#sec:}) vs references (@fig:, etc.).
  4. Image file existence on disk.
  5. Abstract word count & Elsevier Highlights length (<= 85 characters per bullet).
  6. Elsevier 2026 mandatory back-matter sections (CRediT, Competing Interest, Data Availability, GenAI Declaration).
  7. Anti-AI-slop cliché scanner with exact line numbers.

Uses only the Python 3 standard library.

Usage:
  python3 preflight_check.py paper/draft.md \
    --bib paper/context/04_refs.bib \
    --backlog paper/gap_backlog.md \
    --mode draft \
    --out paper/review/_preflight.md
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

STUB_PATTERN = re.compile(
    r"\[(EXP_TODO|FIG_TBD|TAB_TBD|LIT_TODO|DATA_TBD|CITE_NEEDED)(?:\s*:[^\]]*)?\]",
    flags=re.DOTALL,
)
STUB_ID_PATTERN = re.compile(
    r"\[(EXP_TODO|FIG_TBD|TAB_TBD|LIT_TODO|DATA_TBD)\s*:\s*([A-Za-z0-9_-]+)",
)

CROSSREF_PREFIXES = ("fig", "tbl", "eq", "sec", "lst")

AI_SLOP_PHRASES: list[str] = [
    r"\bdelve(?:s|d|ing)?\b",
    r"\btapestry\b",
    r"\bparadigm\s+shift\b",
    r"\bgroundbreaking\b",
    r"\brevolutioniz(?:e|es|ed|ing)\b",
    r"\bgame[- ]changing\b",
    r"\bunprecedented\b",
    r"\bunderscor(?:e|es|ed|ing)\b",
    r"\bpivotal\b",
    r"\bseamless(?:ly)?\b",
    r"\btestament\s+to\b",
    r"\bspearhead(?:s|ed|ing)?\b",
    r"\bbolster(?:s|ed|ing)?\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\bpaves?\s+the\s+way\b",
    r"\bit\s+is\s+worth\s+noting\s+that\b",
    r"\bnotably,\s+",
    r"\bharness(?:es|ed|ing)?\b",
    r"\bleverag(?:e|es|ed|ing)\b",
]

# Words that normally open an English sentence. A capitalised "Harness" after
# one of them is the banned verb, not a product name such as "DeepSeek Harness".
SENTENCE_STARTERS = {
    "a",
    "an",
    "and",
    "but",
    "i",
    "if",
    "it",
    "our",
    "so",
    "that",
    "the",
    "then",
    "these",
    "they",
    "this",
    "those",
    "to",
    "we",
    "you",
}

REQUIRED_ELSEVIER_SECTIONS: list[tuple[str, str]] = [
    ("CRediT Authorship Statement", r"(?i)^#{1,3}\s+.*credit\b"),
    ("Declaration of Competing Interest", r"(?i)^#{1,3}\s+.*competing\s+interest"),
    ("Data Availability Statement", r"(?i)^#{1,3}\s+.*data\s+availability"),
    ("Elsevier GenAI Declaration", r"(?i)^#{1,3}\s+.*generative\s+ai"),
]


@dataclass
class Issue:
    severity: str  # P0, P1, P2
    category: str
    line: int | None
    detail: str


def mask_preserving_newlines(text: str) -> str:
    """Masks fenced code blocks and inline code spans while keeping line numbers exact."""
    def blank(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    masked = re.sub(r"^```.*?^```", blank, text, flags=re.MULTILINE | re.DOTALL)
    masked = re.sub(r"`[^`\n]+`", blank, masked)
    # Strip YAML frontmatter from body scans (still keeping line numbers exact).
    if masked.startswith("---\n"):
        end_fm = masked.find("\n---", 4)
        if end_fm != -1:
            end_line = masked.find("\n", end_fm + 4)
            cutoff = end_line + 1 if end_line != -1 else len(masked)
            masked = re.sub(r"[^\n]", " ", masked[:cutoff]) + masked[cutoff:]
    return masked


def offset_to_line(text: str, offset: int) -> int:
    """Converts a 0-based character offset into a 1-based line number."""
    return text.count("\n", 0, offset) + 1


def parse_bib_keys(bib_path: Path) -> set[str]:
    """Extracts all entry citekeys from a .bib file."""
    if not bib_path.is_file():
        return set()
    content = bib_path.read_text(encoding="utf-8", errors="replace")
    keys: set[str] = set()
    for m in re.finditer(r"^\s*@([A-Za-z]+)\s*\{\s*([^,\s]+)\s*,", content, flags=re.MULTILINE):
        if m.group(1).lower() not in {"comment", "preamble", "string"}:
            keys.add(m.group(2).strip())
    return keys


def parse_backlog_ids(backlog_path: Path) -> set[str]:
    """Extracts tracked IDs (e.g., E1, F4, L1) from paper/gap_backlog.md."""
    if not backlog_path.is_file():
        return set()
    ids: set[str] = set()
    for line in backlog_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^\|\s*\*\*([A-Za-z0-9_-]+)\*\*\s*\|", line)
        if m:
            ids.add(m.group(1).strip())
    return ids


def extract_section_block(raw_text: str, heading_regex: str) -> tuple[str, int] | None:
    """Extracts text under a specific Markdown heading until the next heading of equal/higher level."""
    lines = raw_text.splitlines()
    start_idx: int | None = None
    start_level = 0

    for idx, line in enumerate(lines):
        hm = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if hm and re.search(heading_regex, hm.group(2), flags=re.IGNORECASE):
            start_idx = idx + 1
            start_level = len(hm.group(1))
            break

    if start_idx is None:
        return None

    collected: list[str] = []
    for idx in range(start_idx, len(lines)):
        hm = re.match(r"^(#{1,4})\s+", lines[idx])
        if hm and len(hm.group(1)) <= start_level:
            break
        collected.append(lines[idx])

    return "\n".join(collected), start_idx + 1


def check_stubs(
    masked: str,
    mode: str,
    backlog_ids: set[str] | None,
    issues: list[Issue],
) -> list[tuple[int, str]]:
    """Checks for placeholder stubs according to draft vs. submission mode."""
    found: list[tuple[int, str]] = []
    for m in STUB_PATTERN.finditer(masked):
        line_no = offset_to_line(masked, m.start())
        snippet = re.sub(r"\s+", " ", m.group(0)).strip()
        if len(snippet) > 100:
            snippet = snippet[:97] + "..."
        found.append((line_no, snippet))

        if mode == "submission":
            issues.append(Issue("P0", "Zero-TBD Gate", line_no, f"Unresolved placeholder in submission mode: `{snippet}`"))
        else:
            id_m = STUB_ID_PATTERN.match(m.group(0))
            if id_m and backlog_ids is not None:
                stub_id = id_m.group(2)
                if stub_id not in backlog_ids:
                    issues.append(
                        Issue(
                            "P1",
                            "Untracked Stub",
                            line_no,
                            f"Stub ID `{stub_id}` not found in `gap_backlog.md` (re-run `extract_gap_backlog.py`).",
                        )
                    )
            elif m.group(1) != "CITE_NEEDED" and not id_m:
                issues.append(
                    Issue(
                        "P1",
                        "Malformed Stub",
                        line_no,
                        f"Placeholder lacks standardized tracking ID (`[TAG: ID | spec]`): `{snippet}`",
                    )
                )
    return found


def check_citations(
    masked: str,
    bib_keys: set[str] | None,
    issues: list[Issue],
) -> tuple[set[str], set[str]]:
    """Checks all Pandoc citations against 04_refs.bib."""
    cited: set[str] = set()
    cite_lines: dict[str, int] = {}

    # Match @key not preceded by word/dot/plus/hyphen (excludes email addresses).
    for m in re.finditer(r"(?<![A-Za-z0-9_.+-])@([A-Za-z][A-Za-z0-9_:-]*)", masked):
        token = m.group(1)
        # Skip Pandoc-crossref identifiers (fig:, tbl:, eq:, sec:, lst:)
        if ":" in token and token.split(":", 1)[0].lower() in CROSSREF_PREFIXES:
            continue
        # Strip trailing punctuation occasionally attached to bare citations
        key = token.rstrip(".,;:)")
        if not key:
            continue
        cited.add(key)
        cite_lines.setdefault(key, offset_to_line(masked, m.start()))

    missing: set[str] = set()
    if bib_keys is not None:
        for key in sorted(cited):
            if key not in bib_keys:
                missing.add(key)
                issues.append(
                    Issue(
                        "P0",
                        "Missing Citation",
                        cite_lines[key],
                        f"Citekey `@{key}` not found in BibTeX file.",
                    )
                )
    return cited, missing


def check_crossrefs_and_images(
    masked: str,
    draft_path: Path,
    mode: str,
    issues: list[Issue],
) -> tuple[set[str], set[str]]:
    """Checks Pandoc-crossref definitions/references and local image file paths."""
    defined: set[str] = set()
    referenced: set[str] = set()
    ref_lines: dict[str, int] = {}

    # Pandoc attributes {#fig:id}, {#tbl:id}, {#eq:id}, {#sec:id}
    for m in re.finditer(r"\{#((?:fig|tbl|eq|sec|lst):[A-Za-z0-9_-]+)", masked):
        defined.add(m.group(1))
    # LaTeX \label{eq:id}
    for m in re.finditer(r"\\label\{((?:fig|tbl|eq|sec|lst):[A-Za-z0-9_-]+)\}", masked):
        defined.add(m.group(1))

    # Crossref references @fig:id, @tbl:id, @eq:id, @sec:id
    for m in re.finditer(r"(?<![A-Za-z0-9_.+-])@((?:fig|tbl|eq|sec|lst):[A-Za-z0-9_-]+)", masked):
        ref = m.group(1)
        referenced.add(ref)
        ref_lines.setdefault(ref, offset_to_line(masked, m.start()))

    for ref in sorted(referenced):
        if ref not in defined:
            sev = "P0" if mode == "submission" else "P1"
            issues.append(
                Issue(
                    sev,
                    "Broken Crossref",
                    ref_lines[ref],
                    f"Reference `@{ref}` has no matching `{{#{ref}}}` or `\\label{{{ref}}}` definition.",
                )
            )

    for label in sorted(defined):
        if label.startswith(("fig:", "tbl:")) and label not in referenced:
            issues.append(
                Issue(
                    "P1",
                    "Unreferenced Display Item",
                    None,
                    f"Defined `{{#{label}}}` is never referenced in prose via `@{label}`.",
                )
            )

    # Check Markdown image links: ![caption](path)
    for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", masked):
        img_target = m.group(1).strip().strip("<>")
        if img_target.startswith(("http://", "https://", "data:")):
            continue
        line_no = offset_to_line(masked, m.start())
        exists = Path(img_target).is_file() or (draft_path.parent / img_target).is_file()
        if not exists:
            sev = "P0" if mode == "submission" else "P1"
            issues.append(
                Issue(
                    sev,
                    "Missing Figure File",
                    line_no,
                    f"Referenced figure path `{img_target}` not found on disk.",
                )
            )

    return defined, referenced


def check_front_and_back_matter(raw_text: str, mode: str, issues: list[Issue]) -> dict[str, str]:
    """Checks Abstract word count, Highlights bullet lengths (<= 85 chars), and Elsevier statements."""
    metrics: dict[str, str] = {}

    # Abstract word count
    abs_res = extract_section_block(raw_text, r"\babstract\b")
    if abs_res is None:
        sev = "P0" if mode == "submission" else "P1"
        issues.append(Issue(sev, "Missing Abstract", None, "No `# Abstract` / `## Abstract` heading found."))
        metrics["abstract_words"] = "Missing"
    else:
        abs_text, abs_line = abs_res
        clean_abs = STUB_PATTERN.sub(" ", abs_text)
        words = re.findall(r"\b[\w'-]+\b", clean_abs)
        wcount = len(words)
        metrics["abstract_words"] = str(wcount)
        if wcount > 260:
            issues.append(
                Issue(
                    "P1",
                    "Abstract Length",
                    abs_line,
                    f"Abstract has {wcount} words (ANE/PNE target is typically 200–250 words).",
                )
            )
        elif wcount < 80:
            issues.append(
                Issue(
                    "P1",
                    "Abstract Length",
                    abs_line,
                    f"Abstract is very short ({wcount} words); verify quantitative results are included.",
                )
            )

    # Highlights check (3-5 bullets, each <= 85 characters including spaces)
    hl_res = extract_section_block(raw_text, r"\bhighlights\b")
    if hl_res is None:
        sev = "P0" if mode == "submission" else "P1"
        issues.append(Issue(sev, "Missing Highlights", None, "No `# Highlights` / `## Highlights` section found (required for ANE/PNE)."))
        metrics["highlights"] = "Missing"
    else:
        hl_text, hl_start_line = hl_res
        bullets: list[tuple[int, str]] = []
        for offset_idx, line in enumerate(hl_text.splitlines()):
            bm = re.match(r"^\s*(?:[-*+]|\d+\.)\s+(.+?)\s*$", line)
            if bm:
                bullets.append((hl_start_line + offset_idx, bm.group(1).strip()))
        metrics["highlights"] = f"{len(bullets)} bullets"
        if not (3 <= len(bullets) <= 5):
            issues.append(
                Issue(
                    "P1",
                    "Highlights Count",
                    hl_start_line,
                    f"Found {len(bullets)} Highlight bullets (Elsevier requires 3–5 bullets).",
                )
            )
        for line_no, btext in bullets:
            if len(btext) > 85:
                sev = "P0" if mode == "submission" else "P1"
                issues.append(
                    Issue(
                        sev,
                        "Highlights Char Limit",
                        line_no,
                        f"Highlight exceeds 85 chars ({len(btext)} chars): \"{btext}\"",
                    )
                )

    # Elsevier mandatory back-matter statements
    missing_stmts: list[str] = []
    for label, pattern in REQUIRED_ELSEVIER_SECTIONS:
        if not re.search(pattern, raw_text, flags=re.MULTILINE):
            missing_stmts.append(label)
            sev = "P0" if mode == "submission" else "P2"
            issues.append(Issue(sev, "Elsevier Compliance", None, f"Missing required statement section: `{label}`."))
    metrics["missing_elsevier_statements"] = str(len(missing_stmts))

    return metrics


def check_ai_slop(masked: str, issues: list[Issue]) -> int:
    """Scans prose for banned AI-slop clichés and flags line numbers."""
    hits = 0
    for pat in AI_SLOP_PHRASES:
        for m in re.finditer(pat, masked, flags=re.IGNORECASE):
            # A product name such as "DeepSeek Harness" appears in the mandatory
            # GenAI declaration and is not the banned verb "harness". Skip a
            # capitalised "Harness" that follows another capitalised word, but
            # keep flagging ordinary sentences such as "We harness SIMD".
            hit = m.group(0).strip()
            line_start = masked.rfind("\n", 0, m.start()) + 1
            if re.fullmatch(r"(?i)harness(?:es|ed|ing)?", hit) and hit[:1].isupper():
                before = masked[line_start : m.start()]
                previous = re.search(r"([A-Za-z][A-Za-z0-9.-]*)\s+$", before)
                if (
                    previous
                    and previous.group(1)[:1].isupper()
                    and previous.group(1).lower() not in SENTENCE_STARTERS
                ):
                    continue
            hits += 1
            line_no = offset_to_line(masked, m.start())
            issues.append(
                Issue(
                    "P2",
                    "Anti-AI-Slop",
                    line_no,
                    f"Flagged cliché phrasing `{m.group(0).strip()}` — replace with concrete engineering wording.",
                )
            )
    return hits


def render_report(
    draft_path: Path,
    mode: str,
    issues: list[Issue],
    stubs: list[tuple[int, str]],
    cited: set[str],
    defined_refs: set[str],
    metrics: dict[str, str],
) -> str:
    """Renders deterministic preflight report in Markdown."""
    p0 = sum(1 for i in issues if i.severity == "P0")
    p1 = sum(1 for i in issues if i.severity == "P1")
    p2 = sum(1 for i in issues if i.severity == "P2")

    lines = [
        f"# Automated Preflight Audit (`_preflight.md`)",
        "",
        f"> Manuscript: `{draft_path}` | Mode: `{mode}` | P0: **{p0}** | P1: **{p1}** | P2: **{p2}**",
        "",
        "## 1. Quick Metrics",
        f"- **Placeholders Remaining:** `{len(stubs)}`",
        f"- **Unique Citations Used:** `{len(cited)}`",
        f"- **Defined Crossref Labels (`fig`/`tbl`/`eq`/`sec`):** `{len(defined_refs)}`",
        f"- **Abstract Word Count:** `{metrics.get('abstract_words', 'N/A')}`",
        f"- **Highlights:** `{metrics.get('highlights', 'N/A')}`",
        f"- **Missing Elsevier Back-Matter Statements:** `{metrics.get('missing_elsevier_statements', 'N/A')}`",
        "",
    ]

    if stubs:
        lines.extend([
            "## 2. Detected Placeholder Stubs",
            "",
            "| Line | Placeholder |",
            "| :---: | :--- |",
        ])
        for line_no, snippet in stubs:
            lines.append(f"| {line_no} | `{snippet.replace('|', '\\|')}` |")
        lines.append("")

    lines.append("## 3. Preflight Findings")
    lines.append("")
    if not issues:
        lines.append("_All automated preflight checks passed with 0 issues._")
    else:
        lines.extend([
            "| Severity | Category | Line | Detail |",
            "| :---: | :--- | :---: | :--- |",
        ])
        order = {"P0": 0, "P1": 1, "P2": 2}
        for it in sorted(issues, key=lambda x: (order.get(x.severity, 9), x.line or 999999)):
            ln = str(it.line) if it.line is not None else "-"
            lines.append(f"| `{it.severity}` | {it.category} | {ln} | {it.detail.replace('|', '\\|')} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic preflight checker for ANE/PNE Markdown drafts.")
    parser.add_argument("draft", help="Path to paper/draft.md.")
    parser.add_argument("--bib", default="paper/context/04_refs.bib", help="Path to BibTeX file.")
    parser.add_argument("--backlog", default="paper/gap_backlog.md", help="Path to gap_backlog.md.")
    parser.add_argument(
        "--mode",
        choices=("draft", "submission"),
        default="draft",
        help="Audit strictness: 'draft' allows tracked stubs; 'submission' enforces Zero-TBD gate.",
    )
    parser.add_argument("--out", default=None, help="Optional output Markdown report path.")
    args = parser.parse_args()

    draft_path = Path(args.draft)
    if not draft_path.is_file():
        print(f"[ERROR] Draft file not found: {draft_path}", file=sys.stderr)
        return 1

    raw_text = draft_path.read_text(encoding="utf-8", errors="replace")
    masked = mask_preserving_newlines(raw_text)

    bib_path = Path(args.bib)
    bib_keys = parse_bib_keys(bib_path) if bib_path.is_file() else None
    backlog_path = Path(args.backlog)
    backlog_ids = parse_backlog_ids(backlog_path) if backlog_path.is_file() else None

    issues: list[Issue] = []
    if bib_keys is None:
        issues.append(Issue("P1", "Missing BibTeX", None, f"BibTeX file `{bib_path}` not found; citation verification skipped."))

    stubs = check_stubs(masked, args.mode, backlog_ids, issues)
    cited, _ = check_citations(masked, bib_keys, issues)
    defined_refs, _ = check_crossrefs_and_images(masked, draft_path, args.mode, issues)
    metrics = check_front_and_back_matter(raw_text, args.mode, issues)
    check_ai_slop(masked, issues)

    report = render_report(draft_path, args.mode, issues, stubs, cited, defined_refs, metrics)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        p0_count = sum(1 for i in issues if i.severity == "P0")
        print(f"[OK] Preflight report written to {out_path} (mode={args.mode}, P0={p0_count}, total={len(issues)})")
    else:
        print(report)

    return 2 if any(i.severity == "P0" for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())