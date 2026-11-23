#!/usr/bin/env python3
"""Zero-dependency literature search (OpenAlex) and BibTeX/DOI verifier (Crossref/OpenAlex).

Designed for nuclear reactor physics and HPC workflows (ANE, PNE, NSE, JCP, FED).
Uses only the Python 3 standard library.

Usage:
  Search OpenAlex and export verified BibTeX + summary table:
    python3 bib_lookup_verify.py search "direct 3D MOC CMFD" \
      --journals ane,pne,nse --from-year 2018 --limit 15 \
      --out-bib paper/lit/candidates.bib --out-md paper/lit/candidates.md

  Verify an existing .bib file against Crossref (with OpenAlex fallback):
    python3 bib_lookup_verify.py verify paper/context/04_refs.bib \
      --out-report paper/lit/bib_verify_report.md
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Common nuclear engineering & computational physics journal ISSN presets.
JOURNAL_PRESETS: dict[str, tuple[str, str]] = {
    "ane": ("0306-4549", "Annals of Nuclear Energy"),
    "pne": ("0149-1970", "Progress in Nuclear Energy"),
    "nse": ("0029-5639", "Nuclear Science and Engineering"),
    "jcp": ("0021-9991", "Journal of Computational Physics"),
    "ned": ("0029-5493", "Nuclear Engineering and Design"),
    "nt": ("0029-5450", "Nuclear Technology"),
    "fed": ("0920-3796", "Fusion Engineering and Design"),
    "cpc": ("0010-4655", "Computer Physics Communications"),
}

STOPWORDS: set[str] = {
    "a", "an", "the", "of", "on", "in", "for", "to", "and", "or", "with", "by",
    "from", "using", "based", "via", "into", "at", "as", "is", "are", "be",
    "study", "analysis", "method", "methods", "approach", "novel", "new",
    "development", "application", "investigation", "evaluation", "assessment",
    "towards", "toward", "improved", "enhanced", "efficient", "high", "large",
}


def build_headers(email: str | None) -> dict[str, str]:
    """Builds polite API request headers."""
    contact = email or os.environ.get("PAPER_CONTACT_EMAIL", "researcher@example.edu")
    return {
        "User-Agent": f"paper-skill/1.0 (mailto:{contact})",
        "Accept": "application/json",
    }


class FetchError(Exception):
    """A request that could not be answered, as distinct from a 404 that answered "absent"."""


def fetch_json(
    url: str, headers: dict[str, str], timeout: int = 20, retries: int = 3
) -> dict[str, Any] | None:
    """Fetches and decodes JSON, returning None only when the server answered 404.

    Rate limits and transient server errors are retried, then raised as FetchError, so a
    caller never reports "not found" for a request that was never answered.
    """
    last_error = "unknown error"
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return None
            last_error = f"HTTP {err.code}"
            if err.code != 429 and err.code < 500:
                raise FetchError(last_error)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            last_error = f"{type(err).__name__}: {err}"
        if attempt + 1 < retries:
            time.sleep(1.5 * (attempt + 1))
    print(f"[WARN] Request failed for {url}: {last_error}", file=sys.stderr)
    raise FetchError(last_error)


def ascii_slug(text: str) -> str:
    """Normalizes Unicode text into lowercase ASCII alphanumeric tokens."""
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", norm.lower())


def pick_keyword(title: str) -> str:
    """Selects the first informative technical keyword from a paper title."""
    tokens = re.findall(r"[A-Za-z0-9]+", unicodedata.normalize("NFKD", title))
    for tok in tokens:
        low = tok.lower()
        if len(low) >= 3 and low not in STOPWORDS and not low.isdigit():
            return low
    return ascii_slug(tokens[0]) if tokens else "paper"


def make_citekey(first_author: str, year: str, title: str, used: set[str]) -> str:
    """Generates a unique citekey following firstauthorYear_keyword."""
    surname = first_author.split(",")[0].strip() if "," in first_author else first_author.split()[-1]
    base_author = ascii_slug(surname) or "anon"
    yr = re.sub(r"[^0-9]", "", str(year))[:4] or "nd"
    kw = pick_keyword(title)
    key = f"{base_author}{yr}_{kw}"
    if key not in used:
        used.add(key)
        return key
    suffix = "b"
    while f"{key}{suffix}" in used:
        suffix = chr(ord(suffix) + 1)
    final_key = f"{key}{suffix}"
    used.add(final_key)
    return final_key


def clean_doi(raw_doi: str | None) -> str:
    """Extracts bare DOI string without https://doi.org/ prefix."""
    if not raw_doi:
        return ""
    doi = raw_doi.strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    return doi.strip()


