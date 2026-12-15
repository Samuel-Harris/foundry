from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from launcher_case import LAUNCH

CONTEXT_SIZE = LAUNCH.parent / "context-size.py"
SESSION = "11111111-2222-3333-4444-555555555555"


def assistant(message_id: str, *, input: int = 1, read: int = 0, created: int = 0, **extra: object) -> dict:
    usage = {"input_tokens": input, "cache_read_input_tokens": read, "cache_creation_input_tokens": created, "output_tokens": 9}
    return {"type": "assistant", "message": {"id": message_id, "model": "claude-opus", "usage": usage}, **extra}


class ContextSizeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.project = self.tmp / "projects" / "-some-project"
        self.project.mkdir(parents=True)
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.tmp), CLAUDE_CODE_SESSION_ID=SESSION)

    def transcript(self, entries: list[dict], session: str = SESSION) -> None:
        (self.project / f"{session}.jsonl").write_text("".join(json.dumps(entry) + "\n" for entry in entries))

    def run_script(self, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([str(CONTEXT_SIZE), *args], env=env or self.env, capture_output=True, text=True, timeout=60)

    def test_sums_the_three_input_counts_of_the_latest_request(self) -> None:
        self.transcript([assistant("a", input=5, read=900000, created=7), assistant("b", input=2, read=1000, created=30)])
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (0, "1032 ok\n"))

    def test_a_message_split_over_several_lines_counts_once_from_its_last_line(self) -> None:
        self.transcript([assistant("a", read=100), assistant("b", read=200), assistant("b", read=200, created=50)])
        self.assertEqual(self.run_script().stdout, "251 ok\n")

    def test_skips_user_lines_sidechains_and_synthetic_messages(self) -> None:
        synthetic = assistant("s")
        synthetic["message"]["model"] = "<synthetic>"
        self.transcript([assistant("a", read=500), {"type": "user", "message": {"content": "hi"}}, assistant("c", read=9999999, isSidechain=True), synthetic])
        self.assertEqual(self.run_script().stdout, "501 ok\n")

    def test_ignores_a_line_cut_short_mid_write(self) -> None:
        self.transcript([assistant("a", read=400)])
        with (self.project / f"{SESSION}.jsonl").open("a") as handle:
            handle.write('{"type": "assistant", "mess')
        self.assertEqual(self.run_script().stdout, "401 ok\n")

    def test_reports_over_only_above_the_threshold(self) -> None:
        self.transcript([assistant("a", input=0, read=300000)])
        self.assertEqual(self.run_script().stdout, "300000 ok\n")
        self.assertEqual(self.run_script("--threshold", "299999").stdout, "300000 over\n")
        self.transcript([assistant("a", input=1, read=300000)])
        self.assertEqual(self.run_script().stdout, "300001 over\n")

    def test_an_explicit_session_id_beats_the_environment(self) -> None:
        other = "99999999-8888-7777-6666-555555555555"
        self.transcript([assistant("a", read=10)])
        self.transcript([assistant("b", read=20)], session=other)
        self.assertEqual(self.run_script("--session-id", other).stdout, "21 ok\n")

    def test_finds_another_session_through_its_launcher_marker(self) -> None:
        worktree = self.tmp / "worktree"
        subprocess.run(["git", "init", "-q", str(worktree)], check=True, env=self.env)
        markers = worktree / ".git" / "s-stack-sessions"
        markers.mkdir()
        (markers / "feat-phase-one").write_text(f"{SESSION}\n")
        self.transcript([assistant("a", read=77)])
        env = {key: value for key, value in self.env.items() if key != "CLAUDE_CODE_SESSION_ID"}
        result = self.run_script("--worktree", str(worktree), "--name", "feat-phase-one", env=env)
        self.assertEqual((result.returncode, result.stdout), (0, "78 ok\n"))

    def test_failures_exit_2_with_no_stdout(self) -> None:
        no_id = {key: value for key, value in self.env.items() if key != "CLAUDE_CODE_SESSION_ID"}
        cases = {
            "no session id": self.run_script(env=no_id),
            "no transcript": self.run_script(),
        }
        self.transcript([{"type": "user", "message": {"content": "hi"}}])
        cases["no usage"] = self.run_script()
        cases["half a marker pair"] = self.run_script("--name", "x")
        for label, result in cases.items():
            with self.subTest(label):
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn("context-size.py:", result.stderr)


if __name__ == "__main__":
    unittest.main()
