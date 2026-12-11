#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""fs: unified CLI for the file-system skill.

Stdlib-only, uv-first tool covering:
  - doctor   : read-only health dashboard (inbox, dev projects/labs, files, disk, optional naming)
  - leave    : fast pre-departure cleanliness gate
  - new      : create a formal dev project or lightweight lab workspace
  - slug     : convert titles/filenames to cross-platform lowercase ASCII paths
  - triage   : inspect inbox (read-only) or apply an approved JSON move/delete manifest
  - archive  : archive a project to hub/external drive and update the offline hot catalog
  - catalog  : search or rebuild the offline archive catalog
  - log      : draft daily log entries from git activity or query centralized logs

Usage:
    uv run --no-project scripts/fs.py doctor
    uv run --no-project scripts/fs.py leave
    uv run --no-project scripts/fs.py slug "[Lux, 2001] Monte Carlo Transport.pdf"
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_DIR / "templates"
DEFAULT_CONFIG_PATH = Path.home() / ".config" / "file-system" / "config.json"

FM_RE = re.compile(r"^(status|next|area|repo|data|created):\s*(.*)$")
DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\b")
INLINE_COMMENT_RE = re.compile(r"\s+#\s+.*$")
FORBIDDEN_STATUS_RE = re.compile(
    r"(?:^|[-_\s.])(final|new|old|copy|backup|v\d+)(?:$|[-_\s.])|\(\d+\)",
    re.IGNORECASE,
)

WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul", "conin$", "conout$",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}

EXEMPT_FILENAMES = {
    "README.md", "PROJECT.md", "AGENTS.md", "CLAUDE.md", "ARCHIVED.md",
    "HISTORY.md", "TASK.md", "SESSION.md", "CATALOG.md", "LICENSE",
    "Makefile", "Dockerfile", "CMakeLists.txt",
}

COMPOUND_EXTENSIONS = (".tar.gz", ".tar.bz2", ".tar.xz", ".tar.zst")

KNOWN_EXTENSIONS = {
    "pdf", "md", "txt", "csv", "tsv", "json", "jsonl", "yaml", "yml",
    "toml", "ini", "bib",
    "png", "jpg", "jpeg", "gif", "svg", "webp",
    "docx", "doc", "xlsx", "xls", "pptx", "ppt", "odt", "ods", "odp",
    "typ", "tex", "html", "css", "js", "ts",
    "zip", "tar", "gz", "7z",
    "py", "ipynb", "sh", "bash", "zsh", "ps1", "bat",
    "rs", "c", "cpp", "h", "hpp", "f90",
    "h5", "hdf5", "nc", "parquet", "sqlite", "db",
}

SLUG_REPLACEMENTS: list[tuple[str, str]] = [
    ("c++", "cpp"),
    ("c#", "csharp"),
    ("f#", "fsharp"),
    (".net", "dotnet"),
    ("'", ""),
    ('"', ""),
    ("\u2019", ""),
    ("\u2018", ""),
    ("\u201c", ""),
    ("\u201d", ""),
    ("\u2026", ""),
    ("&", " and "),
    ("@", " at "),
    ("%", " pct "),
    ("#", " no "),
    ("+", " plus "),
    ("\u00d7", " x "),
    ("\u03bc", " u "),
    ("\u00b5", " u "),
    ("\u00b0", " deg "),
    ("\u00b1", " plus minus "),
    ("\u2192", " to "),
    ("\u2013", "-"),
    ("\u2014", "-"),
]

VALID_PROJECT_AREAS = ("academic", "work", "personal", "contributions", "learning")
LAB_DIRS = ("labs", "experiments")


# ---------------------------------------------------------------------------
# Configuration & helpers
# ---------------------------------------------------------------------------

def load_config(config_path: Path | None) -> dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def resolve_root(args_root: str | None, cfg: dict[str, Any]) -> Path:
    raw = args_root or cfg.get("root") or str(Path.home())
    return Path(raw).expanduser().resolve()


def run_cmd(cmd: list[str], cwd: Path, timeout: int = 8) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", str(exc)


