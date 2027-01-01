from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from typing import NamedTuple

from launcher_case import LAUNCH, build_system_bin

GB_IN_KB = 1048576
NAMES = ["tmux", "workmux", "claude", "git", "gh", "gh stack", ".foundry", "disk", "worktrees", "cache"]


class Line(NamedTuple):
    status: str
    detail: str


class DoctorTests(unittest.TestCase):
    system_bin: Path
    _class_tmp: str

    @classmethod
    def setUpClass(cls) -> None:
        cls._class_tmp = tempfile.mkdtemp()
        cls.system_bin = Path(cls._class_tmp) / "sys"
        build_system_bin(cls.system_bin)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls._class_tmp, ignore_errors=True)

    def setUp(self) -> None:
        """A machine and a repository on which every check passes."""
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        self.home = self.tmp / "home"
        self.cache = self.home / ".cache" / "s-stack"
        self.home.mkdir()
        self.env = {
            "PATH": f"{self.bin}:{self.system_bin}",
            "HOME": str(self.home),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        }
        self.stub("tmux", "exit 0")
        self.stub("workmux", "exit 0")
        self.stub("claude", "echo '2.1.358 (Claude Code)'")
        self.stub_git("2.56.0")
        self.stub("gh", '[ "$1" = stack ] && echo "gh stack version 0.3.0"')
        self.stub_df(used=74)
        self.sizes: dict[str, int] = {}
        self.stub_du()

        self.root = self.tmp / "repo"
        self.git("init", "-q", "-b", "main", str(self.root))
        self.git("-C", str(self.root), "commit", "-q", "--allow-empty", "-m", "seed")

    def stub(self, name: str, body: str) -> None:
        path = self.bin / name
        path.write_text(f"#!/bin/bash\n{body}\n")
        path.chmod(0o755)

    def stub_git(self, version: str) -> None:
        self.stub("git", f'[ "$1" != --version ] || {{ echo "git version {version}"; exit; }}\nexec "{self.system_bin}/git" "$@"')

    def stub_df(self, *, used: int) -> None:
        self.stub("df", f"echo 'Filesystem 1024-blocks Used Available Capacity Mounted on'\necho '/dev/disk 0 0 {20 * GB_IN_KB} {used}% /'")

    def stub_du(self) -> None:
        """A du that knows the sizes in self.sizes, by folder name, and fails for any other folder."""
        cases = "\n".join(f'  {name}) printf "{kb}\\t%s\\n" "$2" ;;' for name, kb in self.sizes.items())
        self.stub("du", f'case "${{2##*/}}" in\n{cases}\n  *) exit 1 ;;\nesac')

    def git(self, *args: str, days_ago: int = 0) -> None:
        date = f"@{int(time.time()) - days_ago * 86400} +0000"
        env = {**self.env, "GIT_COMMITTER_DATE": date}
        subprocess.run([str(self.system_bin / "git"), *args], env=env, check=True, capture_output=True, timeout=30)

    def add_worktree(self, name: str, *, days_ago: int) -> Path:
        path = self.tmp / "wt" / name
        self.git("-C", str(self.root), "worktree", "add", "-q", "-b", name, str(path), days_ago=days_ago)
        return path

    def add_cache(self, **sizes: int) -> None:
        for name, gb in sizes.items():
            (self.cache / name).mkdir(parents=True)
            self.sizes[name] = gb * GB_IN_KB
        self.stub_du()

    def doctor(self, *, exit_code: int, cwd: Path | None = None, seconds: int | None = None) -> dict[str, Line]:
        env = self.env if seconds is None else {**self.env, "S_STACK_DOCTOR_SECONDS": str(seconds)}
        result = subprocess.run([str(LAUNCH), "--doctor"], env=env, cwd=cwd or self.root, capture_output=True, text=True, timeout=60)
        lines = {}
        for line in result.stdout.splitlines():
            status, rest = line.split(None, 1)
            name, detail = rest.split("  ", 1)
            lines[name] = Line(status=status, detail=detail.strip())
        self.assertEqual(list(lines), NAMES, result.stdout + result.stderr)
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return lines

    def assert_only(self, name: str, status: str, *details: str) -> None:
        """Every check is ok but <name>, which has <status> and mentions each of <details>."""
        lines = self.doctor(exit_code=1 if status == "FAIL" else 0)
        self.assertEqual({n: line.status for n, line in lines.items() if line.status != "ok"}, {} if status == "ok" else {name: status})
        for detail in details:
            self.assertIn(detail, lines[name].detail)

    def test_every_check_passes_and_nothing_is_written(self) -> None:
        self.add_worktree("recent", days_ago=1)
        self.add_cache(small=1)
        before = self.snapshot()

        lines = self.doctor(exit_code=0)

        self.assertEqual({line.status for line in lines.values()}, {"ok"}, lines)
        self.assertEqual(self.snapshot(), before)

    def snapshot(self) -> dict[str, int]:
        return {str(path): path.lstat().st_mtime_ns for path in self.tmp.rglob("*")}

    def test_a_missing_tool_fails_its_own_check(self) -> None:
        for tool in ("tmux", "workmux", "claude"):
            with self.subTest(tool=tool):
                body = (self.bin / tool).read_text()
                (self.bin / tool).unlink()
                self.assert_only(tool, "FAIL", "not found on PATH")
                self.stub(tool, body)

    def test_a_missing_gh_fails_both_gh_checks(self) -> None:
        (self.bin / "gh").unlink()

        lines = self.doctor(exit_code=1)

        self.assertEqual((lines["gh"].status, lines["gh stack"].status), ("FAIL", "FAIL"))

    def test_gh_without_the_stack_extension_fails(self) -> None:
        self.stub("gh", "exit 1")
        self.assert_only("gh stack", "FAIL")

    def test_claude_versions(self) -> None:
        for version, status in (("2.1.223", "FAIL"), ("2.1.224", "WARN"), ("2.1.329", "WARN"), ("2.1.330", "ok"), ("2.2.0", "ok"), ("1.9.999", "FAIL")):
            with self.subTest(version=version):
                self.stub("claude", f"echo '{version} (Claude Code)'")
                self.assert_only("claude", status, version)

    def test_git_versions(self) -> None:
        for version, status in (("2.42.9", "FAIL"), ("2.43.0", "ok"), ("2.50.1 (Apple Git-155)", "ok"), ("3.0", "ok")):
            with self.subTest(version=version):
                self.stub_git(version)
                self.assert_only("git", status, version.split()[0])

    def test_a_version_command_that_crashes_fails_its_own_check(self) -> None:
        self.stub("claude", "exit 1")
        self.assert_only("claude", "FAIL", "gave no version")

    def test_ignored_foundry_paths_fail_wherever_in_the_repository_it_runs(self) -> None:
        (self.root / ".gitignore").write_text("/.foundry/plans/\n")
        (self.root / "sub").mkdir()

        line = self.doctor(exit_code=1, cwd=self.root / "sub")[".foundry"]

        self.assertEqual(line.status, "FAIL")
        self.assertIn(".foundry/plans/", line.detail)
        self.assertNotIn("feature-roadmaps", line.detail)

    def test_ignored_feature_roadmaps_fail(self) -> None:
        (self.root / ".gitignore").write_text(".foundry/feature-roadmaps/\n")
        self.assert_only(".foundry", "FAIL", ".foundry/feature-roadmaps/")

    def test_ignored_interviews_pass(self) -> None:
        (self.root / ".gitignore").write_text(".foundry/interviews/\n")
        self.assert_only(".foundry", "ok")

    def test_outside_a_repository_the_other_checks_still_run(self) -> None:
        outside = self.tmp / "outside"
        outside.mkdir()

        lines = self.doctor(exit_code=1, cwd=outside)

        self.assertEqual(lines[".foundry"], Line(status="FAIL", detail="not in a git worktree"))
        self.assertEqual(lines["disk"].status, "ok")

    def test_disk_use(self) -> None:
        for used, status in ((79, "ok"), (80, "WARN"), (89, "WARN"), (90, "FAIL")):
            with self.subTest(used=used):
                self.stub_df(used=used)
                self.assert_only("disk", status, f"{used}% used, 20 GB free")

    def test_idle_worktrees_are_named_with_their_sizes(self) -> None:
        self.add_worktree("recent", days_ago=13)
        self.add_worktree("old-small", days_ago=15)
        self.add_worktree("old-large", days_ago=40)
        self.add_worktree("old-unmeasured", days_ago=15)
        self.sizes = {"old-small": GB_IN_KB, "old-large": 3 * GB_IN_KB}
        self.stub_du()

        self.assert_only("worktrees", "WARN", "3 idle for 14 days: old-large (3.0 GB), old-small (1.0 GB); size unknown: old-unmeasured")

    def test_a_worktree_whose_reflog_git_emptied_is_dated_by_its_commit(self) -> None:
        worktree = self.add_worktree("expired", days_ago=100)
        self.git("-C", str(worktree), "commit", "-q", "--allow-empty", "-m", "old", days_ago=100)
        self.git("-C", str(worktree), "reflog", "expire", "--expire=now", "--expire-unreachable=now", "HEAD")

        self.assert_only("worktrees", "WARN", "1 idle", "expired")

    def test_the_idle_main_checkout_is_not_reported(self) -> None:
        self.git("-C", str(self.root), "commit", "-q", "--allow-empty", "-m", "old", days_ago=40)
        self.assert_only("worktrees", "ok")

    def test_a_large_cache_warns_with_its_largest_folders(self) -> None:
        self.add_cache(a=1, b=3, c=2, d=4)
        self.assert_only("cache", "WARN", "10.0 GB in ", "largest d (4.0 GB), b (3.0 GB), c (2.0 GB)")

    def test_a_cache_of_five_gb_passes(self) -> None:
        self.add_cache(a=5)
        self.assert_only("cache", "ok", "5.0 GB")

    def test_a_cache_folder_that_cannot_be_measured_warns(self) -> None:
        self.add_cache(a=1)
        (self.cache / "b").mkdir()
        self.assert_only("cache", "WARN", "at least 1.0 GB", "size unknown: b")

    def test_a_hung_command_costs_only_its_own_check(self) -> None:
        self.add_cache(a=1)
        for tool in ("du", "claude"):
            # No exec, so the sleep outlives a kill of the stub alone.
            self.stub(tool, "sleep 86400\nexit 0")

        lines = self.doctor(exit_code=1, seconds=4)

        self.assertEqual(lines["claude"].status, "FAIL")
        self.assertEqual(lines["cache"].status, "WARN")
        self.assertIn("size unknown: a", lines["cache"].detail)
        self.assertEqual(lines["disk"].status, "ok")


if __name__ == "__main__":
    unittest.main()
