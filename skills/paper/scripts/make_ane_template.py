#!/usr/bin/env python3
"""Zero-dependency ANE/PNE reference.docx generator & DOCX post-processor.

Capabilities (using only Python 3 standard library + local `pandoc` for template generation):
  1. `--generate <out.docx>`:
     Starts from Pandoc's built-in `reference.docx` (preserving every Pandoc-required style)
     and patches `word/styles.xml` + `word/document.xml` to create a clean single-column
     ANE/PNE review template (Times New Roman 12pt, 1.5x line spacing, 1-inch margins,
     clean Heading 1-3 hierarchy, three-line table style).
  2. `--postprocess <target.docx> [--line-numbers | --no-line-numbers] [--three-line-tables]`:
     Safely updates a compiled `.docx` in place:
       - Injects or removes `<w:lnNumType w:countBy="1" w:restart="continuous"/>` at the
         strict OOXML schema position inside `<w:sectPr>`.
       - Applies crisp academic three-line table (booktabs) borders to every `<w:tbl>` in
         `word/document.xml` (1.5pt top/bottom rules, 0.75pt header-bottom rule, no vertical rules).

Usage:
  python3 make_ane_template.py --generate <skill_dir>/assets/ane_style_template.docx
  python3 make_ane_template.py --postprocess paper/build/draft_v1.docx --three-line-tables
  python3 make_ane_template.py --postprocess paper/build/draft_submit.docx --three-line-tables --line-numbers
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"

# Strict OOXML child ordering inside <w:sectPr> before which <w:lnNumType> must appear.
SECTPR_AFTER_LNNUM = {
    f"{W}pgNumType",
    f"{W}cols",
    f"{W}formProt",
    f"{W}vAlign",
    f"{W}noEndnote",
    f"{W}titlePg",
    f"{W}textDirection",
    f"{W}bidi",
    f"{W}rtlGutter",
    f"{W}docGrid",
    f"{W}printerSettings",
    f"{W}sectPrChange",
}

# Strict OOXML child ordering inside <w:tcPr> before which <w:tcBorders> must appear.
TCPR_BEFORE_BORDERS = {
    f"{W}cnfStyle",
    f"{W}tcW",
    f"{W}gridSpan",
    f"{W}hMerge",
    f"{W}vMerge",
}


def register_namespaces_from_xml(xml_bytes: bytes) -> None:
    """Registers all XML namespace prefixes present in the source document to prevent ns0 rewriting."""
    head = xml_bytes[:8192].decode("utf-8", errors="ignore")
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', head):
        ET.register_namespace(prefix, uri)
    ET.register_namespace("w", W_NS)


def serialize_xml(root: ET.Element) -> bytes:
    """Serializes an XML element with standard UTF-8 XML declaration."""
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def set_or_create(parent: ET.Element, tag: str) -> ET.Element:
    """Returns existing child with given tag or appends a new one."""
    child = parent.find(tag)
    if child is None:
        child = ET.SubElement(parent, tag)
    return child


def configure_run_font(rpr: ET.Element, font_name: str, half_points: str, color: str | None = None, bold: bool | None = None) -> None:
    """Configures font family, size (in half-points: 24 = 12pt), color, and bold on <w:rPr>."""
    rfonts = set_or_create(rpr, f"{W}rFonts")
    rfonts.set(f"{W}ascii", font_name)
    rfonts.set(f"{W}hAnsi", font_name)
    rfonts.set(f"{W}cs", font_name)
    rfonts.set(f"{W}eastAsia", "Songti SC")
    for theme_attr in ("asciiTheme", "hAnsiTheme", "csTheme", "eastAsiaTheme"):
        rfonts.attrib.pop(f"{W}{theme_attr}", None)

    sz = set_or_create(rpr, f"{W}sz")
    sz.set(f"{W}val", half_points)
    szcs = set_or_create(rpr, f"{W}szCs")
    szcs.set(f"{W}val", half_points)

    if color is not None:
        col = set_or_create(rpr, f"{W}color")
        col.set(f"{W}val", color)
        col.attrib.pop(f"{W}themeColor", None)

    if bold is True:
        set_or_create(rpr, f"{W}b")
    elif bold is False:
        b = rpr.find(f"{W}b")
        if b is not None:
            rpr.remove(b)


def configure_spacing(ppr: ET.Element, line: str, before: str | None = None, after: str | None = None) -> None:
    """Sets paragraph line spacing (360 = 1.5x, 240 = 1.0x) and before/after twips."""
    sp = set_or_create(ppr, f"{W}spacing")
    sp.set(f"{W}line", line)
    sp.set(f"{W}lineRule", "auto")
    if before is not None:
        sp.set(f"{W}before", before)
    if after is not None:
        sp.set(f"{W}after", after)


def build_three_line_tbl_borders() -> ET.Element:
    """Creates strict OOXML <w:tblBorders> for top/bottom 1.5pt rules and no vertical/inner rules."""
    borders = ET.Element(f"{W}tblBorders")
    specs = [
        ("top", "single", "12", "000000"),
        ("left", "none", "0", "auto"),
        ("bottom", "single", "12", "000000"),
        ("right", "none", "0", "auto"),
        ("insideH", "none", "0", "auto"),
        ("insideV", "none", "0", "auto"),
    ]
    for side, val, sz, color in specs:
        el = ET.SubElement(borders, f"{W}{side}")
        el.set(f"{W}val", val)
        if val != "none":
            el.set(f"{W}sz", sz)
            el.set(f"{W}space", "0")
            el.set(f"{W}color", color)
    return borders


def patch_styles_xml(styles_bytes: bytes) -> bytes:
    """Patches Pandoc reference.docx styles.xml for ANE/PNE single-column 1.5-spaced review."""
    register_namespaces_from_xml(styles_bytes)
    root = ET.fromstring(styles_bytes)

    # 1. Update docDefaults (Times New Roman 12pt, 1.5x line spacing)
    doc_defaults = set_or_create(root, f"{W}docDefaults")
    rpr_def = set_or_create(set_or_create(doc_defaults, f"{W}rPrDefault"), f"{W}rPr")
    configure_run_font(rpr_def, "Times New Roman", "24", color="000000")

    ppr_def = set_or_create(set_or_create(doc_defaults, f"{W}pPrDefault"), f"{W}pPr")
    configure_spacing(ppr_def, line="360", before="0", after="120")

    # 2. Update key paragraph & table styles
    heading_specs = {
        "Title": ("32", "000000", True, "240", "120"),
        "Heading1": ("28", "000000", True, "280", "120"),
        "Heading2": ("26", "000000", True, "220", "100"),
        "Heading3": ("24", "000000", True, "180", "80"),
        "Heading4": ("24", "222222", True, "140", "60"),
    }

    for style in root.findall(f"{W}style"):
        sid = style.get(f"{W}styleId", "")
        if sid in {"Normal", "BodyText", "FirstParagraph"}:
            ppr = set_or_create(style, f"{W}pPr")
            configure_spacing(ppr, line="360", before="0", after="120")
            rpr = set_or_create(style, f"{W}rPr")
            configure_run_font(rpr, "Times New Roman", "24", color="000000")
        elif sid == "Compact":
            ppr = set_or_create(style, f"{W}pPr")
            configure_spacing(ppr, line="300", before="0", after="60")
        elif sid in {"TableCaption", "ImageCaption", "Caption"}:
            ppr = set_or_create(style, f"{W}pPr")
            configure_spacing(ppr, line="280", before="100", after="100")
            rpr = set_or_create(style, f"{W}rPr")
            configure_run_font(rpr, "Times New Roman", "21", color="111111")
        elif sid == "Bibliography":
            ppr = set_or_create(style, f"{W}pPr")
            configure_spacing(ppr, line="276", before="0", after="80")
            rpr = set_or_create(style, f"{W}rPr")
            configure_run_font(rpr, "Times New Roman", "22", color="000000")
        elif sid in heading_specs:
            sz, col, bld, bef, aft = heading_specs[sid]
            ppr = set_or_create(style, f"{W}pPr")
            configure_spacing(ppr, line="288", before=bef, after=aft)
            set_or_create(ppr, f"{W}keepNext")
            rpr = set_or_create(style, f"{W}rPr")
            configure_run_font(rpr, "Times New Roman", sz, color=col, bold=bld)
        elif sid == "Table":
            tblpr = set_or_create(style, f"{W}tblPr")
            old = tblpr.find(f"{W}tblBorders")
            if old is not None:
                tblpr.remove(old)
            tblpr.append(build_three_line_tbl_borders())

    return serialize_xml(root)


def apply_margins_and_line_numbers(
    doc_bytes: bytes,
    set_margins: bool = False,
    line_numbers: bool | None = None,
    three_line_tables: bool = False,
) -> bytes:
    """Updates page margins, continuous line numbers, and three-line table borders in document.xml."""
    register_namespaces_from_xml(doc_bytes)
    root = ET.fromstring(doc_bytes)

    body = root.find(f"{W}body")
    if body is None:
        return doc_bytes

    # 1. Section properties (margins + line numbers)
    sect_prs = list(body.findall(f".//{W}sectPr"))
    if not sect_prs:
        sect_prs = [ET.SubElement(body, f"{W}sectPr")]

    for sect_pr in sect_prs:
        if set_margins:
            pgmar = sect_pr.find(f"{W}pgMar")
            if pgmar is None:
                pgmar = ET.SubElement(sect_pr, f"{W}pgMar")
            # 1 inch = 1440 twips on all sides (generous margin for Word comments)
            pgmar.set(f"{W}top", "1440")
            pgmar.set(f"{W}right", "1440")
            pgmar.set(f"{W}bottom", "1440")
            pgmar.set(f"{W}left", "1440")
            pgmar.set(f"{W}header", "720")
            pgmar.set(f"{W}footer", "720")
            pgmar.set(f"{W}gutter", "0")

        if line_numbers is not None:
            existing = sect_pr.find(f"{W}lnNumType")
            if existing is not None:
                sect_pr.remove(existing)
            if line_numbers:
                ln_el = ET.Element(f"{W}lnNumType")
                ln_el.set(f"{W}countBy", "1")
                ln_el.set(f"{W}restart", "continuous")
                # Insert at strict OOXML schema position
                insert_idx = len(sect_pr)
                for idx, child in enumerate(list(sect_pr)):
                    if child.tag in SECTPR_AFTER_LNNUM:
                        insert_idx = idx
                        break
                sect_pr.insert(insert_idx, ln_el)

    # 2. Enforce academic three-line table borders on every table
    if three_line_tables:
        for tbl in body.findall(f".//{W}tbl"):
            tblpr = tbl.find(f"{W}tblPr")
            if tblpr is None:
                tblpr = ET.Element(f"{W}tblPr")
                tbl.insert(0, tblpr)
            old_b = tblpr.find(f"{W}tblBorders")
            if old_b is not None:
                tblpr.remove(old_b)
            tblpr.append(build_three_line_tbl_borders())

            rows = tbl.findall(f"{W}tr")
            for r_idx, tr in enumerate(rows):
                # Repeat header row across page breaks
                if r_idx == 0:
                    trpr = tr.find(f"{W}trPr")
                    if trpr is None:
                        trpr = ET.Element(f"{W}trPr")
                        tr.insert(0, trpr)
                    set_or_create(trpr, f"{W}tblHeader")

                for tc in tr.findall(f"{W}tc"):
                    tcpr = tc.find(f"{W}tcPr")
                    if tcpr is None:
                        tcpr = ET.Element(f"{W}tcPr")
                        tc.insert(0, tcpr)
                    old_tcb = tcpr.find(f"{W}tcBorders")
                    if old_tcb is not None:
                        tcpr.remove(old_tcb)

                    if r_idx == 0:
                        # 0.75pt (sz=6) horizontal rule under the header row
                        tcb = ET.Element(f"{W}tcBorders")
                        bot = ET.SubElement(tcb, f"{W}bottom")
                        bot.set(f"{W}val", "single")
                        bot.set(f"{W}sz", "6")
                        bot.set(f"{W}space", "0")
                        bot.set(f"{W}color", "000000")
                        insert_pos = 0
                        for idx, child in enumerate(list(tcpr)):
                            if child.tag in TCPR_BEFORE_BORDERS:
                                insert_pos = idx + 1
                        tcpr.insert(insert_pos, tcb)

    return serialize_xml(root)


def rewrite_docx(
    src_docx: Path,
    dst_docx: Path,
    patch_styles: bool = False,
    set_margins: bool = False,
    line_numbers: bool | None = None,
    three_line_tables: bool = False,
) -> None:
    """Rewrites a .docx archive safely via a temporary file."""
    dst_docx.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dst_docx.parent, suffix=".docx", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        with zipfile.ZipFile(src_docx, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/styles.xml" and patch_styles:
                    data = patch_styles_xml(data)
                elif item.filename == "word/document.xml":
                    data = apply_margins_and_line_numbers(
                        data,
                        set_margins=set_margins,
                        line_numbers=line_numbers,
                        three_line_tables=three_line_tables,
                    )
                zout.writestr(item, data)
        shutil.move(str(tmp_path), str(dst_docx))
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def cmd_generate(out_path: Path) -> int:
    """Generates ANE/PNE reference.docx from Pandoc's built-in default template."""
    if not shutil.which("pandoc"):
        print("[ERROR] `pandoc` not found. Install on macOS via: brew install pandoc pandoc-crossref", file=sys.stderr)
        return 1

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        base_docx = Path(tmp.name)

    try:
        proc = subprocess.run(
            ["pandoc", "--print-default-data-file", "reference.docx"],
            capture_output=True,
            check=True,
        )
        base_docx.write_bytes(proc.stdout)
        rewrite_docx(
            base_docx,
            out_path,
            patch_styles=True,
            set_margins=True,
            line_numbers=False,
            three_line_tables=False,
        )
    finally:
        base_docx.unlink(missing_ok=True)

    print(f"[OK] Generated ANE/PNE reference template -> {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate ANE/PNE reference.docx or post-process compiled DOCX.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--generate", metavar="OUT_DOCX", help="Generate ANE/PNE reference.docx at OUT_DOCX.")
    group.add_argument("--postprocess", metavar="TARGET_DOCX", help="Post-process a compiled DOCX in place.")

    ln_group = parser.add_mutually_exclusive_group()
    ln_group.add_argument("--line-numbers", dest="line_numbers", action="store_true", default=None, help="Enable continuous line numbers.")
    ln_group.add_argument("--no-line-numbers", dest="line_numbers", action="store_false", help="Disable line numbers.")

    parser.add_argument(
        "--three-line-tables",
        action="store_true",
        help="Apply academic three-line (booktabs) borders to all tables in document.xml.",
    )
    args = parser.parse_args()

    if args.generate:
        return cmd_generate(Path(args.generate))

    target = Path(args.postprocess)
    if not target.is_file():
        print(f"[ERROR] Target DOCX not found: {target}", file=sys.stderr)
        return 1

    rewrite_docx(
        target,
        target,
        patch_styles=False,
        set_margins=False,
        line_numbers=args.line_numbers,
        three_line_tables=args.three_line_tables,
    )
    ln_state = "unchanged" if args.line_numbers is None else ("ON" if args.line_numbers else "OFF")
    print(f"[OK] Post-processed {target} (three_line_tables={args.three_line_tables}, line_numbers={ln_state})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