def age_days(timestamp: float) -> int:
    return max(0, int((datetime.now().timestamp() - timestamp) // 86400))


def human_size(num: int) -> str:
    value = float(num)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GiB"


def dir_stats(path: Path, exclude_names: set[str] | None = None) -> tuple[int, int, int]:
    """Return (file_count, total_bytes, oldest_age_days)."""
    if not path.exists():
        return 0, 0, 0
    excluded = exclude_names or set()
    count = 0
    size = 0
    oldest = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in excluded]
        for fname in filenames:
            if fname in excluded:
                continue
            fpath = Path(dirpath) / fname
            try:
                st = fpath.stat()
            except OSError:
                continue
            count += 1
            size += st.st_size
            oldest = max(oldest, age_days(st.st_mtime))
    return count, size, oldest


def newest_activity_days(path: Path) -> int:
    """Return days since the most recent modification inside a directory."""
    try:
        newest_ts = path.stat().st_mtime
    except OSError:
        return 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fname in filenames:
            try:
                ts = (Path(dirpath) / fname).stat().st_mtime
                if ts > newest_ts:
                    newest_ts = ts
            except OSError:
                continue
    return age_days(newest_ts)


def parse_front_matter(md_path: Path) -> dict[str, str]:
    try:
        text = md_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        item = FM_RE.match(line.strip())
        if not item:
            continue
        key = item.group(1)
        raw_val = item.group(2).strip()
        if raw_val and raw_val[0] in ("'", '"') and raw_val[-1] == raw_val[0] and len(raw_val) >= 2:
            val = raw_val[1:-1]
        else:
            val = INLINE_COMMENT_RE.sub("", raw_val).strip()
            if key in ("status", "area", "created"):
                val = val.split("#", 1)[0].strip()
        result[key] = val
    return result


def find_project_meta(project: Path) -> tuple[Path | None, dict[str, str]]:
    """Prefer PROJECT.md (for upstream forks), then README.md."""
    project_md = project / "PROJECT.md"
    readme_md = project / "README.md"
    if project_md.exists():
        return project_md, parse_front_matter(project_md)
    if readme_md.exists():
        return readme_md, parse_front_matter(readme_md)
    return None, {}


# ---------------------------------------------------------------------------
# Slug helpers
# ---------------------------------------------------------------------------

def split_extension(name: str) -> tuple[str, str]:
    lower = name.lower()
    for compound in COMPOUND_EXTENSIONS:
        if lower.endswith(compound) and len(name) > len(compound):
            return name[: -len(compound)], compound
    if "." not in name:
        return name, ""
    stem, suffix = name.rsplit(".", 1)
    if suffix.lower() in KNOWN_EXTENSIONS and stem:
        return stem, "." + suffix.lower()
    return name, ""


def slug_text(text: str) -> str:
    value = text.lower()
    for old, new in SLUG_REPLACEMENTS:
        value = value.replace(old, new)
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def slug_name(name: str) -> tuple[str, list[str]]:
    """Convert filename or title to safe lowercase ASCII slug + warnings."""
    warnings: list[str] = []
    stem, ext = split_extension(name.strip())
    body = slug_text(stem)
    if not body:
        return "", ["empty slug (translate non-ASCII text to English or pinyin first)"]
    if body in WINDOWS_RESERVED:
        warnings.append(f"'{body}' is a Windows reserved name; prefixed with 'item-'")
        body = f"item-{body}"
    result = body + ext
    if len(result) > 60:
        warnings.append(f"length {len(result)} exceeds 60-char target")
    return result, warnings


# ---------------------------------------------------------------------------
# Inspection: projects, labs, conflicts, naming
# ---------------------------------------------------------------------------

def inspect_project(area: str, project: Path) -> dict[str, Any]:
    meta_path, meta = find_project_meta(project)
    row: dict[str, Any] = {
        "area": area,
        "name": project.name,
        "path": str(project),
        "repo": (project / ".git").exists(),
        "readme": meta_path is not None,
        "meta_file": meta_path.name if meta_path else "",
        "status": meta.get("status", ""),
        "next": meta.get("next", ""),
        "next_date": "",
        "next_state": "missing",
        "next_overdue_days": 0,
        "archive_due": False,
        "dirty": 0,
        "has_upstream": None,
        "unpushed": 0,
        "behind": 0,
        "last_commit_days": None,
        "scratch_files": 0,
        "scratch_bytes": 0,
        "scratch_oldest_days": 0,
    }

    if row["readme"]:
        next_val = row["next"]
        match = DATE_RE.match(next_val)
        if match:
            row["next_date"] = match.group(1)
            try:
                due = date.fromisoformat(match.group(1))
            except ValueError:
                row["next_state"] = "invalid"
            else:
                delta = (due - date.today()).days
                if delta < 0:
                    row["next_overdue_days"] = -delta
                    row["next_state"] = "archive_due" if -delta > 30 else "overdue"
                elif delta == 0:
                    row["next_state"] = "today"
                else:
                    row["next_state"] = "ok"
        elif next_val:
            row["next_state"] = "text"
        else:
            row["next_state"] = "missing"

    if row["status"].lower() == "done" or row["next_state"] in ("missing", "archive_due"):
        row["archive_due"] = True

    if row["repo"]:
        code, out, _ = run_cmd(["git", "status", "--porcelain", "--untracked-files=normal"], project)
        if code == 0:
            row["dirty"] = len([line for line in out.splitlines() if line.strip()])

        has_commits = False
        code, out, _ = run_cmd(["git", "log", "-1", "--format=%ct"], project)
        if code == 0 and out:
            has_commits = True
            try:
                row["last_commit_days"] = age_days(float(out))
            except ValueError:
                pass

        up_code, _, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], project)
        if up_code == 0:
            row["has_upstream"] = True
            code, out, _ = run_cmd(["git", "rev-list", "--count", "@{u}..HEAD"], project)
            if code == 0 and out.isdigit():
                row["unpushed"] = int(out)
            code, out, _ = run_cmd(["git", "rev-list", "--count", "HEAD..@{u}"], project)
            if code == 0 and out.isdigit():
                row["behind"] = int(out)
        else:
            row["has_upstream"] = False if has_commits else None

    row["scratch_files"], row["scratch_bytes"], row["scratch_oldest_days"] = dir_stats(project / "scratch")
    return row


def collect_dev(dev: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    projects: list[dict[str, Any]] = []
    labs: list[dict[str, Any]] = []
    if not dev.exists():
        return projects, labs
    for area in sorted(p for p in dev.iterdir() if p.is_dir() and not p.name.startswith(".")):
        if area.name in LAB_DIRS:
            for item in sorted(p for p in area.iterdir() if p.is_dir() and not p.name.startswith(".")):
                ttl = 14 if item.name.startswith("ws-") else 30
                idle = newest_activity_days(item)
                count, size, _ = dir_stats(item, exclude_names={".git"})
                labs.append({
                    "container": area.name,
                    "name": item.name,
                    "path": str(item),
                    "ttl_days": ttl,
                    "idle_days": idle,
                    "expired": idle > ttl,
                    "files": count,
                    "bytes": size,
                })
            continue
        for project in sorted(p for p in area.iterdir() if p.is_dir() and not p.name.startswith(".")):
            if project.name.startswith("ws-"):
                idle = newest_activity_days(project)
                count, size, _ = dir_stats(project, exclude_names={".git"})
                labs.append({
                    "container": area.name,
                    "name": project.name,
                    "path": str(project),
                    "ttl_days": 14,
                    "idle_days": idle,
                    "expired": idle > 14,
                    "files": count,
                    "bytes": size,
                })
                continue
            projects.append(inspect_project(area.name, project))
    return projects, labs


def find_sync_conflicts(base: Path, root: Path) -> list[str]:
    conflicts: list[str] = []
    if not base.exists():
        return conflicts
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d != ".stversions"]
        for fname in filenames:
            if "sync-conflict" in fname:
                conflicts.append(str((Path(dirpath) / fname).relative_to(root)))
    return sorted(conflicts)


