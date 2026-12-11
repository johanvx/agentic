#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Unit tests for scripts/fs.py."""

from __future__ import annotations

import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest import mock

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs  # noqa: E402


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        check=True,
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_AUTHOR_NAME": "Test User",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test User",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        },
    )


def run_cli(*argv: str) -> tuple[int, str, str]:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        code = fs.main(list(argv))
    return code, out_buf.getvalue(), err_buf.getvalue()


class TestSlug(unittest.TestCase):
    def test_standard_replacements_and_compound_ext(self) -> None:
        slug, warnings = fs.slug_name("[Lux, 2001] O'Brien & Müller C++ #3 50% 30°.tar.gz")
        self.assertEqual(slug, "lux-2001-obrien-and-muller-cpp-no-3-50-pct-30-deg.tar.gz")
        self.assertEqual(warnings, [])

    def test_windows_reserved_name(self) -> None:
        slug, warnings = fs.slug_name("CON.pdf")
        self.assertEqual(slug, "item-con.pdf")
        self.assertTrue(any("reserved" in w for w in warnings))

    def test_pure_cjk_returns_nonzero(self) -> None:
        code, out, err = run_cli("slug", "第一外国语")
        self.assertEqual(code, 1)
        self.assertEqual(out.strip(), "")
        self.assertIn("empty slug", err)