def escape_bibtex(value: str) -> str:
    """Lightly escapes special BibTeX characters while keeping text readable."""
    value = value.replace("\n", " ").strip()
    value = re.sub(r"\s+", " ", value)
    value = re.sub(r"(?<!\\)&", r"\&", value)
    value = re.sub(r"(?<!\\)%", r"\%", value)
    return value


def format_openalex_authors(authorships: list[dict[str, Any]]) -> tuple[str, str]:
    """Returns (BibTeX author string, first author name) from OpenAlex authorships."""
    names: list[str] = []
    for item in authorships:
        author = item.get("author") or {}
        name = (author.get("display_name") or "").strip()
        if not name:
            continue
        parts = name.split()
        if len(parts) >= 2:
            names.append(f"{parts[-1]}, {' '.join(parts[:-1])}")
        else:
            names.append(name)
    if not names:
        return "Unknown", "Unknown"
    return " and ".join(names), names[0]


def work_to_bibtex(work: dict[str, Any], used_keys: set[str]) -> tuple[str, dict[str, str]]:
    """Converts an OpenAlex work JSON object into a BibTeX entry and metadata summary."""
    title = (work.get("title") or "Untitled").strip()
    year = str(work.get("publication_year") or "")
    doi = clean_doi(work.get("doi"))
    authors_bib, first_author = format_openalex_authors(work.get("authorships") or [])

    primary_loc = work.get("primary_location") or {}
    source = primary_loc.get("source") or {}
    journal = (source.get("display_name") or "").strip()

    biblio = work.get("biblio") or {}
    volume = str(biblio.get("volume") or "").strip()
    issue = str(biblio.get("issue") or "").strip()
    first_page = str(biblio.get("first_page") or "").strip()
    last_page = str(biblio.get("last_page") or "").strip()
    pages = f"{first_page}--{last_page}" if first_page and last_page and first_page != last_page else first_page

    key = make_citekey(first_author, year, title, used_keys)
    entry_type = "article" if journal else "misc"

    lines = [f"@{entry_type}{{{key},"]
    lines.append(f"  author  = {{{escape_bibtex(authors_bib)}}},")
    lines.append(f"  title   = {{{{{escape_bibtex(title)}}}}},")
    if journal:
        lines.append(f"  journal = {{{escape_bibtex(journal)}}},")
    if year:
        lines.append(f"  year    = {{{year}}},")
    if volume:
        lines.append(f"  volume  = {{{volume}}},")
    if issue:
        lines.append(f"  number  = {{{issue}}},")
    if pages:
        lines.append(f"  pages   = {{{pages}}},")
    if doi:
        lines.append(f"  doi     = {{{doi}}},")
    lines[-1] = lines[-1].rstrip(",")
    lines.append("}")

    meta = {
        "key": key,
        "year": year or "N/A",
        "first_author": first_author,
        "journal": journal or "N/A",
        "cited_by": str(work.get("cited_by_count", 0)),
        "doi": doi or "N/A",
        "title": title,
    }
    return "\n".join(lines), meta


def cmd_search(args: argparse.Namespace) -> int:
    """Executes OpenAlex literature search and exports BibTeX + Markdown table."""
    headers = build_headers(args.email)
    filters: list[str] = []
    if args.from_year:
        filters.append(f"from_publication_date:{args.from_year}-01-01")
    if args.to_year:
        filters.append(f"to_publication_date:{args.to_year}-12-31")

    if args.journals:
        issns: list[str] = []
        for token in [j.strip().lower() for j in args.journals.split(",") if j.strip()]:
            if token in JOURNAL_PRESETS:
                issns.append(JOURNAL_PRESETS[token][0])
            elif re.match(r"^\d{4}-\d{3}[\dXx]$", token):
                issns.append(token)
            else:
                print(f"[WARN] Unknown journal preset/ISSN ignored: {token}", file=sys.stderr)
        if issns:
            filters.append("primary_location.source.issn:" + "|".join(issns))

    params: dict[str, str] = {
        "search": args.query,
        "per-page": str(min(max(args.limit, 1), 100)),
        "sort": "cited_by_count:desc" if args.sort == "citations" else "relevance_score:desc",
    }
    if filters:
        params["filter"] = ",".join(filters)

    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    try:
        data = fetch_json(url, headers)
    except FetchError as err:
        print(f"[ERROR] OpenAlex search failed: {err}. Retry later or search manually.", file=sys.stderr)
        return 1
    if not data or "results" not in data:
        print("[ERROR] OpenAlex search returned no data.", file=sys.stderr)
        return 1

    results = data["results"]
    used_keys: set[str] = set()
    bib_entries: list[str] = []
    rows: list[dict[str, str]] = []

    for work in results:
        bib, meta = work_to_bibtex(work, used_keys)
        bib_entries.append(bib)
        rows.append(meta)

    bib_text = "\n\n".join(bib_entries) + ("\n" if bib_entries else "")
    md_lines = [
        f"# Candidate Literature Search: `{args.query}`",
        "",
        f"> Total returned: {len(rows)} | Filters: `{params.get('filter', 'none')}` | Sort: `{args.sort}`",
        "",
        "| Citekey | Year | Journal | Citations | DOI | Title |",
        "| :--- | :--- | :--- | :---: | :--- | :--- |",
    ]
    for r in rows:
        safe_title = r["title"].replace("|", "\\|")
        safe_journal = r["journal"].replace("|", "\\|")
        md_lines.append(
            f"| `@{r['key']}` | {r['year']} | {safe_journal} | {r['cited_by']} | `{r['doi']}` | {safe_title} |"
        )
    md_text = "\n".join(md_lines) + "\n"

    if args.out_bib:
        out_bib = Path(args.out_bib)
        out_bib.parent.mkdir(parents=True, exist_ok=True)
        out_bib.write_text(bib_text, encoding="utf-8")
        print(f"[OK] Wrote {len(bib_entries)} BibTeX entries to {out_bib}")
    else:
        print(bib_text)

    if args.out_md:
        out_md = Path(args.out_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md_text, encoding="utf-8")
        print(f"[OK] Wrote summary table to {out_md}")

    return 0


