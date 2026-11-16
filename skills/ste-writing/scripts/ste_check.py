#!/usr/bin/env python3
"""Advisory ASD-STE100 checker for prose drafts.

Reports the violations a reader notices first: sentences over the word cap,
semicolons, Latin abbreviations, progressive and passive forms, nominalizations,
modal piles, long paragraphs and empty Chinese evaluation. It is a reading aid, not
a compliance test: it does not have the STE dictionary, it cannot tell a technical
noun from a common noun, and it ignores code, headings and tables.

Usage:
    python3 ste_check.py draft.md
    python3 ste_check.py --proc runbook.md
    python3 ste_check.py --check draft.md
    python3 ste_check.py --zh-cap 45 draft.md
    cat draft.md | python3 ste_check.py -

Exit status is 0 unless --check is given and a violation is found.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
ABBREVIATIONS = {
    "e.g.", "i.e.", "etc.", "cf.", "vs.", "viz.", "al.", "fig.", "figs.", "eq.",
    "eqs.", "sec.", "secs.", "ref.", "refs.", "no.", "nos.", "approx.", "resp.",
}
LATIN = re.compile(
    r"(?<![A-Za-z])(?:e\.g\.|i\.e\.|etc\.|cf\.|et al\.|vs\.|viz\.)(?![A-Za-z])",
    re.IGNORECASE,
)
PROGRESSIVE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ing)\b", re.IGNORECASE
)
PARTICIPLE_TRAILER = re.compile(
    r",\s*(?:enabling|ensuring|allowing|making|showing|indicating|suggesting|"
    r"highlighting|providing|using|leading|resulting)\b",
    re.IGNORECASE,
)
PASSIVE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ed|shown|given|taken|made|done|"
    r"found|seen|known|held|built|written|set)\b",
    re.IGNORECASE,
)
NOMINAL = re.compile(
    r"\b(?:perform|performs|performed|performing|conduct|conducts|conducted|"
    r"conducting|carry out|carries out|carried out|carrying out|provide|provides|"
    r"provided|providing)\s+(?:a|an|the)\s+\w{4,}(?:tion|ment|ance|ence|ity|sis)\b"
    r"|\bmake\s+(?:a|an)\s+\w{4,}(?:tion|ment|ance|ence|ity|sis)\b",
    re.IGNORECASE,
)
MODALS = re.compile(
    r"\b(?:might|may|could|possibly|potentially|somewhat|arguably|perhaps)\b",
    re.IGNORECASE,
)
HYPE = re.compile(
    r"\b(?:robust|robustly|seamless|seamlessly|comprehensive|powerful|cutting-edge|"
    r"state-of-the-art|novel|revolutionary|highly effective)\b",
    re.IGNORECASE,
)
SIGNIFICANT = re.compile(r"\bsignificant(?:ly)?\b", re.IGNORECASE)
DIGIT = re.compile(r"\d")
ZH_EMPTY = re.compile(
    r"(?:具有重要意义|有效提升|显著提高|大幅提升|全面提升|进一步加强|不断优化|"
    r"起到重要作用|发挥重要作用|提供了有力支撑|奠定了坚实基础|具有广阔前景)"
)
ZH_SHELL = re.compile(
    r"(?:进行|实施|开展|作出|加以|予以|给予)(?:了|一个)?[\u4e00-\u9fff]{0,4}"
    r"(?:优化|提升|改进|分析|研究|评测|验证|部署|设计|讨论|说明|梳理|总结|检查)"
)
ZH_RECEIVE = re.compile(
    r"(?:得到|受到|获得)(?:了|一个)?[\u4e00-\u9fff]{0,4}"
    r"(?:提升|改进|优化|支持|认可|验证|应用|关注|重视)"
)
ZH_PASSIVE = re.compile(r"被(?![动告])[\u4e00-\u9fff]{1,4}")
ZH_NOMINAL = re.compile(r"[\u4e00-\u9fff]{2}(?:性|度|化)(?:的|程度|水平|能力|问题)")
ZH_SKELETON = re.compile(r"(?:首先|其次|再次|最后|其一|其二|一方面|另一方面|综上所述|总而言之)")
ZH_SEMI = re.compile(r"[;；]")
ZH_HALF_PUNCT = re.compile(r"(?:[\u4e00-\u9fff][,;:?!]|[,;:?!][\u4e00-\u9fff])")
ZH_SPACE_BEFORE_PUNCT = re.compile(r"[ \t]+[，。；：？！、]")

MAX_PARAGRAPH_SENTENCES = 6


@dataclass
class Finding:
    line: int
    tag: str
    message: str
    excerpt: str
    blocking: bool = True


@dataclass
class Block:
    """A paragraph or list item joined into one string, with the line of every offset."""

    text: str
    starts: list[tuple[int, int]]
    kind: str = "prose"

    def line_at(self, offset: int) -> int:
        line = self.starts[0][1] if self.starts else 1
        for start, number in self.starts:
            if start > offset:
                break
            line = number
        return line


def prose_blocks(text: str) -> list[Block]:
    """Group prose lines into paragraphs.

    Fenced code, headings, rules and table delimiters are dropped. Remaining lines
    are joined with a space so a sentence that wraps across lines stays one
    sentence, while the offset map keeps line numbers usable in the report.
    """
    blocks: list[Block] = []
    current: list[tuple[int, str]] = []
    fence = False
    bullet = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")

    def flush(kind: str = "prose") -> None:
        if not current:
            return
        parts: list[str] = []
        starts: list[tuple[int, int]] = []
        offset = 0
        for number, line in current:
            starts.append((offset, number))
            parts.append(line)
            offset += len(line) + 1
        blocks.append(Block(" ".join(parts), starts, kind))
        current.clear()

    for number, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fence = not fence
            flush()
            continue
        if fence:
            continue
        if not stripped:
            flush()
            continue
        if stripped.startswith("#"):
            flush()
            continue
        if re.fullmatch(r"[-*_]{3,}", stripped):
            flush()
            continue
        if stripped.startswith("|"):
            flush()
            continue
        text_line = re.sub(r"`[^`]*`", "IDENT", raw.strip())
        if bullet.match(stripped):
            flush()
            blocks.append(Block(text_line, [(0, number)], "list"))
            continue
        current.append((number, text_line))
    flush()
    return blocks


def split_sentences(text: str) -> list[tuple[int, str]]:
    """Split on . ! ? 。！？ with guards against abbreviations, initials and decimals."""
    spans: list[tuple[int, str]] = []
    start = 0
    index = 0
    while index < len(text):
        char = text[index]
        if char not in ".!?。！？":
            index += 1
            continue
        if char == ".":
            token = text[start:index].split()[-1].lower() if text[start:index].split() else ""
            tail = token.split("(")[-1]
            if token in ABBREVIATIONS or tail in ABBREVIATIONS or f"{tail}." in ABBREVIATIONS:
                index += 1
                continue
            if len(tail) == 1 and tail.isalpha():
                index += 1
                continue
            if 0 < index < len(text) - 1 and text[index - 1].isdigit() and text[index + 1].isdigit():
                index += 1
                continue
        end = index + 1
        while end < len(text) and text[end] in ".!?。！？\"'”’)":
            end += 1
        sentence = text[start:end].strip()
        if sentence:
            spans.append((start, sentence))
        start = end
        index = end
    tail = text[start:].strip()
    if tail:
        spans.append((start, tail))
    return spans


def is_chinese(sentence: str) -> bool:
    """Chinese prose, including sentences that carry English field terms."""
    if not sentence:
        return False
    count = len(CJK.findall(sentence))
    return count >= 8 or (count >= 5 and count / len(sentence) > 0.15)


def check_chinese(line: int, sentence: str, cap: int) -> list[Finding]:
    """Heuristic Chinese checks.

    The caps and the clause count are calibrations, not standard values: Chinese has
    no ASD-STE100 dictionary, and these limits approximate the English 20 and 25
    word sentences. Every threshold here is a reading aid.
    """
    findings: list[Finding] = []
    text = excerpt(sentence)
    chars = len(CJK.findall(sentence))
    if chars > cap:
        findings.append(Finding(line, "ZHLONG", f"{chars} characters, cap {cap}", text))
    commas = sentence.count("，") + sentence.count(",")
    if commas >= 4:
        findings.append(Finding(line, "ZHCLAUSE", f"{commas + 1} clauses. Split into two sentences.", text))
    shell = ZH_SHELL.search(sentence)
    if shell:
        findings.append(Finding(line, "ZHSHELL", f"shell verb: {shell.group(0)}. Use the verb directly.", text))
    receive = ZH_RECEIVE.search(sentence)
    if receive:
        findings.append(Finding(line, "ZHSHELL", f"shell passive: {receive.group(0)}. Name the actor.", text))
    empty = ZH_EMPTY.search(sentence)
    if empty:
        findings.append(Finding(line, "ZHEMPTY", f"empty evaluation: {empty.group(0)}. Replace it with a measurement or delete it.", text, False))
    if sentence.count("的") >= 3:
        findings.append(Finding(line, "ZHDCHAIN", f"{sentence.count('的')} 的 in one sentence. Split the modifiers.", text, False))
    passive = ZH_PASSIVE.search(sentence)
    if passive:
        findings.append(Finding(line, "ZHBEI", f"被 passive: {passive.group(0)}. Name the actor.", text, False))
    nominal = ZH_NOMINAL.search(sentence)
    if nominal:
        findings.append(Finding(line, "ZHNOMINAL", f"nominalization: {nominal.group(0)}. Use a verb or a number.", text, False))
    # A line that lists punctuation marks is a demonstration, not prose.
    if not re.search(r"[，。；：？！、（）]{3,}", sentence):
        if ZH_SEMI.search(sentence):
            findings.append(Finding(line, "ZHSEMI", "semicolon joins sentences. Write two sentences.", text))
        half = ZH_HALF_PUNCT.search(sentence)
        if half:
            findings.append(Finding(line, "ZHPUNCT", f"half-width punctuation: {half.group(0)}. Use the full-width form.", text))
        space = ZH_SPACE_BEFORE_PUNCT.search(sentence)
        if space:
            findings.append(Finding(line, "ZHSPACE", "space before full-width punctuation", text))
    return findings


def excerpt(sentence: str) -> str:
    return sentence if len(sentence) <= 120 else sentence[:117] + "..."


PUNCTUATION_MARKS = re.compile(r"[，。；：？！、（）「」“”\"'..,;:?!()\[\]—…]")


def check_sentence(line: int, sentence: str, cap: int, zh_cap: int) -> list[Finding]:
    # A fragment that is almost only punctuation is a list of marks, not a sentence.
    if len(sentence) >= 4 and len(PUNCTUATION_MARKS.findall(sentence)) / len(sentence) > 0.6:
        return []
    if is_chinese(sentence):
        return check_chinese(line, sentence, zh_cap)
    findings: list[Finding] = []
    text = excerpt(sentence)
    count = len(sentence.split())
    if count > cap:
        findings.append(Finding(line, "LONG", f"{count} words, cap {cap}", text))
    if ";" in sentence or "；" in sentence:
        findings.append(Finding(line, "SEMI", "semicolon. Write two sentences.", text))
    latin = LATIN.search(sentence)
    if latin:
        findings.append(Finding(line, "LATIN", f"Latin abbreviation \"{latin.group(0)}\". Write it in English.", text))
    progressive = PROGRESSIVE.search(sentence)
    if progressive:
        findings.append(Finding(line, "ING", f"progressive form: {progressive.group(0)}", text, False))
    if PARTICIPLE_TRAILER.search(sentence):
        findings.append(Finding(line, "TRAILER", "participial trailer. Start a new sentence.", text))
    passive = PASSIVE.search(sentence)
    if passive:
        findings.append(Finding(line, "PASSIVE", f"passive: {passive.group(0)}. Name the actor.", text, False))
    nominal = NOMINAL.search(sentence)
    if nominal:
        findings.append(Finding(line, "NOMINAL", f"nominalization: {nominal.group(0)}. Use the verb.", text))
    modals = sorted({match.lower() for match in MODALS.findall(sentence)})
    if len(modals) >= 2:
        findings.append(Finding(line, "MODALS", f"modal pile: {', '.join(modals)}", text))
    hype = HYPE.search(sentence)
    if hype:
        findings.append(Finding(line, "HYPE", f"unmeasured claim: {hype.group(0)}", text, False))
    if SIGNIFICANT.search(sentence) and not DIGIT.search(sentence):
        findings.append(Finding(line, "SIGNIFICANT", "significant without a test or a number", text, False))
    return findings


def check_text(text: str, cap: int, zh_cap: int) -> tuple[list[Finding], dict[str, int]]:
    findings: list[Finding] = []
    total = 0
    chinese = 0
    longest = 0
    for block in prose_blocks(text):
        sentences = split_sentences(block.text)
        total += len(sentences)
        if block.kind == "prose" and len(ZH_SKELETON.findall(block.text)) >= 2:
            findings.append(
                Finding(
                    block.line_at(0),
                    "ZHSKELETON",
                    "connector skeleton. Organize by content, or use numbered steps.",
                    excerpt(block.text),
                    False,
                )
            )
        if block.kind == "prose" and len(sentences) > MAX_PARAGRAPH_SENTENCES:
            findings.append(
                Finding(
                    block.line_at(0),
                    "PARAGRAPH",
                    f"{len(sentences)} sentences; split at six",
                    excerpt(block.text),
                )
            )
        for start, sentence in sentences:
            findings.extend(check_sentence(block.line_at(start), sentence, cap, zh_cap))
            if is_chinese(sentence):
                chinese += 1
            else:
                longest = max(longest, len(sentence.split()))
    return findings, {"sentences": total, "chinese": chinese, "longest": longest}


def main() -> int:
    parser = argparse.ArgumentParser(description="Advisory ASD-STE100 checker for prose.")
    parser.add_argument("files", nargs="+", help="Markdown or text files, or - for stdin")
    parser.add_argument("--proc", action="store_true", help="procedural cap of 20 words instead of 25")
    parser.add_argument("--zh-cap", type=int, default=None, help="Chinese character cap (default 55, or 40 with --proc)")
    parser.add_argument("--check", action="store_true", help="exit non-zero when a violation is found")
    args = parser.parse_args()

    cap = 20 if args.proc else 25
    zh_cap = args.zh_cap if args.zh_cap else (40 if args.proc else 55)
    failed = False
    for name in args.files:
        if name == "-":
            text = sys.stdin.read()
            label = "<stdin>"
        else:
            try:
                text = Path(name).read_text(encoding="utf-8")
            except OSError as error:
                print(f"{name}: cannot read: {error}", file=sys.stderr)
                return 2
            label = name

        findings, stats = check_text(text, cap, zh_cap)
        blocking = [finding for finding in findings if finding.blocking]
        for finding in sorted(findings, key=lambda item: (item.line, item.tag)):
            print(f"{label}:{finding.line}: {finding.tag}: {finding.message} | {finding.excerpt}")
        print(
            f"{label}: {stats['sentences']} sentences ({stats['chinese']} Chinese), "
            + (f"longest {stats['longest']} words, " if stats["longest"] else "")
            + f"{len(blocking)} blocking, {len(findings) - len(blocking)} advisory",
            file=sys.stderr,
        )
        if blocking:
            failed = True

    return 1 if args.check and failed else 0


if __name__ == "__main__":
    sys.exit(main())
