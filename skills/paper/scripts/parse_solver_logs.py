#!/usr/bin/env python3
"""Zero-dependency parser for CORE-MOC (OpenMOC-derived), OpenMC logs, CSVs, and figures.

Scans specified files or directories in a reactor physics repository, extracts verified
problem-scale, accuracy, timing-breakdown, throughput, memory, and parallel core-count
metrics, derives Total core-time (core·s / core·h) when not explicitly logged, and
writes a provenance-anchored summary to Markdown (and optional JSON).

Uses only the Python 3 standard library.

Usage:
  python3 parse_solver_logs.py logs results benchmarks \
    --core-type physical \
    --out-md paper/context/_parsed_logs.md \
    --out-json paper/context/_parsed_logs.json
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

LOG_EXTENSIONS: set[str] = {".log", ".out", ".txt", ".stdout", ".err"}
CSV_EXTENSIONS: set[str] = {".csv", ".tsv"}
FIG_EXTENSIONS: set[str] = {".png", ".pdf", ".svg", ".eps", ".jpg", ".jpeg"}
IGNORE_DIRS: set[str] = {".git", "__pycache__", "build", "CMakeFiles", ".venv", "venv", "node_modules"}


def parse_number(raw: str) -> float | None:
    """Parses a float or comma-formatted integer string."""
    cleaned = raw.replace(",", "").replace("_", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_int(raw: str) -> int | None:
    """Parses a comma-formatted integer string."""
    val = parse_number(raw)
    return int(round(val)) if val is not None else None


def to_seconds(value: float, unit: str | None) -> float:
    """Converts common time units into seconds."""
    u = (unit or "s").strip().lower()
    if u in {"ms", "msec", "millisecond", "milliseconds"}:
        return value / 1000.0
    if u in {"m", "min", "mins", "minute", "minutes"}:
        return value * 60.0
    if u in {"h", "hr", "hrs", "hour", "hours"}:
        return value * 3600.0
    return value


def to_gb(value: float, unit: str | None) -> float:
    """Converts common memory units into GB (binary GiB treated consistently as 1024-based)."""
    u = (unit or "gb").strip().lower()
    if u in {"b", "bytes"}:
        return value / (1024.0 ** 3)
    if u in {"kb", "kib", "kbytes"}:
        return value / (1024.0 ** 2)
    if u in {"mb", "mib", "mbytes"}:
        return value / 1024.0
    if u in {"tb", "tib"}:
        return value * 1024.0
    return value


@dataclass
class ParsedLog:
    file: str
    solver_type: str = "Unknown"
    # Parallel config
    mpi_ranks: int | None = None
    omp_threads: int | None = None
    total_cores: int | None = None
    core_type: str = "Not Reported"
    # Problem scale (MOC / MC)
    fsr_count: int | None = None
    tracks_2d: int | None = None
    tracks_3d: int | None = None
    track_segments: int | None = None
    energy_groups: int | None = None
    batches_total: int | None = None
    batches_inactive: int | None = None
    particles_per_batch: int | None = None
    # Accuracy & Convergence
    keff: float | None = None
    keff_unc: float | None = None
    outer_iterations: int | None = None
    shannon_entropy_logged: bool = False
    # Timing (seconds)
    total_wall_s: float | None = None
    total_core_s: float | None = None
    core_time_source: str = "N/A"
    ray_tracing_s: float | None = None
    transport_sweep_s: float | None = None
    cmfd_solve_s: float | None = None
    init_time_s: float | None = None
    inactive_time_s: float | None = None
    active_time_s: float | None = None
    tally_time_s: float | None = None
    # Throughput & Memory
    tracks_per_s: float | None = None
    segments_per_s: float | None = None
    segments_per_s_source: str = "N/A"
    particles_per_s: float | None = None
    peak_mem_gb: float | None = None
    # Provenance snippets
    matched_lines: list[str] = field(default_factory=list)


def match_first(
    text: str,
    patterns: list[str],
    matched_lines: list[str],
    label: str,
) -> re.Match[str] | None:
    """Returns the last (most final) regex match across patterns and records provenance."""
    best: re.Match[str] | None = None
    for pat in patterns:
        matches = list(re.finditer(pat, text, flags=re.IGNORECASE | re.MULTILINE))
        if matches:
            best = matches[-1]
            break
    if best is not None:
        line_start = text.rfind("\n", 0, best.start()) + 1
        line_end = text.find("\n", best.end())
        if line_end == -1:
            line_end = len(text)
        snippet = text[line_start:line_end].strip()
        if len(snippet) > 140:
            snippet = snippet[:137] + "..."
        matched_lines.append(f"{label}: `{snippet}`")
    return best


def detect_solver(text: str) -> str:
    """Infers whether a log comes from OpenMC, CORE-MOC/OpenMOC, or generic solver."""
    low = text.lower()
    is_openmc = "openmc" in low or "combined k-effective" in low or "calculation rate (active)" in low
    is_moc = any(
        kw in low
        for kw in ("core-moc", "openmoc", "flat source region", "fsr", "cmfd", "track segments", "3d tracks")
    )
    if is_openmc and is_moc:
        return "MC-MOC Coupled"
    if is_openmc:
        return "OpenMC"
    if is_moc:
        return "CORE-MOC / MOC"
    return "Generic Solver"


def parse_single_log(path: Path, default_core_type: str, cli_cores: int | None) -> ParsedLog | None:
    """Parses a single log file and returns ParsedLog if any relevant metric is found."""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError as err:
        print(f"[WARN] Could not read {path}: {err}", file=sys.stderr)
        return None

    # Ignore huge files that are clearly raw data dumps (>50 MB).
    if len(raw) > 50 * 1024 * 1024:
        print(f"[WARN] Skipping oversized file (>50 MB): {path}", file=sys.stderr)
        return None

    rec = ParsedLog(file=str(path), solver_type=detect_solver(raw), core_type=default_core_type)

    # --- Parallel configuration ---
    m = match_first(
        raw,
        [
            r"(?:mpi\s+(?:processes|procs?|ranks?)|num(?:ber)?\s+of\s+mpi\s+(?:ranks?|procs?|processes))\s*[:=]\s*(\d+)",
            r"running\s+with\s+(\d+)\s+mpi\s+(?:ranks?|procs?|processes)",
        ],
        rec.matched_lines,
        "mpi_ranks",
    )
    if m:
        rec.mpi_ranks = int(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:openmp\s+threads?|omp[_\s]+num[_\s]+threads|num(?:ber)?\s+of\s+(?:openmp\s+)?threads)\s*[:=]\s*(\d+)",
            r"(\d+)\s+openmp\s+threads?",
        ],
        rec.matched_lines,
        "omp_threads",
    )
    if m:
        rec.omp_threads = int(m.group(1))

    if cli_cores is not None:
        rec.total_cores = cli_cores
    elif rec.mpi_ranks is not None and rec.omp_threads is not None:
        rec.total_cores = rec.mpi_ranks * rec.omp_threads
    elif rec.mpi_ranks is not None:
        rec.total_cores = rec.mpi_ranks
    elif rec.omp_threads is not None:
        rec.total_cores = rec.omp_threads

    # --- MOC & MC Problem Scale ---
    m = match_first(
        raw,
        [
            r"(?:total\s+)?(?:number\s+of\s+)?(?:flat\s+source\s+regions?|fsrs?)(?:\s+count)?\s*[:=]\s*([0-9,]+)",
        ],
        rec.matched_lines,
        "fsr_count",
    )
    if m:
        rec.fsr_count = parse_int(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:total\s+)?(?:number\s+of\s+)?2d\s+tracks?\s*[:=]\s*([0-9,]+)",
        ],
        rec.matched_lines,
        "tracks_2d",
    )
    if m:
        rec.tracks_2d = parse_int(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:total\s+)?(?:number\s+of\s+)?3d\s+tracks?\s*[:=]\s*([0-9,]+)",
            r"(?:total\s+)?number\s+of\s+tracks?\s*[:=]\s*([0-9,]+)",
        ],
        rec.matched_lines,
        "tracks_3d",
    )
    if m:
        rec.tracks_3d = parse_int(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:total\s+)?(?:number\s+of\s+)?(?:3d\s+)?(?:track\s+)?segments?\s*[:=]\s*([0-9,]+)",
        ],
        rec.matched_lines,
        "track_segments",
    )
    if m:
        rec.track_segments = parse_int(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:number\s+of\s+)?energy\s+groups?\s*[:=]\s*(\d+)",
        ],
        rec.matched_lines,
        "energy_groups",
    )
    if m:
        rec.energy_groups = int(m.group(1))

    m = match_first(
        raw,
        [r"(?:total\s+)?batches\s*[:=]\s*([0-9,]+)"],
        rec.matched_lines,
        "batches_total",
    )
    if m:
        rec.batches_total = parse_int(m.group(1))

    m = match_first(
        raw,
        [r"inactive(?:\s+batches)?\s*[:=]\s*([0-9,]+)"],
        rec.matched_lines,
        "batches_inactive",
    )
    if m:
        rec.batches_inactive = parse_int(m.group(1))

    m = match_first(
        raw,
        [r"particles(?:\s+per\s+batch|\s*/\s*batch)?\s*[:=]\s*([0-9,]+)"],
        rec.matched_lines,
        "particles_per_batch",
    )
    if m:
        rec.particles_per_batch = parse_int(m.group(1))

    # --- Accuracy & Convergence ---
    m = match_first(
        raw,
        [
            r"combined\s+k-?effective\s*[:=]\s*([0-9.]+)\s*(?:\+/-|±)\s*([0-9.]+)",
            r"(?:final\s+)?k[_-]?eff(?:ective)?\s*[:=]\s*([0-9.]+)(?:\s*(?:\+/-|±)\s*([0-9.]+))?",
        ],
        rec.matched_lines,
        "keff",
    )
    if m:
        rec.keff = parse_number(m.group(1))
        if m.lastindex and m.lastindex >= 2 and m.group(2):
            rec.keff_unc = parse_number(m.group(2))

    m = match_first(
        raw,
        [
            r"(?:total\s+|outer\s+|source\s+|eigenvalue\s+)?iterations?\s*(?:to\s+converge)?\s*[:=]\s*(\d+)",
            r"converged\s+in\s+(\d+)\s+(?:outer\s+)?iterations?",
        ],
        rec.matched_lines,
        "outer_iterations",
    )
    if m:
        rec.outer_iterations = int(m.group(1))

    if re.search(r"shannon\s+entropy", raw, flags=re.IGNORECASE):
        rec.shannon_entropy_logged = True

    # --- Timing Breakdown ---
    time_unit_pat = r"(ms|msec|s|sec|seconds|min|mins|minutes|h|hr|hrs|hours)?"

    m = match_first(
        raw,
        [
            rf"total\s+time\s+in\s+simulation\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
            rf"(?:total\s+(?:wall(?:-clock)?\s+)?(?:run)?time|elapsed\s+time)\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
        ],
        rec.matched_lines,
        "total_wall_s",
    )
    if m:
        val = parse_number(m.group(1))
        if val is not None:
            rec.total_wall_s = to_seconds(val, m.group(2))

    m = match_first(
        raw,
        [
            r"(?:total\s+)?core[- ]?time\s*[:=]\s*([0-9.eE+-]+)\s*(core[·*\s-]*h|core[·*\s-]*s|h|hr|hours|s|sec|seconds)?",
        ],
        rec.matched_lines,
        "total_core_s",
    )
    if m:
        val = parse_number(m.group(1))
        unit = (m.group(2) or "s").lower()
        if val is not None:
            rec.total_core_s = val * 3600.0 if "h" in unit else val
            rec.core_time_source = "logged"

    m = match_first(
        raw,
        [
            rf"(?:ray[- ]?tracing|track[- ]?gen(?:eration)?|segmentation)\s+time\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
            rf"time\s+(?:in|for)\s+(?:ray[- ]?tracing|track[- ]?gen(?:eration)?)\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
        ],
        rec.matched_lines,
        "ray_tracing_s",
    )
    if m:
        val = parse_number(m.group(1))
        if val is not None:
            rec.ray_tracing_s = to_seconds(val, m.group(2))

    m = match_first(
        raw,
        [
            rf"(?:transport(?:\s+sweep)?|moc\s+sweep|sweeping|fixed\s+source\s+iteration)\s+time\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
            rf"time\s+(?:in|for)\s+transport(?:\s+sweep)?\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
        ],
        rec.matched_lines,
        "transport_sweep_s",
    )
    if m:
        val = parse_number(m.group(1))
        if val is not None:
            rec.transport_sweep_s = to_seconds(val, m.group(2))

    m = match_first(
        raw,
        [
            rf"cmfd(?:\s+solve(?:r)?)?\s+time\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
            rf"time\s+(?:in|for)\s+cmfd(?:\s+solve)?\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}",
        ],
        rec.matched_lines,
        "cmfd_solve_s",
    )
    if m:
        val = parse_number(m.group(1))
        if val is not None:
            rec.cmfd_solve_s = to_seconds(val, m.group(2))

    # OpenMC phase timers
    for attr, pat in [
        ("init_time_s", rf"total\s+time\s+for\s+initialization\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}"),
        ("inactive_time_s", rf"total\s+time\s+in\s+inactive\s+batches\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}"),
        ("active_time_s", rf"total\s+time\s+in\s+active\s+batches\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}"),
        ("tally_time_s", rf"total\s+time\s+accumulating\s+tallies\s*[:=]\s*([0-9.eE+-]+)\s*{time_unit_pat}"),
    ]:
        m = match_first(raw, [pat], rec.matched_lines, attr)
        if m:
            val = parse_number(m.group(1))
            if val is not None:
                setattr(rec, attr, to_seconds(val, m.group(2)))

    # --- Throughput & Memory ---
    m = match_first(
        raw,
        [
            r"(?:ray[- ]?tracing|track)\s+(?:throughput|rate)\s*[:=]\s*([0-9.eE+-]+)",
            r"([0-9.eE+-]+)\s*tracks?\s*/\s*s(?:ec)?",
        ],
        rec.matched_lines,
        "tracks_per_s",
    )
    if m:
        rec.tracks_per_s = parse_number(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:segment|sweep)\s+(?:throughput|rate)\s*[:=]\s*([0-9.eE+-]+)",
            r"([0-9.eE+-]+)\s*(?:track\s+)?segments?\s*/\s*s(?:ec)?",
        ],
        rec.matched_lines,
        "segments_per_s",
    )
    if m:
        rec.segments_per_s = parse_number(m.group(1))
        rec.segments_per_s_source = "logged"

    m = match_first(
        raw,
        [
            r"(?:calculation|simulation)\s+rate\s*\(active\)\s*[:=]\s*([0-9.eE+-]+)\s*(?:particles/s(?:econd)?)?",
            r"([0-9.eE+-]+)\s*particles\s*/\s*s(?:ec(?:ond)?)?",
        ],
        rec.matched_lines,
        "particles_per_s",
    )
    if m:
        rec.particles_per_s = parse_number(m.group(1))

    m = match_first(
        raw,
        [
            r"(?:peak\s+(?:rss|memory)|max(?:imum)?\s+(?:rss|resident\s+set\s+size|memory))\s*[:=]\s*([0-9.eE+-]+)\s*(b|bytes|kb|kib|kbytes|mb|mib|mbytes|gb|gib|tb|tib)?",
        ],
        rec.matched_lines,
        "peak_mem_gb",
    )
    if m:
        val = parse_number(m.group(1))
        if val is not None:
            rec.peak_mem_gb = to_gb(val, m.group(2))

    # --- Derived metrics ---
    if rec.total_core_s is None and rec.total_wall_s is not None and rec.total_cores is not None:
        rec.total_core_s = rec.total_wall_s * rec.total_cores
        rec.core_time_source = f"derived: T_wall x {rec.total_cores} cores"

    if (
        rec.segments_per_s is None
        and rec.track_segments is not None
        and rec.ray_tracing_s is not None
        and rec.ray_tracing_s > 0
    ):
        rec.segments_per_s = rec.track_segments / rec.ray_tracing_s
        rec.segments_per_s_source = "derived: segments / ray_tracing_s"

    # Skip log files that had zero recognized metrics.
    if not rec.matched_lines:
        return None
    return rec


def summarize_csv(path: Path) -> dict[str, Any]:
    """Inspects a CSV/TSV file header and row count without dumping huge data."""
    delim = "\t" if path.suffix.lower() == ".tsv" else ","
    try:
        with path.open("r", encoding="utf-8", errors="replace", newline="") as fh:
            reader = csv.reader(fh, delimiter=delim)
            header = next(reader, [])
            row_count = sum(1 for _ in reader)
        return {"file": str(path), "columns": header, "rows": row_count}
    except OSError as err:
        return {"file": str(path), "columns": [f"ERROR: {err}"], "rows": 0}


def collect_files(inputs: list[str]) -> tuple[list[Path], list[Path], list[Path]]:
    """Collects log files, CSV files, and figure assets from given paths."""
    logs: list[Path] = []
    csvs: list[Path] = []
    figs: list[Path] = []

    for item in inputs:
        p = Path(item)
        if not p.exists():
            continue
        if p.is_file():
            ext = p.suffix.lower()
            if ext in CSV_EXTENSIONS:
                csvs.append(p)
            elif ext in FIG_EXTENSIONS:
                figs.append(p)
            else:
                logs.append(p)
            continue

        for root, dirs, files in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS and not d.startswith("."))
            for fname in sorted(files):
                fpath = Path(root) / fname
                ext = fpath.suffix.lower()
                if ext in LOG_EXTENSIONS:
                    logs.append(fpath)
                elif ext in CSV_EXTENSIONS:
                    csvs.append(fpath)
                elif ext in FIG_EXTENSIONS:
                    figs.append(fpath)

    return logs, csvs, figs


def fmt_int(val: int | None) -> str:
    return f"{val:,}" if val is not None else "N/A"


def fmt_time_pct(part: float | None, total: float | None) -> str:
    if part is None:
        return "N/A"
    if total and total > 0:
        return f"{part:.2f} s ({100.0 * part / total:.1f}%)"
    return f"{part:.2f} s"


def fmt_core_time(rec: ParsedLog) -> str:
    if rec.total_core_s is None:
        return "N/A"
    core_h = rec.total_core_s / 3600.0
    tag = "" if rec.core_time_source == "logged" else f" [{rec.core_time_source}]"
    if rec.total_core_s >= 3600.0:
        return f"{rec.total_core_s:.1f} core·s ({core_h:.2f} core·h){tag}"
    return f"{rec.total_core_s:.1f} core·s{tag}"


def render_markdown(
    parsed_logs: list[ParsedLog],
    csv_summaries: list[dict[str, Any]],
    figs: list[Path],
) -> str:
    """Renders deterministic Markdown summary for ingestion by stage 02."""
    lines: list[str] = [
        "# Automated Solver Log & Asset Extraction (`_parsed_logs.md`)",
        "",
        f"> Parsed logs: {len(parsed_logs)} | CSV/TSV datasets: {len(csv_summaries)} | Figure assets: {len(figs)}",
        "",
        "## 1. Extracted Solver Runs (Scale, Accuracy, Timing, Core-Time & Throughput)",
        "",
    ]

    if not parsed_logs:
        lines.append("_No recognized CORE-MOC / OpenMC metrics found in scanned log files._")
        lines.append("")
    else:
        lines.extend([
            "| Source Log | Solver | Cores (MPI×OMP, Type) | FSRs / 3D Tracks / Segments | $k_{\\mathrm{eff}}$ | Iters | Total Wall (s) | Total Core-Time | Ray-Tracing | Transport Sweep | CMFD Solve | Throughput | Peak Mem (GB) |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- | :---: |",
        ])
        for r in parsed_logs:
            cores_str = (
                f"{r.total_cores} ({r.mpi_ranks or '?'}x{r.omp_threads or '?'}, {r.core_type})"
                if r.total_cores is not None
                else f"N/A ({r.core_type})"
            )
            scale_str = f"{fmt_int(r.fsr_count)} / {fmt_int(r.tracks_3d or r.tracks_2d)} / {fmt_int(r.track_segments)}"
            if r.keff is not None and r.keff_unc is not None:
                keff_str = f"{r.keff:.5f} +/- {r.keff_unc:.5f}"
            elif r.keff is not None:
                keff_str = f"{r.keff:.5f}"
            else:
                keff_str = "N/A"

            tp_parts: list[str] = []
            if r.tracks_per_s is not None:
                tp_parts.append(f"{r.tracks_per_s:.3e} tracks/s")
            if r.segments_per_s is not None:
                src_note = "" if r.segments_per_s_source == "logged" else " [derived]"
                tp_parts.append(f"{r.segments_per_s:.3e} seg/s{src_note}")
            if r.particles_per_s is not None:
                tp_parts.append(f"{r.particles_per_s:.3e} p/s")
            tp_str = "; ".join(tp_parts) if tp_parts else "N/A"

            wall_str = f"{r.total_wall_s:.2f}" if r.total_wall_s is not None else "N/A"
            mem_str = f"{r.peak_mem_gb:.2f}" if r.peak_mem_gb is not None else "N/A"

            lines.append(
                f"| `{r.file}` | {r.solver_type} | {cores_str} | {scale_str} | {keff_str} | "
                f"{fmt_int(r.outer_iterations)} | {wall_str} | {fmt_core_time(r)} | "
                f"{fmt_time_pct(r.ray_tracing_s, r.total_wall_s)} | "
                f"{fmt_time_pct(r.transport_sweep_s, r.total_wall_s)} | "
                f"{fmt_time_pct(r.cmfd_solve_s, r.total_wall_s)} | {tp_str} | {mem_str} |"
            )
        lines.append("")

        lines.append("## 2. OpenMC Phase Timers & Raw Provenance Snippets")
        lines.append("")
        for r in parsed_logs:
            lines.append(f"### `{r.file}` ({r.solver_type})")
            if any(x is not None for x in (r.init_time_s, r.inactive_time_s, r.active_time_s, r.tally_time_s)):
                lines.append(
                    f"- **OpenMC Timers:** Init={fmt_time_pct(r.init_time_s, r.total_wall_s)}, "
                    f"Inactive={fmt_time_pct(r.inactive_time_s, r.total_wall_s)}, "
                    f"Active={fmt_time_pct(r.active_time_s, r.total_wall_s)}, "
                    f"Tallies={fmt_time_pct(r.tally_time_s, r.total_wall_s)} | "
                    f"Shannon entropy logged: `{r.shannon_entropy_logged}`"
                )
            for snippet in r.matched_lines:
                lines.append(f"- {snippet}")
            lines.append("")

    lines.append("## 3. Discovered CSV / TSV Datasets")
    lines.append("")
    if not csv_summaries:
        lines.append("_None found._")
    else:
        lines.append("| File | Rows | Columns |")
        lines.append("| :--- | :---: | :--- |")
        for c in csv_summaries:
            cols = ", ".join(f"`{col}`" for col in c["columns"][:12])
            if len(c["columns"]) > 12:
                cols += ", ..."
            lines.append(f"| `{c['file']}` | {c['rows']} | {cols} |")
    lines.append("")

    lines.append("## 4. Discovered Figure Assets")
    lines.append("")
    if not figs:
        lines.append("_None found._")
    else:
        for f in figs:
            lines.append(f"- `{f}`")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract CORE-MOC & OpenMC log metrics, CSV headers, and figure inventory."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="Files or directories to scan (e.g., logs results benchmarks).",
    )
    parser.add_argument(
        "--core-type",
        choices=("physical", "SMT", "Not Reported"),
        default="Not Reported",
        help="Specify whether core counts represent physical cores or SMT logical threads.",
    )
    parser.add_argument(
        "--cores",
        type=int,
        default=None,
        help="Optional override for total core count when logs omit MPI/OpenMP ranks.",
    )
    parser.add_argument("--out-md", default=None, help="Output Markdown summary path.")
    parser.add_argument("--out-json", default=None, help="Optional output JSON path.")
    args = parser.parse_args()

    log_paths, csv_paths, fig_paths = collect_files(args.paths)
    parsed_logs: list[ParsedLog] = []
    for lp in log_paths:
        rec = parse_single_log(lp, args.core_type, args.cores)
        if rec is not None:
            parsed_logs.append(rec)

    csv_summaries = [summarize_csv(cp) for cp in csv_paths]
    md_text = render_markdown(parsed_logs, csv_summaries, fig_paths)

    if args.out_md:
        out_md = Path(args.out_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md_text, encoding="utf-8")
        print(
            f"[OK] Parsed {len(parsed_logs)}/{len(log_paths)} logs, "
            f"{len(csv_summaries)} CSVs, {len(fig_paths)} figures -> {out_md}"
        )
    else:
        print(md_text)

    if args.out_json:
        out_json = Path(args.out_json)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "logs": [asdict(r) for r in parsed_logs],
            "csvs": csv_summaries,
            "figures": [str(f) for f in fig_paths],
        }
        out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"[OK] JSON payload written to {out_json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
