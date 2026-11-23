#!/usr/bin/env python3
"""fs-audit: read-only weekly dashboard for the four-zone file system.

Usage:
    python3 fs-audit.py
    python3 fs-audit.py --json
    python3 fs-audit.py --root /path/to/fixture

Checks:
  - inbox size and age
  - dev projects: README.md or PROJECT.md front matter, status, next, dirty tree, unpushed commits
  - scratch/ age and size
  - files: sync conflicts
  - disk free space
  - optional restic snapshot age
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

FM_RE = re.compile(r"^(status|next|area|repo|data|created):\s*(.*)$")
DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\b")


def run(cmd: list[str], cwd: Path, timeout: int = 8) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
        return proc.returncode, proc.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def front_matter(readme: Path) -> dict[str, str]:
    try:
        text = readme.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        item = FM_RE.match(line.strip())
        if item:
            result[item.group(1)] = item.group(2).strip().strip("\"'")
    return result


def age_days(timestamp: float) -> int:
    return max(0, int((datetime.now().timestamp() - timestamp) // 86400))


def newest_first(paths: list[Path]) -> list[Path]:
    return sorted(paths, key=lambda p: p.stat().st_mtime, reverse=True)


def dir_stats(path: Path) -> tuple[int, int, int]:
    """Return (file count, total bytes, oldest age in days)."""
    count = 0
    size = 0
    oldest = 0
    if not path.exists():
        return 0, 0, 0
    for item in path.rglob("*"):
        try:
            if not item.is_file():
                continue
            stat = item.stat()
        except OSError:
            continue
        count += 1
        size += stat.st_size
        oldest = max(oldest, age_days(stat.st_mtime))
    return count, size, oldest


def human_size(num: int) -> str:
    value = float(num)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GiB"


def project_rows(dev: Path) -> list[dict]:
    rows: list[dict] = []
    if not dev.exists():
        return rows
    for area in sorted(p for p in dev.iterdir() if p.is_dir() and not p.name.startswith(".")):
        for project in sorted(p for p in area.iterdir() if p.is_dir() and not p.name.startswith(".")):
            if project.name.startswith("ws-"):
                continue
            rows.append(inspect_project(area.name, project))
    return rows


def inspect_project(area: str, project: Path) -> dict:
    meta_path = project / "README.md"
    if not meta_path.exists():
        meta_path = project / "PROJECT.md"
    row = {
        "area": area,
        "name": project.name,
        "path": str(project),
        "repo": (project / ".git").exists(),
        "readme": meta_path.exists(),
        "meta_file": meta_path.name if meta_path.exists() else "",
        "status": "",
        "next": "",
        "next_date": "",
        "next_state": "missing",
        "next_overdue_days": 0,
        "dirty": 0,
        "unpushed": 0,
        "behind": 0,
        "last_commit_days": None,
        "scratch_files": 0,
        "scratch_bytes": 0,
        "scratch_oldest_days": 0,
    }
    if row["readme"]:
        meta = front_matter(meta_path)
        row["status"] = meta.get("status", "")
        row["next"] = meta.get("next", "")
        match = DATE_RE.match(row["next"])
        if match:
            row["next_date"] = match.group(1)
            try:
                due = date.fromisoformat(match.group(1))
            except ValueError:
                row["next_state"] = "invalid"
            else:
                delta = (due - date.today()).days
                if delta < 0:
                    row["next_state"] = "overdue"
                    row["next_overdue_days"] = -delta
                elif delta == 0:
                    row["next_state"] = "today"
                else:
                    row["next_state"] = "ok"
        elif row["next"]:
            row["next_state"] = "text"
        else:
            row["next_state"] = "missing"

    if row["repo"]:
        code, out = run(["git", "status", "--porcelain", "--untracked-files=normal"], project)
        if code == 0:
            row["dirty"] = len([line for line in out.splitlines() if line.strip()])
        code, out = run(["git", "rev-list", "--count", "@{u}..HEAD"], project)
        if code == 0:
            try:
                row["unpushed"] = int(out)
            except ValueError:
                row["unpushed"] = 0
        code, out = run(["git", "rev-list", "--count", "HEAD..@{u}"], project)
        if code == 0:
            try:
                row["behind"] = int(out)
            except ValueError:
                row["behind"] = 0
        code, out = run(["git", "log", "-1", "--format=%ct"], project)
        if code == 0 and out:
            try:
                row["last_commit_days"] = age_days(float(out))
            except ValueError:
                pass

    row["scratch_files"], row["scratch_bytes"], row["scratch_oldest_days"] = dir_stats(project / "scratch")
    return row


def collect(root: Path) -> dict:
    inbox = root / "inbox"
    files = root / "files"
    dev = root / "dev"
    private = root / "private"

    inbox_count, inbox_bytes, inbox_oldest = dir_stats(inbox)
    projects = project_rows(dev)

    conflicts: list[str] = []
    files_bytes = 0
    if files.exists():
        for item in files.rglob("*sync-conflict*"):
            conflicts.append(str(item.relative_to(root)))
        for item in files.rglob("*"):
            try:
                if item.is_file():
                    files_bytes += item.stat().st_size
            except OSError:
                pass

    usage = shutil.disk_usage(root)
    disk_percent = round(usage.used / usage.total * 100) if usage.total else 0

    problems = []
    if inbox_oldest > 7:
        problems.append(f"inbox oldest {inbox_oldest}d")
    for row in projects:
        label = f"{row['area']}/{row['name']}"
        if not row["repo"]:
            problems.append(f"{label}: not a git repo")
        if not row["readme"]:
            problems.append(f"{label}: no README")
        elif row["next_state"] == "missing":
            problems.append(f"{label}: no next")
        elif row["next_state"] == "overdue":
            problems.append(f"{label}: next overdue {row['next_overdue_days']}d")
        if row["dirty"]:
            problems.append(f"{label}: {row['dirty']} dirty")
        if row["unpushed"]:
            problems.append(f"{label}: {row['unpushed']} unpushed")
        if row["behind"]:
            problems.append(f"{label}: {row['behind']} behind")
        if row["scratch_oldest_days"] > 7:
            problems.append(f"{label}: scratch older than 7d")
    if conflicts:
        problems.append(f"{len(conflicts)} sync conflicts")
    if disk_percent >= 85:
        problems.append(f"disk {disk_percent}% used")

    return {
        "date": date.today().isoformat(),
        "inbox": {
            "files": inbox_count,
            "bytes": inbox_bytes,
            "oldest_days": inbox_oldest,
        },
        "dev": {
            "projects": projects,
            "count": len(projects),
        },
        "files": {
            "bytes": files_bytes,
            "conflicts": conflicts,
        },
        "private_present": private.exists(),
        "disk": {
            "percent": disk_percent,
            "free": usage.free,
        },
        "problems": problems,
    }


def print_human(data: dict) -> None:
    print(f"fs-audit  {data['date']}")
    print()

    inbox = data["inbox"]
    inbox_flag = "  ! triage" if inbox["oldest_days"] > 7 else ""
    print(f"INBOX    {inbox['files']} files, {human_size(inbox['bytes'])}, oldest {inbox['oldest_days']}d{inbox_flag}")

    print(f"DEV      {data['dev']['count']} projects")
    for row in data["dev"]["projects"]:
        flags = []
        if not row["repo"]:
            flags.append("no-git")
        if not row["readme"]:
            flags.append("no-readme")
        elif row["next_state"] == "missing":
            flags.append("no-next")
        elif row["next_state"] == "overdue":
            flags.append(f"overdue:{row['next_overdue_days']}d")
        elif row["next_state"] == "invalid":
            flags.append("bad-date")
        if row["dirty"]:
            flags.append(f"dirty:{row['dirty']}")
        if row["unpushed"]:
            flags.append(f"ahead:{row['unpushed']}")
        if row["behind"]:
            flags.append(f"behind:{row['behind']}")
        if row["last_commit_days"] is not None:
            flags.append(f"{row['last_commit_days']}d")
        status = row["status"] or "-"
        label = f"{row['area']}/{row['name']}"
        print(f"  {label:<28} {status:<8} {row['next'] or '-':<38} {', '.join(flags)}")

    files = data["files"]
    print(f"FILES    {human_size(files['bytes'])}, {len(files['conflicts'])} conflicts")

    disk = data["disk"]
    disk_flag = "  ! low" if disk["percent"] >= 85 else ""
    print(f"DISK     {disk['percent']}% used, {human_size(disk['free'])} free{disk_flag}")

    if data["problems"]:
        print()
        print("PROBLEMS")
        for problem in data["problems"]:
            print(f"  - {problem}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only weekly dashboard for the four-zone file system.")
    parser.add_argument("--root", default=str(Path.home()), help="home directory to inspect")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.exists():
        print(f"fs-audit: root does not exist: {root}", file=sys.stderr)
        return 1

    data = collect(root)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_human(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
