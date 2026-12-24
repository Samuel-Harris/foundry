from __future__ import annotations

import subprocess
import unittest

from launcher_case import LAUNCH, LauncherTestCase

ARGS = ("--feature", "f", "--role", "phase", "--phase", "p")


class PhaseWorktreeTests(LauncherTestCase):
    """A phase has a worktree and a branch, and no session of its own."""

    def setUp(self) -> None:
        super().setUp()
        self.feature = self.make_feature_worktree()
        self.commit_in(self.feature, relative="merged.txt")
        self.line = f"worktree={self.worktree('f-phase-p')}\n"

    def head_of(self, name: str) -> str:
        return self.git("-C", str(self.worktree(name)), "rev-parse", "HEAD").strip()

    def test_adds_the_worktree_and_branch_from_the_feature_branch_and_starts_nothing(self) -> None:
        panes = self.panes()

        result = self.launch(*ARGS)

        self.assertEqual((result.returncode, result.stdout), (0, self.line), result.stderr)
        self.assertEqual(self.head_of("f-phase-p"), self.head_of("f"))
        self.assertEqual(self.git("-C", str(self.worktree("f-phase-p")), "branch", "--show-current").strip(), "f-phase-p")
        self.assertEqual(self.panes(), panes)
        self.assertEqual(self.claude_log.read_text(), "")

    def test_a_second_call_finds_the_worktree_and_keeps_its_work(self) -> None:
        self.launch(*ARGS)
        worktree = self.worktree("f-phase-p")
        self.commit_in(worktree, relative="work.txt")
        (worktree / "draft.txt").write_text("draft\n")
        head = self.head_of("f-phase-p")

        result = self.launch(*ARGS)

        self.assertEqual((result.returncode, result.stdout), (0, self.line), result.stderr)
        self.assertEqual(self.head_of("f-phase-p"), head)
        self.assertEqual((worktree / "draft.txt").read_text(), "draft\n")

    def test_needs_neither_tmux_nor_claude(self) -> None:
        no_tmux = self.without("tmux")
        (self.tmp / "bin-without-tmux" / "claude").unlink()

        result = self.launch(*ARGS, env=no_tmux)

        self.assertEqual((result.returncode, result.stdout), (0, self.line), result.stderr)

    def test_without_workmux_exits_3(self) -> None:
        result = self.launch(*ARGS, env=self.without("workmux"))

        self.assertEqual((result.returncode, result.stdout), (3, ""), result.stderr)
        self.assertIn("workmux", result.stderr)

    def test_concurrent_calls_for_one_phase_agree_on_its_worktree(self) -> None:
        launches = [subprocess.Popen([str(LAUNCH), *ARGS], env=self.env, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]
        outputs = [launch.communicate(timeout=60) for launch in launches]

        self.assertEqual([launch.returncode for launch in launches], [0] * 4, outputs)
        self.assertEqual([stdout for stdout, _ in outputs], [self.line] * 4)

    def test_a_feature_without_a_worktree_fails_and_adds_nothing(self) -> None:
        result = self.launch("--feature", "g", "--role", "phase", "--phase", "p")

        self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
        self.assertIn("workmux add g-phase-p failed", result.stderr)
        self.assertFalse(self.worktree("g-phase-p").exists())


if __name__ == "__main__":
    unittest.main()
