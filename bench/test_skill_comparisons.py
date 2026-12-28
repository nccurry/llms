import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from debug import run as debug
from planning import run as planning

SKILLS = Path(__file__).resolve().parents[1] / "skills"


class SkillComparisonsTest(unittest.TestCase):
    def planning_prompts(self, arm):
        findings = "The second eligible fight must unlock Guard and Shot."

        def run(command, *, input, **kwargs):
            if "--output-last-message" in command:
                path = Path(command[command.index("--output-last-message") + 1])
                path.write_text(findings, encoding="utf-8")
            return CompletedProcess(command, 0)

        with (
            patch.object(sys, "argv", ["planning/run.py", "--skill", arm]),
            patch.object(planning.shutil, "which", return_value="stub"),
            patch.object(planning.subprocess, "run", side_effect=run) as call,
        ):
            self.assertEqual(planning.main(), 0)
        return [record.kwargs["input"] for record in call.call_args_list]

    def test_both_planning_sessions_vary_only_planning_instructions(self):
        supplied = self.planning_prompts("supplied")
        withheld = self.planning_prompts("withheld")
        target = (SKILLS / "plc-planning" / "SKILL.md").read_text(encoding="utf-8")
        companion = (SKILLS / "review-and-fix-plc" / "SKILL.md").read_text(encoding="utf-8")
        block = f"\n\n--- Begin $plc-planning ---\n{target}\n--- End $plc-planning ---\n"

        self.assertEqual(len(supplied), 2)
        for given, held in zip(supplied, withheld, strict=True):
            self.assertEqual(given.count(block), 1)
            self.assertEqual(given.replace(block, ""), held)
            self.assertIn(f"--- Begin $review-and-fix-plc ---\n{companion}\n", held)
            self.assertNotIn("$plc-planning", held.split("--- Begin Discussion ---", 1)[0])
        self.assertIn("The second eligible fight must unlock Guard and Shot.", supplied[1])

    def debug_replay(self, arm):
        actions = [
            ({"action": "inspect", "reason": "Read the comparison."}, "inspect-session"),
            ({"action": "finish", "reason": "The two snapshots disagree."}, "finish-session"),
        ]
        output = io.StringIO()
        with (
            patch.object(sys, "argv", ["debug.run", "--skill", arm]),
            patch.object(debug, "codex_command", return_value=["stub"]),
            patch.object(debug, "codex_json", side_effect=actions) as ask,
            redirect_stdout(output),
        ):
            self.assertEqual(debug.main(), 1)
        self.assertTrue(all(call.kwargs.get("record_usage") for call in ask.call_args_list))
        return (
            [call.args[2] for call in ask.call_args_list],
            list(map(json.loads, output.getvalue().splitlines())),
        )

    def test_debug_requests_vary_only_debugging_instructions(self):
        supplied, supplied_events = self.debug_replay("supplied")
        withheld, withheld_events = self.debug_replay("withheld")
        target = (SKILLS / "debug-and-reproduce" / "SKILL.md").read_text(encoding="utf-8")
        block = f"<debug-and-reproduce>\n{target}\n</debug-and-reproduce>\n"

        self.assertEqual(len(supplied), 2)
        for given, held in zip(supplied, withheld, strict=True):
            self.assertEqual(given.count(block), 1)
            self.assertEqual(given.replace(block, ""), held)
            self.assertNotIn("Use the supplied debugging skill", held)
        self.assertIn('"action": "inspect"', supplied[1])
        self.assertEqual(supplied_events[0]["skill_arm"], "supplied")
        self.assertEqual(withheld_events[0]["skill_arm"], "withheld")
        self.assertEqual(set(supplied_events[0]["skill_sha256"]), {"debug-and-reproduce"})
        self.assertEqual(withheld_events[0]["skill_sha256"], {})
        self.assertEqual(supplied_events[1:], withheld_events[1:])
        self.assertEqual(withheld_events[-1]["outcome"], "agent_failure")


if __name__ == "__main__":
    unittest.main()