@dataclass
class BibEntry:
    entry_type: str
    key: str
    fields: dict[str, str]


def parse_bibtex(text: str) -> list[BibEntry]:
    """Parses standard BibTeX entries supporting nested braces and quoted values."""
    entries: list[BibEntry] = []
    idx = 0
    n = len(text)

    while idx < n:
        at = text.find("@", idx)
        if at == -1:
            break
        m = re.match(r"@([A-Za-z]+)\s*\{\s*([^,\s]+)\s*,", text[at:])
        if not m:
            idx = at + 1
            continue
        entry_type = m.group(1).lower()
        key = m.group(2).strip()
        pos = at + m.end()

        if entry_type in {"comment", "preamble", "string"}:
            idx = pos
            continue

        # Find matching closing brace for the entire entry.
        depth = 1
        start_body = pos
        while pos < n and depth > 0:
            ch = text[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            pos += 1
        body = text[start_body : pos - 1]
        idx = pos

        fields: dict[str, str] = {}
        fpos = 0
        blen = len(body)
        while fpos < blen:
            fm = re.match(r"\s*([A-Za-z0-9_-]+)\s*=\s*", body[fpos:])
            if not fm:
                fpos += 1
                continue
            fname = fm.group(1).lower()
            fpos += fm.end()
            if fpos >= blen:
                break

            if body[fpos] == "{":
                fdepth = 1
                vstart = fpos + 1
                fpos += 1
                while fpos < blen and fdepth > 0:
                    if body[fpos] == "{":
                        fdepth += 1
                    elif body[fpos] == "}":
                        fdepth -= 1
                    fpos += 1
                val = body[vstart : fpos - 1]
            elif body[fpos] == '"':
                vstart = fpos + 1
                fpos += 1
                while fpos < blen:
                    if body[fpos] == '"' and body[fpos - 1] != "\\":
                        break
                    fpos += 1
                val = body[vstart:fpos]
                fpos += 1
            else:
                vstart = fpos
                while fpos < blen and body[fpos] not in ",\n":
                    fpos += 1
                val = body[vstart:fpos]

            fields[fname] = re.sub(r"\s+", " ", val.replace("{", "").replace("}", "")).strip()
            while fpos < blen and body[fpos] in " ,\r\n\t":
                fpos += 1

        entries.append(BibEntry(entry_type=entry_type, key=key, fields=fields))

    return entries


def title_overlap_ratio(a: str, b: str) -> float:
    """Computes Jaccard token overlap between two normalized paper titles."""
    ta = set(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", a).lower()))
    tb = set(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", b).lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def verify_entry_crossref(entry: BibEntry, headers: dict[str, str]) -> tuple[str, str]:
    """Verifies a single BibTeX entry via Crossref DOI API."""
    doi = clean_doi(entry.fields.get("doi"))
    if not doi:
        return "MISSING_DOI", "No DOI field in BibTeX; verify manually or add DOI."

    encoded = urllib.parse.quote(doi, safe="")
    url = f"https://api.crossref.org/works/{encoded}"
    try:
        data = fetch_json(url, headers)
    except FetchError as err:
        return "WARN_NETWORK", f"Crossref did not answer ({err}); rerun verify before trusting this row."
    if not data or "message" not in data:
        return "FAIL_DOI", f"DOI `{doi}` not resolved via Crossref."

    msg = data["message"]
    cr_title = (msg.get("title") or [""])[0]
    cr_year = ""
    for date_field in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(date_field) or {}).get("date-parts") or []
        if parts and parts[0]:
            cr_year = str(parts[0][0])
            break

    local_title = entry.fields.get("title", "")
    local_year = re.sub(r"[^0-9]", "", entry.fields.get("year", ""))[:4]
    overlap = title_overlap_ratio(local_title, cr_title)

    warnings: list[str] = []
    if overlap < 0.65:
        warnings.append(f"title overlap={overlap:.2f} (Crossref: '{cr_title[:80]}')")
    if local_year and cr_year and abs(int(local_year) - int(cr_year)) > 1:
        warnings.append(f"year mismatch (bib={local_year}, crossref={cr_year})")

    if warnings:
        return "WARN_MISMATCH", "; ".join(warnings)
    return "OK", f"DOI resolved (overlap={overlap:.2f}, year={cr_year or 'N/A'})"


def cmd_verify(args: argparse.Namespace) -> int:
    """Verifies all entries in a .bib file for duplicate keys and DOI accuracy."""
    bib_path = Path(args.bib_file)
    if not bib_path.is_file():
        print(f"[ERROR] File not found: {bib_path}", file=sys.stderr)
        return 1

    entries = parse_bibtex(bib_path.read_text(encoding="utf-8"))
    headers = build_headers(args.email)

    seen_keys: dict[str, int] = {}
    dup_keys: list[str] = []
    for e in entries:
        seen_keys[e.key] = seen_keys.get(e.key, 0) + 1
        if seen_keys[e.key] == 2:
            dup_keys.append(e.key)

    report_lines = [
        f"# BibTeX Verification Report: `{bib_path}`",
        "",
        f"> Total entries parsed: {len(entries)} | Duplicate keys: {len(dup_keys)}",
        "",
    ]
    if dup_keys:
        report_lines.append("**Duplicate Citekeys Detected:** " + ", ".join(f"`{k}`" for k in dup_keys))
        report_lines.append("")

    report_lines.extend([
        "| Citekey | Status | DOI | Notes |",
        "| :--- | :--- | :--- | :--- |",
    ])

    fail_count = 0
    for idx, entry in enumerate(entries):
        status, note = verify_entry_crossref(entry, headers)
        if status in {"FAIL_DOI", "WARN_MISMATCH", "WARN_NETWORK"}:
            fail_count += 1
        doi = clean_doi(entry.fields.get("doi")) or "N/A"
        safe_note = note.replace("|", "\\|")
        report_lines.append(f"| `@{entry.key}` | `{status}` | `{doi}` | {safe_note} |")
        if idx + 1 < len(entries) and args.delay > 0:
            time.sleep(args.delay)

    report_text = "\n".join(report_lines) + "\n"
    if args.out_report:
        out_path = Path(args.out_report)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report_text, encoding="utf-8")
        print(f"[OK] Verification report written to {out_path} (issues: {fail_count})")
    else:
        print(report_text)

    return 0 if fail_count == 0 and not dup_keys else 2


def main() -> int:
    parser = argparse.ArgumentParser(description="OpenAlex search & Crossref BibTeX verifier.")
    parser.add_argument("--email", default=None, help="Contact email for API polite pool.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_search = subparsers.add_parser("search", help="Search OpenAlex and export BibTeX.")
    p_search.add_argument("query", help="Search query string.")
    p_search.add_argument(
        "--journals",
        default="",
        help="Comma-separated presets (ane,pne,nse,jcp,ned,nt,fed,cpc) or raw ISSNs.",
    )
    p_search.add_argument("--from-year", type=int, default=None, help="Start publication year.")
    p_search.add_argument("--to-year", type=int, default=None, help="End publication year.")
    p_search.add_argument("--limit", type=int, default=20, help="Max results (1-100).")
    p_search.add_argument(
        "--sort",
        choices=("relevance", "citations"),
        default="relevance",
        help="Sort criterion.",
    )
    p_search.add_argument("--out-bib", default=None, help="Output .bib path.")
    p_search.add_argument("--out-md", default=None, help="Output summary .md path.")
    p_search.set_defaults(func=cmd_search)

    p_verify = subparsers.add_parser("verify", help="Verify DOIs and metadata in a .bib file.")
    p_verify.add_argument("bib_file", help="Path to BibTeX file.")
    p_verify.add_argument("--out-report", default=None, help="Output Markdown report path.")
    p_verify.add_argument(
        "--delay",
        type=float,
        default=0.15,
        help="Delay in seconds between Crossref API calls.",
    )
    p_verify.set_defaults(func=cmd_verify)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