def check_naming_issues(root: Path) -> list[str]:
    issues: list[str] = []

    def validate_segment(rel: str, name: str, is_dir: bool) -> None:
        if name.startswith(".") or name in EXEMPT_FILENAMES:
            return
        stem, _ = split_extension(name) if not is_dir else (name, "")
        if stem.lower() in WINDOWS_RESERVED:
            issues.append(f"naming reserved: {rel}")
        if any(ord(ch) > 127 for ch in name):
            issues.append(f"naming non-ascii: {rel}")
        if " " in name:
            issues.append(f"naming spaces: {rel}")
        if any(ch.isupper() for ch in name):
            issues.append(f"naming uppercase: {rel}")
        if FORBIDDEN_STATUS_RE.search(stem):
            issues.append(f"naming status-word: {rel}")

    files = root / "files"
    if files.exists():
        for dirpath, dirnames, filenames in os.walk(files):
            dirnames[:] = [d for d in dirnames if d not in (".stversions", "_catalog") and not d.startswith(".")]
            cur = Path(dirpath)
            rel_parts = cur.relative_to(files).parts
            if len(rel_parts) > 3:
                issues.append(f"files depth>3: {cur.relative_to(root)}")
                dirnames[:] = []
                continue
            for d in dirnames:
                d_rel = str((cur / d).relative_to(root))
                if len(rel_parts) + 1 > 3:
                    issues.append(f"files depth>3: {d_rel}")
                validate_segment(d_rel, d, is_dir=True)
            for f in filenames:
                f_rel = str((cur / f).relative_to(root))
                validate_segment(f_rel, f, is_dir=False)

    dev = root / "dev"
    if dev.exists():
        for area in sorted(p for p in dev.iterdir() if p.is_dir() and not p.name.startswith(".")):
            validate_segment(str(area.relative_to(root)), area.name, is_dir=True)
            for proj in sorted(p for p in area.iterdir() if p.is_dir() and not p.name.startswith(".")):
                validate_segment(str(proj.relative_to(root)), proj.name, is_dir=True)

    return issues