class TestDoctorAndLeave(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "inbox").mkdir()
        (self.root / "dev" / "academic").mkdir(parents=True)
        (self.root / "dev" / "contributions").mkdir(parents=True)
        (self.root / "dev" / "labs").mkdir(parents=True)
        (self.root / "files" / "reference").mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _make_pushed_repo(self, proj: Path, meta_file: str, meta_body: str) -> Path:
        bare = self.root / f"remote-{proj.name}.git"
        git(self.root, "init", "--bare", str(bare))
        proj.mkdir(parents=True, exist_ok=True)
        git(proj, "init")
        git(proj, "checkout", "-b", "main")
        (proj / meta_file).write_text(meta_body, encoding="utf-8")
        git(proj, "add", ".")
        git(proj, "commit", "-m", "init")
        git(proj, "remote", "add", "origin", str(bare))
        git(proj, "push", "-u", "origin", "main")
        return bare

    def test_upstream_fork_prefers_project_md_and_strips_inline_comments(self) -> None:
        fork = self.root / "dev" / "contributions" / "upstream-lib"
        future = (date.today() + timedelta(days=10)).isoformat()
        self._make_pushed_repo(
            fork,
            "README.md",
            "# Upstream Library\nNo front matter here.\n",
        )
        (fork / "PROJECT.md").write_text(
            f"---\nstatus: active # active | paused | done\nnext: {future} submit PR #42\n---\n",
            encoding="utf-8",
        )
        git(fork, "add", "PROJECT.md")
        git(fork, "commit", "-m", "add project meta")
        git(fork, "push")

        with mock.patch("shutil.disk_usage", return_value=mock.Mock(total=1000, used=500, free=500)):
            code, out, _ = run_cli("doctor", "--root", str(self.root), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        proj = data["dev"]["projects"][0]
        self.assertEqual(proj["meta_file"], "PROJECT.md")
        self.assertEqual(proj["status"], "active")
        self.assertEqual(proj["next"], f"{future} submit PR #42")
        self.assertEqual(proj["next_state"], "ok")
        self.assertEqual(data["problems"], [])

        leave_code, leave_out, _ = run_cli("leave", "--root", str(self.root))
        self.assertEqual(leave_code, 0)
        self.assertIn("READY TO LEAVE", leave_out)

    def test_detects_no_upstream_archive_due_lab_ttl_inbox_subdir_conflicts_and_office_private(self) -> None:
        # 1. Local-only repo with overdue > 30d next
        old_due = (date.today() - timedelta(days=45)).isoformat()
        stale = self.root / "dev" / "academic" / "old-paper"
        stale.mkdir()
        git(stale, "init")
        (stale / "README.md").write_text(
            f"---\nstatus: active\nnext: {old_due} finish draft\n---\n",
            encoding="utf-8",
        )
        git(stale, "add", ".")
        git(stale, "commit", "-m", "initial")

        # 2. Expired ws-* lab (16 days old)
        ws = self.root / "dev" / "labs" / "ws-2026-01-01-test"
        ws.mkdir()
        marker = ws / "TASK.md"
        marker.write_text("task", encoding="utf-8")
        old_dt = datetime.now() - timedelta(days=16)
        old_epoch = old_dt.timestamp()
        os.utime(marker, (old_epoch, old_epoch))
        os.utime(ws, (old_epoch, old_epoch))

        # 3. Inbox subdir + inbox conflict + ignored .stversions conflict
        (self.root / "inbox" / "nested").mkdir()
        (self.root / "inbox" / "note.sync-conflict-20261201.md").write_text("x", encoding="utf-8")
        stver = self.root / "files" / ".stversions"
        stver.mkdir()
        (stver / "old.sync-conflict-20261101.md").write_text("ignore me", encoding="utf-8")

        # 4. Private folder on office role + naming issue
        (self.root / "private").mkdir()
        deep = self.root / "files" / "academic" / "conferences" / "2026-corphy" / "slides"
        deep.mkdir(parents=True)
        (deep / "Bad Name (final).pdf").write_text("pdf", encoding="utf-8")

        code, out, _ = run_cli(
            "doctor", "--root", str(self.root), "--role", "office", "--check-naming", "--json"
        )
        self.assertEqual(code, 0)
        data = json.loads(out)
        problems = "\n".join(data["problems"])
        self.assertIn("no upstream remote", problems)
        self.assertIn(">30d, archive or reschedule", problems)
        self.assertIn("labs/ws-2026-01-01-test: idle", problems)
        self.assertIn("inbox not flat: nested", problems)
        self.assertEqual(data["files"]["conflicts"], ["inbox/note.sync-conflict-20261201.md"])
        self.assertIn("SECURITY: ~/private exists on office device", problems)
        self.assertIn("files depth>3", problems)

        leave_code, _, _ = run_cli("leave", "--root", str(self.root))
        self.assertEqual(leave_code, 1)


class TestNewTriageArchiveCatalogLog(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "inbox").mkdir()
        (self.root / "dev").mkdir()
        (self.root / "files").mkdir()
        self.archive_root = self.root / "external-drive" / "archive"
        self.archive_root.mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_new_project_and_lab_and_log_draft_and_archive_and_catalog(self) -> None:
        # Dry-run creates nothing
        code, out, _ = run_cli("new", "project", "academic", "Rod Movement", "--root", str(self.root), "--dry-run")
        self.assertEqual(code, 0)
        self.assertFalse((self.root / "dev" / "academic" / "rod-movement").exists())

        # Real project creation
        code, out, _ = run_cli("new", "project", "academic", "Rod Movement", "--root", str(self.root))
        self.assertEqual(code, 0)
        proj = self.root / "dev" / "academic" / "rod-movement"
        self.assertTrue((proj / "README.md").exists())
        self.assertTrue((proj / "AGENTS.md").exists())
        self.assertTrue((proj / ".gitignore").exists())
        self.assertTrue((proj / ".git").exists())

        # Make a commit and test log draft
        git(proj, "add", ".")
        git(proj, "commit", "-m", "feat: initialize rod movement model")
        code, log_out, _ = run_cli("log", "draft", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("## #rod-movement", log_out)
        self.assertIn("initialize rod movement model", log_out)

        # Create lab
        code, _, _ = run_cli("new", "lab", "Quick Test", "--ws", "--root", str(self.root))
        self.assertEqual(code, 0)
        labs = list((self.root / "dev" / "labs").iterdir())
        self.assertEqual(len(labs), 1)
        self.assertTrue((labs[0] / "TASK.md").exists())

        # Archive project
        (proj / "scratch").mkdir()
        (proj / "scratch" / "tmp.txt").write_text("junk", encoding="utf-8")
        code, out, err = run_cli(
            "archive",
            str(proj),
            "--target",
            str(self.archive_root),
            "--reason",
            "done",
            "--outcome",
            "Submitted to ANE",
            "--clean-ephemeral",
            "--root",
            str(self.root),
        )
        self.assertEqual(code, 0, msg=err)
        self.assertFalse(proj.exists())
        archived = self.archive_root / "dev" / "academic" / "rod-movement"
        self.assertTrue((archived / "ARCHIVED.md").exists())
        self.assertFalse((archived / "scratch").exists())

        # Offline catalog search
        code, search_out, _ = run_cli("catalog", "search", "ANE", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("dev/academic/rod-movement", search_out)

        # Rebuild catalog from scratch
        (self.root / "files" / "_catalog" / "archive.jsonl").unlink()
        code, reb_out, _ = run_cli(
            "catalog", "rebuild", "--archive-root", str(self.archive_root), "--root", str(self.root)
        )
        self.assertEqual(code, 0)
        self.assertIn("1 entries", reb_out)
        code, search_out2, _ = run_cli("catalog", "search", "rod-movement", "--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("Submitted to ANE", search_out2)

    def test_triage_scan_and_safe_manifest_apply(self) -> None:
        src = self.root / "inbox" / "Sample Paper (2026).pdf"
        src.write_text("pdf", encoding="utf-8")
        trash = self.root / "inbox" / "junk.tmp"
        trash.write_text("junk", encoding="utf-8")

        code, out, _ = run_cli("triage", "--root", str(self.root), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 2)

        dst = self.root / "files" / "reference" / "papers" / "sample-paper-2026.pdf"
        manifest = self.root / "manifest.json"
        manifest.write_text(
            json.dumps([
                {"action": "move", "src": str(src), "dst": str(dst)},
                {"action": "delete", "src": str(trash)},
            ]),
            encoding="utf-8",
        )

        # Dry run first
        code, _, _ = run_cli("triage", "--root", str(self.root), "--apply", str(manifest), "--dry-run")
        self.assertEqual(code, 0)
        self.assertTrue(src.exists())

        # Real apply
        code, _, err = run_cli("triage", "--root", str(self.root), "--apply", str(manifest))
        self.assertEqual(code, 0, msg=err)
        self.assertFalse(src.exists())
        self.assertTrue(dst.exists())
        self.assertFalse(trash.exists())

        # Refuses ~/private without --allow-private
        priv_src = self.root / "inbox" / "secret.pdf"
        priv_src.write_text("secret", encoding="utf-8")
        bad_manifest = self.root / "bad.json"
        bad_manifest.write_text(
            json.dumps([{"action": "move", "src": str(priv_src), "dst": str(self.root / "private" / "secret.pdf")}]),
            encoding="utf-8",
        )
        code, _, err = run_cli("triage", "--root", str(self.root), "--apply", str(bad_manifest))
        self.assertEqual(code, 1)
        self.assertIn("refusing to write ~/private", err)

    def test_log_query(self) -> None:
        log_dir = self.root / "logs" / "2026"
        log_dir.mkdir(parents=True)
        (log_dir / "2026-12-11.md").write_text(
            "# 2026-12-11\n\n## #paper-1\n- Fixed convergence plot\n",
            encoding="utf-8",
        )
        code, out, _ = run_cli("log", "query", "#paper-1", "--log-dir", str(self.root / "logs"))
        self.assertEqual(code, 0)
        self.assertIn("2026/2026-12-11.md:3", out)


if __name__ == "__main__":
    unittest.main()
