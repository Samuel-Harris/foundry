from __future__ import annotations

import json
import unittest
from pathlib import Path

from launcher_case import LauncherTestCase, conversation

PLANNER = ("--feature", "f", "--role", "planner")


class ModelTests(LauncherTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.env.pop("CLAUDE_CONFIG_DIR", None)
        self.config = self.tmp / ".claude"
        self.make_feature_worktree()
        self.make_orchestrator()

    def write_rule(self, *lines: str, config: Path | None = None) -> None:
        rules = (config or self.config) / "rules"
        rules.mkdir(parents=True, exist_ok=True)
        (rules / "sstack-models.md").write_text("# s-stack models\n\n" + "".join(f"{line}\n" for line in lines))

    def write_transcript(self, conversation_id: str, *models: str) -> None:
        project = self.config / "projects" / "-some-worktree"
        project.mkdir(parents=True, exist_ok=True)
        entries = [{"type": "user", "message": {"role": "user", "content": "hi"}}]
        entries += [{"type": "assistant", "message": {"id": f"m{i}", "model": model, "content": []}} for i, model in enumerate(models)]
        entries.append({"type": "assistant", "isSidechain": True, "message": {"id": "side", "model": "claude-haiku-5-5"}})
        (project / f"{conversation_id}.jsonl").write_text("".join(json.dumps(entry) + "\n" for entry in entries))

    def start_planner(self, *extra: str) -> str:
        pane, _ = self.started(self.launch(*PLANNER, "--window", self.window, *extra), name="f-planner")
        return self.wait_for_claude(pane)

    def test_the_roles_line_gives_a_new_conversation_its_model_and_effort(self) -> None:
        self.write_rule(
            "- pr creator: claude-sonnet-5-5-medium (the PR creator subagent)",
            "- planner session: claude-opus-5-5-high (the planner's session)",
            "- orchestrator session: claude-fable-5-2",
        )
        self.kill_claude("f-orchestrator")

        orchestrator, _ = self.started(self.launch("--feature", "f", "--role", "orchestrator", "--window", self.window), name="f-orchestrator")
        orchestrator_args = self.wait_for_claude(orchestrator)
        self.assertIn("--name f-orchestrator --model claude-fable-5-2 --session-id ", orchestrator_args)
        self.assertNotIn("--effort", orchestrator_args)
        self.assertIn("--name f-planner --model claude-opus-5-5 --effort high --session-id ", self.start_planner())

    def test_the_rule_is_read_from_claude_config_dir_when_set(self) -> None:
        elsewhere = self.tmp / "elsewhere"
        self.write_rule("- planner session: claude-opus-5-5")
        self.write_rule("- planner session: claude-fable-5-2", config=elsewhere)
        self.env["CLAUDE_CONFIG_DIR"] = str(elsewhere)

        self.assertIn(" --model claude-fable-5-2 --session-id ", self.start_planner())

    def test_the_model_flag_replaces_the_roles_line(self) -> None:
        self.write_rule("- planner session: claude-opus-5-5-high")

        args = self.start_planner("--model", "claude-sonnet-5-5")

        self.assertIn("--name f-planner --model claude-sonnet-5-5 --session-id ", args)
        self.assertNotIn("--effort", args)

    def test_with_no_line_and_no_flag_claude_chooses(self) -> None:
        self.write_rule("- orchestrator session: claude-fable-5-2-medium")

        args = self.start_planner()

        self.assertIn("--name f-planner --session-id ", args)
        self.assertNotIn("--model", args)
        self.assertNotIn("--effort", args)

    def test_a_resumed_conversation_keeps_the_model_of_its_last_reply(self) -> None:
        self.write_rule("- planner session: claude-opus-5-5-medium")
        first_id = conversation(args=self.start_planner(), flag="--session-id")
        self.kill_claude("f-planner")
        self.write_transcript(first_id, "claude-sonnet-5-5", "claude-haiku-5-5", "<synthetic>")

        args = self.start_planner("--model", "claude-fable-5-2-high")

        self.assertIn(f"--name f-planner --model claude-haiku-5-5 --effort high --resume {first_id} ", args)

    def test_a_resumed_conversation_with_no_reply_falls_back_to_the_new_conversations_model(self) -> None:
        self.write_rule("- planner session: claude-opus-5-5-medium")
        first_id = conversation(args=self.start_planner(), flag="--session-id")
        self.kill_claude("f-planner")
        self.write_transcript(first_id)

        self.assertIn(f"--name f-planner --model claude-opus-5-5 --effort medium --resume {first_id} ", self.start_planner())

    def test_fresh_ignores_the_old_conversations_model(self) -> None:
        self.write_rule("- planner session: claude-opus-5-5")
        first_id = conversation(args=self.start_planner(), flag="--session-id")
        self.kill_claude("f-planner")
        self.write_transcript(first_id, "claude-haiku-5-5")

        self.assertIn("--name f-planner --model claude-opus-5-5 --session-id ", self.start_planner("--fresh"))

    def test_model_is_refused_outside_a_start(self) -> None:
        for args in (
            [*PLANNER, "--close", "--model", "m"],
            [*PLANNER, "--remove", "--model", "m"],
            ["--print-window", "--model", "m"],
            [*PLANNER, "--window", self.window, "--model"],
        ):
            with self.subTest(args=args):
                result = self.launch(*args)
                self.assertEqual((result.returncode, result.stdout), (2, ""), result.stderr)
                self.assertIn("Usage:", result.stderr)


if __name__ == "__main__":
    unittest.main()