def collect_doctor(
    root: Path,
    role: str = "personal",
    check_naming: bool = False,
    restic_log: str = "",
) -> dict[str, Any]:
    inbox = root / "inbox"
    files = root / "files"
    dev = root / "dev"
    private = root / "private"

    inbox_count, inbox_bytes, inbox_oldest = dir_stats(inbox, exclude_names={".stversions"})
    inbox_subdirs = (
        sorted(p.name for p in inbox.iterdir() if p.is_dir() and not p.name.startswith("."))
        if inbox.exists()
        else []
    )

    projects, labs = collect_dev(dev)

    inbox_conflicts = find_sync_conflicts(inbox, root)
    files_conflicts = find_sync_conflicts(files, root)
    conflicts = sorted(inbox_conflicts + files_conflicts)

    files_count, files_bytes, _ = dir_stats(files, exclude_names={".stversions"})

    usage = shutil.disk_usage(root)
    disk_percent = round(usage.used / usage.total * 100) if usage.total else 0

    restic_age_hours: int | None = None
    if restic_log:
        rpath = Path(restic_log).expanduser()
        if rpath.exists():
            restic_age_hours = max(0, int((datetime.now().timestamp() - rpath.stat().st_mtime) // 3600))

    naming_issues = check_naming_issues(root) if check_naming else []

    problems: list[str] = []
    if inbox_oldest > 7:
        problems.append(f"inbox oldest {inbox_oldest}d (>7d)")
    if inbox_subdirs:
        problems.append(f"inbox not flat: {', '.join(inbox_subdirs)}")

    for row in projects:
        label = f"{row['area']}/{row['name']}"
        if not row["repo"]:
            problems.append(f"{label}: not a git repo (move to dev/labs/ or git init)")
        if not row["readme"]:
            problems.append(f"{label}: no README.md or PROJECT.md")
        elif row["status"].lower() == "done":
            problems.append(f"{label}: status=done (ready to archive)")
        elif row["next_state"] == "missing":
            problems.append(f"{label}: no next (add next or archive)")
        elif row["next_state"] == "archive_due":
            problems.append(f"{label}: next overdue {row['next_overdue_days']}d (>30d, archive or reschedule)")
        elif row["next_state"] == "overdue":
            problems.append(f"{label}: next overdue {row['next_overdue_days']}d")
        elif row["next_state"] == "invalid":
            problems.append(f"{label}: invalid next date")
        if row["dirty"]:
            problems.append(f"{label}: {row['dirty']} dirty")
        if row["has_upstream"] is False:
            problems.append(f"{label}: no upstream remote")
        if row["unpushed"]:
            problems.append(f"{label}: {row['unpushed']} unpushed")
        if row["behind"]:
            problems.append(f"{label}: {row['behind']} behind")
        if row["scratch_oldest_days"] > 7:
            problems.append(f"{label}: scratch older than 7d ({row['scratch_oldest_days']}d)")

    for lab in labs:
        if lab["expired"]:
            problems.append(
                f"{lab['container']}/{lab['name']}: idle {lab['idle_days']}d (>{lab['ttl_days']}d TTL)"
            )

    if conflicts:
        problems.append(f"{len(conflicts)} sync conflicts")
    if disk_percent >= 85:
        problems.append(f"disk {disk_percent}% used")
    if role == "office":
        if private.exists():
            problems.append("SECURITY: ~/private exists on office device")
        if (files / "personal").exists():
            problems.append("SECURITY: ~/files/personal exists on office device")
    if restic_age_hours is not None and restic_age_hours > 48:
        problems.append(f"restic log {restic_age_hours}h old (>48h)")
    problems.extend(naming_issues)

    catalog_file = files / "_catalog" / "archive.jsonl"
    catalog_entries = 0
    if catalog_file.exists():
        catalog_entries = sum(1 for line in catalog_file.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())

    return {
        "date": date.today().isoformat(),
        "role": role,
        "root": str(root),
        "inbox": {
            "files": inbox_count,
            "bytes": inbox_bytes,
            "oldest_days": inbox_oldest,
            "subdirs": inbox_subdirs,
        },
        "dev": {
            "projects": projects,
            "project_count": len(projects),
            "labs": labs,
            "lab_count": len(labs),
        },
        "files": {
            "count": files_count,
            "bytes": files_bytes,
            "conflicts": conflicts,
            "catalog_entries": catalog_entries,
        },
        "private_present": private.exists(),
        "disk": {
            "percent": disk_percent,
            "free": usage.free,
        },
        "restic_age_hours": restic_age_hours,
        "naming_issues": naming_issues,
        "problems": problems,
    }


def print_doctor_human(data: dict[str, Any]) -> None:
    print(f"fs doctor  {data['date']}  (role={data['role']}, root={data['root']})")
    print()

    inbox = data["inbox"]
    flags = []
    if inbox["oldest_days"] > 7:
        flags.append("!triage")
    if inbox["subdirs"]:
        flags.append(f"!subdirs:{len(inbox['subdirs'])}")
    flag_str = f"  {' '.join(flags)}" if flags else ""
    print(f"INBOX    {inbox['files']} files, {human_size(inbox['bytes'])}, oldest {inbox['oldest_days']}d{flag_str}")

    print(f"PROJECTS {data['dev']['project_count']}")
    for row in data["dev"]["projects"]:
        pflags: list[str] = []
        if not row["repo"]:
            pflags.append("no-git")
        if not row["readme"]:
            pflags.append("no-meta")
        elif row["status"].lower() == "done":
            pflags.append("archive!")
        elif row["next_state"] == "missing":
            pflags.append("no-next")
        elif row["next_state"] == "archive_due":
            pflags.append(f"archive!:{row['next_overdue_days']}d")
        elif row["next_state"] == "overdue":
            pflags.append(f"overdue:{row['next_overdue_days']}d")
        elif row["next_state"] == "invalid":
            pflags.append("bad-date")
        if row["dirty"]:
            pflags.append(f"dirty:{row['dirty']}")
        if row["has_upstream"] is False:
            pflags.append("no-upstream")
        if row["unpushed"]:
            pflags.append(f"ahead:{row['unpushed']}")
        if row["behind"]:
            pflags.append(f"behind:{row['behind']}")
        if row["scratch_oldest_days"] > 7:
            pflags.append(f"scratch:{row['scratch_oldest_days']}d")
        if row["last_commit_days"] is not None:
            pflags.append(f"{row['last_commit_days']}d")
        status = row["status"] or "-"
        label = f"{row['area']}/{row['name']}"
        print(f"  {label:<28} {status:<8} {row['next'] or '-':<36} {', '.join(pflags)}")

    if data["dev"]["labs"]:
        print(f"LABS     {data['dev']['lab_count']}")
        for lab in data["dev"]["labs"]:
            lflag = "  !expired" if lab["expired"] else ""
            label = f"{lab['container']}/{lab['name']}"
            print(f"  {label:<28} idle {lab['idle_days']:>2}d / {lab['ttl_days']}d  {human_size(lab['bytes'])}{lflag}")

    files = data["files"]
    print(
        f"FILES    {files['count']} files, {human_size(files['bytes'])}, "
        f"{len(files['conflicts'])} conflicts, {files['catalog_entries']} catalog entries"
    )

    disk = data["disk"]
    disk_flag = "  !low" if disk["percent"] >= 85 else ""
    print(f"DISK     {disk['percent']}% used, {human_size(disk['free'])} free{disk_flag}")
    if data["restic_age_hours"] is not None:
        rflag = "  !stale" if data["restic_age_hours"] > 48 else ""
        print(f"BACKUP   restic log {data['restic_age_hours']}h ago{rflag}")

    if data["problems"]:
        print()
        print("PROBLEMS")
        for problem in data["problems"]:
            print(f"  - {problem}")
    else:
        print()
        print("OK: no problems found.")


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def cmd_doctor(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    if not root.exists():
        print(f"fs doctor: root does not exist: {root}", file=sys.stderr)
        return 1
    role = args.role or cfg.get("role") or "personal"
    restic_log = args.restic_log or cfg.get("restic_log") or ""
    data = collect_doctor(root, role=role, check_naming=args.check_naming, restic_log=restic_log)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_doctor_human(data)
    return 0


def cmd_leave(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    if not root.exists():
        print(f"fs leave: root does not exist: {root}", file=sys.stderr)
        return 1
    projects, _ = collect_dev(root / "dev")
    conflicts = sorted(
        find_sync_conflicts(root / "inbox", root) + find_sync_conflicts(root / "files", root)
    )
    blockers: list[str] = []
    for row in projects:
        label = f"{row['area']}/{row['name']}"
        if row["dirty"]:
            blockers.append(f"{label}: {row['dirty']} uncommitted change(s)")
        if row["has_upstream"] is False:
            blockers.append(f"{label}: local commits with no upstream remote")
        if row["unpushed"]:
            blockers.append(f"{label}: {row['unpushed']} unpushed commit(s)")
    for c in conflicts:
        blockers.append(f"sync conflict: {c}")

    result = {"ready": len(blockers) == 0, "blockers": blockers}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result["ready"]:
        print("READY TO LEAVE: all git repos clean & pushed, no sync conflicts.")
    else:
        print("BLOCKED BEFORE LEAVING:")
        for b in blockers:
            print(f"  - {b}")
    return 0 if result["ready"] else 1


def cmd_slug(args: argparse.Namespace, _cfg: dict[str, Any]) -> int:
    exit_code = 0
    for text in args.texts:
        result, warnings = slug_name(text)
        for w in warnings:
            print(f"warning: {w}", file=sys.stderr)
        if not result:
            exit_code = 1
            continue
        print(result)
    return exit_code


def load_template(name: str) -> str:
    path = TEMPLATES_DIR / name
    return path.read_text(encoding="utf-8")


def cmd_new(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    today = date.today()
    slug, warnings = slug_name(args.title)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if not slug:
        print("fs new: title produced an empty slug; provide English or pinyin.", file=sys.stderr)
        return 1

    if args.kind == "lab":
        prefix = f"ws-{today.isoformat()}-" if args.ws else f"{today.strftime('%Y-%m')}-"
        target = root / "dev" / "labs" / f"{prefix}{slug}"
        if target.exists():
            print(f"fs new: already exists: {target}", file=sys.stderr)
            return 1
        if args.dry_run:
            print(f"[dry-run] create lab directory: {target}")
            if args.ws:
                print(f"[dry-run] write {target / 'TASK.md'}")
            return 0
        target.mkdir(parents=True, exist_ok=False)
        if args.ws:
            (target / "TASK.md").write_text(
                f"# Workspace: {args.title}\n\n"
                f"- Created: {today.isoformat()}\n"
                f"- TTL: 14 days\n"
                f"- Goal:\n",
                encoding="utf-8",
            )
        print(f"Created lab: {target}")
        return 0

    # Formal project
    area = args.area
    if area not in VALID_PROJECT_AREAS:
        print(f"fs new: area must be one of {', '.join(VALID_PROJECT_AREAS)}", file=sys.stderr)
        return 1
    target = root / "dev" / area / slug
    if target.exists():
        print(f"fs new: already exists: {target}", file=sys.stderr)
        return 1

    next_date = (today + timedelta(days=args.next_days)).isoformat()
    if args.dry_run:
        print(f"[dry-run] create project: {target}")
        print(f"[dry-run] write README.md (status=active, area={area}, next={next_date})")
        print(f"[dry-run] copy AGENTS.md and .gitignore")
        if not args.no_git:
            print(f"[dry-run] git init in {target}")
        return 0

    target.mkdir(parents=True, exist_ok=False)
    readme_tpl = load_template("project-README.md")
    readme = (
        readme_tpl.replace("area: academic", f"area: {area}")
        .replace("created: YYYY-MM-DD", f"created: {today.isoformat()}")
        .replace("next: YYYY-MM-DD 一个可以开始的动作", f"next: {next_date} 明确首步并开工")
        .replace("REPO", slug)
        .replace("PROJECT", args.title)
        .replace("#SLUG", f"#{slug}")
    )
    (target / "README.md").write_text(readme, encoding="utf-8")
    (target / "AGENTS.md").write_text(load_template("AGENTS.md"), encoding="utf-8")
    (target / ".gitignore").write_text(load_template("gitignore.txt"), encoding="utf-8")

    if not args.no_git:
        code, _, err = run_cmd(["git", "init"], target)
        if code != 0:
            print(f"warning: git init failed: {err}", file=sys.stderr)
    print(f"Created project: {target}")
    return 0


def heuristic_hint(item: Path) -> str:
    if item.is_dir():
        return "directory (flatten or move as event/lab bundle)"
    ext = item.suffix.lower()
    if ext == ".pdf":
        return "document/paper -> files/reference/papers/ or files/<purpose>/"
    if ext in (".png", ".jpg", ".jpeg", ".webp", ".heic", ".svg"):
        return "image -> files/personal/photos/ or project assets/"
    if ext in (".docx", ".xlsx", ".pptx", ".odt", ".ods", ".odp"):
        return "office doc -> files/<purpose>/ or active project"
    if ext in (".zip", ".tar", ".gz", ".7z"):
        return "archive bundle -> inspect, extract, or delete"
    if ext in (".py", ".sh", ".ipynb", ".rs", ".c", ".cpp"):
        return "code/script -> dev/labs/ or project"
    return "review -> files/<purpose>/, dev/, or delete"


def cmd_triage(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    if args.apply:
        return apply_triage_manifest(Path(args.apply), root, dry_run=args.dry_run, allow_private=args.allow_private)

    sources = [root / "inbox"]
    if args.include_desktop_downloads:
        sources.extend([root / "Downloads", root / "Desktop"])

    items: list[dict[str, Any]] = []
    for src_dir in sources:
        if not src_dir.exists():
            continue
        for entry in sorted(src_dir.iterdir(), key=lambda p: p.name.lower()):
            if entry.name.startswith("."):
                continue
            try:
                st = entry.stat()
            except OSError:
                continue
            size = st.st_size if entry.is_file() else dir_stats(entry)[1]
            suggested, warnings = slug_name(entry.name)
            items.append({
                "source_dir": str(src_dir),
                "path": str(entry),
                "name": entry.name,
                "is_dir": entry.is_dir(),
                "bytes": size,
                "age_days": age_days(st.st_mtime),
                "suggested_name": suggested,
                "slug_warnings": warnings,
                "hint": heuristic_hint(entry),
            })

    if args.json:
        print(json.dumps({"root": str(root), "count": len(items), "items": items}, ensure_ascii=False, indent=2))
    else:
        print(f"fs triage  ({len(items)} items)")
        for it in items:
            kind = "DIR " if it["is_dir"] else "FILE"
            sug = it["suggested_name"] or "<needs-translation>"
            print(f"  [{kind}] {it['age_days']:>3}d  {human_size(it['bytes']):>9}  {it['name']}  -> {sug}")
            print(f"         hint: {it['hint']}")
    return 0


def apply_triage_manifest(manifest_path: Path, root: Path, dry_run: bool, allow_private: bool) -> int:
    try:
        actions = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"fs triage --apply: failed to read manifest: {exc}", file=sys.stderr)
        return 1
    if not isinstance(actions, list):
        print("fs triage --apply: manifest must be a JSON array", file=sys.stderr)
        return 1

    private_root = (root / "private").resolve()
    validated: list[tuple[str, Path, Path | None]] = []

    for idx, item in enumerate(actions):
        if not isinstance(item, dict):
            print(f"fs triage --apply: entry #{idx} must be an object", file=sys.stderr)
            return 1
        action = item.get("action")
        src_raw = item.get("src")
        dst_raw = item.get("dst")
        if action not in ("move", "delete") or not src_raw:
            print(f"fs triage --apply: invalid entry #{idx}: {item}", file=sys.stderr)
            return 1
        src = Path(src_raw).expanduser().resolve()
        if not src.exists():
            print(f"fs triage --apply: source does not exist: {src}", file=sys.stderr)
            return 1
        if not allow_private and (src == private_root or private_root in src.parents):
            print(f"fs triage --apply: refusing to touch ~/private without --allow-private: {src}", file=sys.stderr)
            return 1

        dst: Path | None = None
        if action == "move":
            if not dst_raw:
                print(f"fs triage --apply: move entry #{idx} missing dst", file=sys.stderr)
                return 1
            dst = Path(dst_raw).expanduser().resolve()
            if not allow_private and (dst == private_root or private_root in dst.parents):
                print(f"fs triage --apply: refusing to write ~/private without --allow-private: {dst}", file=sys.stderr)
                return 1
            if dst.exists():
                print(f"fs triage --apply: destination already exists (refusing overwrite): {dst}", file=sys.stderr)
                return 1
        validated.append((action, src, dst))

    for action, src, dst in validated:
        if action == "move" and dst is not None:
            if dry_run:
                print(f"[dry-run] MOVE {src} -> {dst}")
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                print(f"MOVED {src} -> {dst}")
        elif action == "delete":
            if dry_run:
                print(f"[dry-run] DELETE {src}")
            else:
                if src.is_dir():
                    shutil.rmtree(src)
                else:
                    src.unlink()
                print(f"DELETED {src}")
    return 0


# ---------------------------------------------------------------------------
# Catalog & Archive
# ---------------------------------------------------------------------------

def write_catalog(files_root: Path, entries: list[dict[str, Any]]) -> tuple[Path, Path]:
    cat_dir = files_root / "_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = cat_dir / "archive.jsonl"
    md_path = cat_dir / "CATALOG.md"

    dedup: dict[str, dict[str, Any]] = {}
    for entry in entries:
        key = entry.get("source_rel") or entry.get("name", "")
        dedup[key] = entry
    ordered = sorted(dedup.values(), key=lambda e: (e.get("archived", ""), e.get("source_rel", "")), reverse=True)

    with jsonl_path.open("w", encoding="utf-8") as fh:
        for entry in ordered:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    lines = [
        "# Archive Catalog (Auto-Generated)",
        "",
        "Do not edit manually. Rebuild with `uv run --no-project scripts/fs.py catalog rebuild --archive-root <path>`.",
        "",
        "| Archived | Project | Reason | Outcome | Archive Path | Repo / Data |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for e in ordered:
        refs = " / ".join(x for x in (e.get("repo", ""), e.get("data", "")) if x) or "-"
        lines.append(
            f"| {e.get('archived', '-')} | `{e.get('source_rel', '-')}` | {e.get('reason', '-')} | "
            f"{e.get('outcome', '-')} | `{e.get('archive_path', '-')}` | {refs} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return jsonl_path, md_path


def load_catalog_entries(files_root: Path) -> list[dict[str, Any]]:
    jsonl_path = files_root / "_catalog" / "archive.jsonl"
    if not jsonl_path.exists():
        return []
    entries: list[dict[str, Any]] = []
    for line in jsonl_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def update_status_front_matter(meta_path: Path, new_status: str) -> None:
    text = meta_path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^(---\r?\n)(.*?)(\r?\n---(?:\r?\n|$))", text, re.S)
    if not match:
        return
    body = match.group(2)
    if re.search(r"^status:\s*.*$", body, re.M):
        body = re.sub(r"^status:\s*.*$", f"status: {new_status}", body, count=1, flags=re.M)
    else:
        body = f"status: {new_status}\n" + body
    updated = match.group(1) + body + match.group(3) + text[match.end() :]
    meta_path.write_text(updated, encoding="utf-8")


def cmd_archive(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    project = Path(args.project).expanduser().resolve()
    dev_root = (root / "dev").resolve()

    if not project.exists() or not project.is_dir():
        print(f"fs archive: project does not exist: {project}", file=sys.stderr)
        return 1
    try:
        rel_from_dev = project.relative_to(dev_root)
    except ValueError:
        print(f"fs archive: project must be under {dev_root}: {project}", file=sys.stderr)
        return 1
    if len(rel_from_dev.parts) != 2:
        print(f"fs archive: expected dev/<area>/<project>, got dev/{rel_from_dev}", file=sys.stderr)
        return 1

    area, name = rel_from_dev.parts
    target_raw = args.target or cfg.get("archive_root")
    if not target_raw:
        print("fs archive: specify --target <archive_root> or set archive_root in config.json", file=sys.stderr)
        return 1
    archive_root = Path(target_raw).expanduser().resolve()
    dest = archive_root / "dev" / area / name

    if dest.exists():
        print(f"fs archive: destination already exists: {dest}", file=sys.stderr)
        return 1

    info = inspect_project(area, project)
    if info["repo"] and not args.force:
        if info["dirty"]:
            print(f"fs archive: repo has {info['dirty']} uncommitted change(s); commit or pass --force", file=sys.stderr)
            return 1
        if info["unpushed"]:
            print(f"fs archive: repo has {info['unpushed']} unpushed commit(s); push or pass --force", file=sys.stderr)
            return 1

    today = date.today().isoformat()
    meta_path, meta = find_project_meta(project)
    last_commit = ""
    if info["repo"]:
        code, out, _ = run_cmd(["git", "log", "-1", "--format=%h %ad %s", "--date=short"], project)
        if code == 0:
            last_commit = out

    entry = {
        "archived": today,
        "source_rel": f"dev/{area}/{name}",
        "area": area,
        "name": name,
        "reason": args.reason,
        "outcome": args.outcome or "-",
        "archive_path": str(dest),
        "repo": meta.get("repo", ""),
        "data": meta.get("data", ""),
        "last_commit": last_commit,
    }

    if args.dry_run:
        print(f"[dry-run] ARCHIVE {project} -> {dest}")
        if args.clean_ephemeral:
            print("[dry-run] remove regenerable scratch/ and output/")
        if info["repo"]:
            print(f"[dry-run] git tag archive/{today}")
        if meta_path:
            print(f"[dry-run] set status: {args.reason} in {meta_path.name}")
        print(f"[dry-run] write {project / 'ARCHIVED.md'}")
        print(f"[dry-run] copy to {dest}, verify file count, then remove {project}")
        print(f"[dry-run] update {root / 'files' / '_catalog' / 'archive.jsonl'} and CATALOG.md")
        return 0

    if args.clean_ephemeral:
        for ephemeral in ("scratch", "output"):
            ep = project / ephemeral
            if ep.exists():
                shutil.rmtree(ep)

    if meta_path:
        status_val = "paused" if args.reason == "paused" else "done"
        update_status_front_matter(meta_path, status_val)

    archived_md = (
        f"# Archived: {name}\n\n"
        f"- Archived: {today}\n"
        f"- Reason: {args.reason}\n"
        f"- Outcome: {args.outcome or '-'}\n"
        f"- Source path: `~/dev/{area}/{name}`\n"
        f"- Repo: `{meta.get('repo', '-')}`\n"
        f"- Data: `{meta.get('data', '-')}`\n"
        f"- Last commit: `{last_commit or '-'}`\n\n"
        f"## Restore\n\n"
        f"1. Move this directory back to `~/dev/{area}/{name}`.\n"
        f"2. Set `status: active` and add a new `next:` date in `{meta_path.name if meta_path else 'README.md'}`.\n"
        f"3. Tag reactivation: `git tag reactivated/YYYY-MM-DD`.\n"
        f"4. Rename this file to `HISTORY.md`.\n"
    )
    (project / "ARCHIVED.md").write_text(archived_md, encoding="utf-8")

    if info["repo"]:
        run_cmd(["git", "tag", "-f", f"archive/{today}"], project)

    src_count = sum(1 for _ in project.rglob("*"))
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(project, dest, symlinks=True)
    dst_count = sum(1 for _ in dest.rglob("*"))
    if dst_count != src_count:
        print(
            f"fs archive: verification mismatch (src={src_count}, dst={dst_count}); kept source intact",
            file=sys.stderr,
        )
        return 1

    shutil.rmtree(project)

    files_root = root / "files"
    existing = load_catalog_entries(files_root)
    existing.append(entry)
    jsonl_path, md_path = write_catalog(files_root, existing)
    print(f"Archived: {project} -> {dest}")
    print(f"Catalog updated: {jsonl_path}, {md_path}")
    return 0


def parse_archived_md(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    if not path.exists():
        return result
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^-\s+([A-Za-z ]+):\s*(.*)$", line.strip())
        if m:
            key = m.group(1).strip().lower().replace(" ", "_")
            result[key] = m.group(2).strip().strip("`")
    return result


def cmd_catalog(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)
    files_root = root / "files"

    if args.catalog_cmd == "rebuild":
        target_raw = args.archive_root or cfg.get("archive_root")
        if not target_raw:
            print("fs catalog rebuild: specify --archive-root or set archive_root in config.json", file=sys.stderr)
            return 1
        archive_root = Path(target_raw).expanduser().resolve()
        dev_arc = archive_root / "dev"
        entries: list[dict[str, Any]] = []
        if dev_arc.exists():
            for area in sorted(p for p in dev_arc.iterdir() if p.is_dir() and not p.name.startswith(".")):
                for proj in sorted(p for p in area.iterdir() if p.is_dir() and not p.name.startswith(".")):
                    arc_meta = parse_archived_md(proj / "ARCHIVED.md")
                    _, fm = find_project_meta(proj)
                    entries.append({
                        "archived": arc_meta.get("archived", ""),
                        "source_rel": f"dev/{area.name}/{proj.name}",
                        "area": area.name,
                        "name": proj.name,
                        "reason": arc_meta.get("reason", fm.get("status", "archived")),
                        "outcome": arc_meta.get("outcome", "-"),
                        "archive_path": str(proj),
                        "repo": arc_meta.get("repo", fm.get("repo", "")),
                        "data": arc_meta.get("data", fm.get("data", "")),
                        "last_commit": arc_meta.get("last_commit", ""),
                    })
        jsonl_path, md_path = write_catalog(files_root, entries)
        print(f"Rebuilt catalog ({len(entries)} entries): {jsonl_path}, {md_path}")
        return 0

    # search
    entries = load_catalog_entries(files_root)
    query = args.query.lower()
    matches = [e for e in entries if query in json.dumps(e, ensure_ascii=False).lower()]
    if args.json:
        print(json.dumps(matches, ensure_ascii=False, indent=2))
    elif not matches:
        print(f"No catalog matches for '{args.query}'.")
    else:
        for e in matches:
            print(
                f"{e.get('archived', '-')}  {e.get('source_rel', '-'):<30}  "
                f"[{e.get('reason', '-')}]  {e.get('outcome', '-')}  ({e.get('archive_path', '-')})"
            )
    return 0


# ---------------------------------------------------------------------------
# Centralized Log helper
# ---------------------------------------------------------------------------

def cmd_log(args: argparse.Namespace, cfg: dict[str, Any]) -> int:
    root = resolve_root(args.root, cfg)

    if args.log_cmd == "draft":
        projects, _ = collect_dev(root / "dev")
        since = (datetime.now() - timedelta(days=args.days)).strftime("%Y-%m-%d 00:00:00")
        grouped: dict[str, list[str]] = {}
        for row in projects:
            if not row["repo"]:
                continue
            code, out, _ = run_cmd(
                ["git", "log", f"--since={since}", "--pretty=format:%h %s", "--no-merges"],
                Path(row["path"]),
            )
            if code == 0 and out:
                grouped[row["name"]] = [line for line in out.splitlines() if line.strip()]

        today = date.today().isoformat()
        print(f"# {today}")
        print()
        if not grouped:
            print("- (no git commits found in window; add notes manually)")
        else:
            for name, commits in sorted(grouped.items()):
                print(f"## #{name}")
                for c in commits:
                    print(f"- {c}")
                print("- Next:")
                print()
        return 0

    # query
    log_raw = args.log_dir or cfg.get("log_dir")
    if not log_raw:
        print("fs log query: specify --log-dir or set log_dir in config.json", file=sys.stderr)
        return 1
    log_dir = Path(log_raw).expanduser().resolve()
    if not log_dir.exists():
        print(f"fs log query: directory does not exist: {log_dir}", file=sys.stderr)
        return 1
    term = args.term.lower()
    hits = 0
    for md in sorted(log_dir.rglob("*.md"), reverse=True):
        try:
            lines = md.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for idx, line in enumerate(lines, start=1):
            if term in line.lower():
                print(f"{md.relative_to(log_dir)}:{idx}: {line}")
                hits += 1
    if hits == 0:
        print(f"No matches for '{args.term}' in {log_dir}")
    return 0


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fs",
        description="Unified CLI for the file-system skill.",
    )
    parser.add_argument("--config", type=Path, default=None, help="path to config.json")
    sub = parser.add_subparsers(dest="command", required=True)

    # doctor
    p_doc = sub.add_parser("doctor", help="read-only health dashboard")
    p_doc.add_argument("--root", default=None, help="home directory to inspect")
    p_doc.add_argument("--role", choices=("hub", "personal", "office"), default=None, help="device role")
    p_doc.add_argument("--check-naming", action="store_true", help="also audit naming and files depth")
    p_doc.add_argument("--restic-log", default=None, help="path to restic backup log for freshness check")
    p_doc.add_argument("--json", action="store_true", help="print JSON output")

    # leave
    p_leave = sub.add_parser("leave", help="check whether device is clean to leave")
    p_leave.add_argument("--root", default=None, help="home directory to inspect")
    p_leave.add_argument("--json", action="store_true", help="print JSON output")

    # slug
    p_slug = sub.add_parser("slug", help="convert titles/filenames to safe ASCII paths")
    p_slug.add_argument("texts", nargs="+", help="title(s) or filename(s)")

    # new
    p_new = sub.add_parser("new", help="create a new project or lightweight lab")
    new_sub = p_new.add_subparsers(dest="kind", required=True)

    p_new_proj = new_sub.add_parser("project", help="create a formal git project under dev/<area>/")
    p_new_proj.add_argument("area", choices=VALID_PROJECT_AREAS, help="responsibility area")
    p_new_proj.add_argument("title", help="project title or slug")
    p_new_proj.add_argument("--root", default=None, help="home directory")
    p_new_proj.add_argument("--next-days", type=int, default=7, help="days from today for initial next date")
    p_new_proj.add_argument("--no-git", action="store_true", help="skip git init")
    p_new_proj.add_argument("--dry-run", action="store_true", help="preview without writing")

    p_new_lab = new_sub.add_parser("lab", help="create a lightweight workspace under dev/labs/")
    p_new_lab.add_argument("title", help="lab or workspace title")
    p_new_lab.add_argument("--ws", action="store_true", help="create a 14-day multi-repo agent workspace (ws-YYYY-MM-DD-*)")
    p_new_lab.add_argument("--root", default=None, help="home directory")
    p_new_lab.add_argument("--dry-run", action="store_true", help="preview without writing")

    # triage
    p_tri = sub.add_parser("triage", help="inspect inbox or apply an approved move/delete manifest")
    p_tri.add_argument("--root", default=None, help="home directory")
    p_tri.add_argument("--include-desktop-downloads", action="store_true", help="also scan ~/Downloads and ~/Desktop")
    p_tri.add_argument("--apply", default=None, help="path to approved JSON manifest to execute")
    p_tri.add_argument("--dry-run", action="store_true", help="preview manifest actions without modifying files")
    p_tri.add_argument("--allow-private", action="store_true", help="permit manifest actions targeting ~/private")
    p_tri.add_argument("--json", action="store_true", help="print JSON output")

    # archive
    p_arc = sub.add_parser("archive", help="archive a dev project to hub/external drive and update catalog")
    p_arc.add_argument("project", help="path to dev/<area>/<project>")
    p_arc.add_argument("--target", default=None, help="archive root directory (e.g. /Volumes/Drive/archive)")
    p_arc.add_argument("--reason", choices=("done", "paused", "superseded"), default="done")
    p_arc.add_argument("--outcome", default="", help="one-line outcome summary")
    p_arc.add_argument("--clean-ephemeral", action="store_true", help="delete scratch/ and output/ before archiving")
    p_arc.add_argument("--force", action="store_true", help="allow archiving dirty or unpushed git repo")
    p_arc.add_argument("--root", default=None, help="home directory")
    p_arc.add_argument("--dry-run", action="store_true", help="preview archive steps without changing files")

    # catalog
    p_cat = sub.add_parser("catalog", help="search or rebuild the offline archive catalog")
    cat_sub = p_cat.add_subparsers(dest="catalog_cmd", required=True)

    p_cat_search = cat_sub.add_parser("search", help="search offline archive catalog")
    p_cat_search.add_argument("query", help="substring to match")
    p_cat_search.add_argument("--root", default=None, help="home directory")
    p_cat_search.add_argument("--json", action="store_true", help="print JSON output")

    p_cat_rebuild = cat_sub.add_parser("rebuild", help="rebuild catalog from an archive root directory")
    p_cat_rebuild.add_argument("--archive-root", default=None, help="archive root directory")
    p_cat_rebuild.add_argument("--root", default=None, help="home directory")

    # log
    p_log = sub.add_parser("log", help="centralized chronological log helpers")
    log_sub = p_log.add_subparsers(dest="log_cmd", required=True)

    p_log_draft = log_sub.add_parser("draft", help="draft today's log entries from recent git commits")
    p_log_draft.add_argument("--days", type=int, default=1, help="lookback days (default: 1)")
    p_log_draft.add_argument("--root", default=None, help="home directory")

    p_log_query = log_sub.add_parser("query", help="search centralized daily logs")
    p_log_query.add_argument("term", help="project tag (e.g. #paper-1) or keyword")
    p_log_query.add_argument("--log-dir", default=None, help="path to centralized log directory")
    p_log_query.add_argument("--root", default=None, help="home directory")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config(args.config)

    handlers = {
        "doctor": cmd_doctor,
        "leave": cmd_leave,
        "slug": cmd_slug,
        "new": cmd_new,
        "triage": cmd_triage,
        "archive": cmd_archive,
        "catalog": cmd_catalog,
        "log": cmd_log,
    }
    return handlers[args.command](args, cfg)


if __name__ == "__main__":
    raise SystemExit(main())
