import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from execution import codex_cli

from checkpoint import run


class CheckpointComparisonTest(unittest.TestCase):
    def test_only_target_skill_changes_between_arms(self):
        captured = {}

        def ask(_command, _agent_dir, prompt, role, *, record_usage):
            self.assertTrue(record_usage)
            prompts[role] = prompt
            answer = {"report": "P5 is merged. The comparison is pending."}
            if role == "resume":
                answer["checkout"] = ""
            else:
                answer["edits"] = {}
            return answer, role

        for arm in ("supplied", "withheld"):
            prompts = {}
            output = io.StringIO()
            with (
                patch.object(sys, "argv", ["checkpoint.run", "--skill", arm]),
                patch.object(run, "codex_command", return_value=["stub"]),
                patch.object(run, "codex_json", side_effect=ask),
                redirect_stdout(output),
            ):
                self.assertEqual(run.main(), 1)  # The stub omits the required edit.
            records = {row["event"]: row for row in map(json.loads, output.getvalue().splitlines())}
            captured[arm] = records, prompts

        supplied, supplied_prompts = captured["supplied"]
        withheld, withheld_prompts = captured["withheld"]
        self.assertEqual(supplied["starting_state"], withheld["starting_state"])
        self.assertEqual(supplied["result"], withheld["result"])
        hashes = supplied["run"]["skill_sha256"]
        self.assertIn(run.CHECKPOINT_SKILL, hashes)
        self.assertIn(run.SAVE_GUIDE, hashes)
        self.assertEqual(
            {name: digest for name, digest in hashes.items() if name in run.SHARED_FILES},
            withheld["run"]["skill_sha256"],
        )
        self.assertEqual(supplied_prompts["resume"], withheld_prompts["resume"])
        for role in ("status", "checkpoint"):
            paths = [run.CHECKPOINT_SKILL]
            if role == "checkpoint":
                paths.append(run.SAVE_GUIDE)
            prefix = ""
            for name in paths:
                text = (run.SKILLS / name).read_text(encoding="utf-8")
                prefix += f'<skill path="{name}">\n{text}\n</skill>\n'
            self.assertEqual(supplied_prompts[role], prefix + withheld_prompts[role])


class CodexUsageTest(unittest.TestCase):
    def test_usage_is_recorded_for_each_completed_turn_even_with_an_invalid_item(self):
        first = {"input_tokens": 15, "cached_input_tokens": 5, "output_tokens": 3}
        second = {"input_tokens": 22, "cached_input_tokens": 10, "output_tokens": 4}
        events = [
            {"type": "thread.started", "thread_id": "session"},
            {"type": "turn.started"},
            {"type": "turn.completed", "usage": first},
            {"type": "turn.started"},
            {"type": "item.completed", "item": {"type": "command_execution"}},
            {"type": "turn.completed", "usage": second},
        ]
        stdout = "\n".join(map(json.dumps, events))
        with (
            patch.object(
                codex_cli.subprocess,
                "run",
                return_value=subprocess.CompletedProcess(["stub"], 0, stdout=stdout),
            ),
            patch.object(codex_cli, "emit") as emit,
            self.assertRaisesRegex(codex_cli.AgentError, "command_execution"),
        ):
            codex_cli.codex_json(["stub"], ".", "", "status", record_usage=True)
        usages = [call.kwargs["usage"] for call in emit.call_args_list if call.args == ("usage",)]
        self.assertEqual(usages, [first, second])


if __name__ == "__main__":
    unittest.main()
