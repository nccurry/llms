import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import report_replay


class ReportReplayTest(unittest.TestCase):
    def run_replay(self, case, arm, answer):
        output = io.StringIO()
        with (
            patch.object(sys, "argv", ["report_replay.py", case, "--skill", arm]),
            patch.object(report_replay, "codex_command", return_value=["stub"]),
            patch.object(report_replay, "codex_json", return_value=(answer, "session")) as ask,
            redirect_stdout(output),
        ):
            exit_code = report_replay.main()
        self.assertEqual(ask.call_args.args[3], case)
        self.assertTrue(ask.call_args.kwargs["record_usage"])
        run, result = map(json.loads, output.getvalue().splitlines())
        return exit_code, run, result, ask.call_args.args[2]

    def test_comparison_changes_only_the_target_skill(self):
        cases = {
            "coordination": "coordinate-workstreams",
            "wrapup": "plc-wrapup",
            "efficiency": "review-agent-session",
            "rendering": "design-for-change",
            "exceptions": "resolve-review-comments",
            "triage": "audit-codebase",
            "upgrade": "audit-tests",
            "handoff": "plc-execution",
        }
        for case, skill in cases.items():
            with self.subTest(case=case):
                answer = {"report": "This report requires scoring."}
                supplied = self.run_replay(case, "supplied", answer)
                withheld = self.run_replay(case, "withheld", answer)
                supplied_code, supplied_run, supplied_result, supplied_prompt = supplied
                withheld_code, withheld_run, withheld_result, withheld_prompt = withheld

                self.assertEqual((supplied_code, withheld_code), (0, 0))
                self.assertEqual(supplied_run["request_sha256"], withheld_run["request_sha256"])
                self.assertEqual(set(supplied_run["skill_sha256"]), {skill})
                self.assertEqual(withheld_run["skill_sha256"], {})
                path = report_replay.BENCH.parent / "skills" / skill / "SKILL.md"
                text = path.read_text(encoding="utf-8")
                self.assertEqual(
                    supplied_prompt, f"<{skill}>\n{text}\n</{skill}>\n\n{withheld_prompt}"
                )
                self.assertEqual(supplied_result, withheld_result)
                self.assertEqual(supplied_result["outcome"], "needs_review")

    def test_blank_skill_or_invalid_case_fails_before_starting_codex(self):
        for invalid_file, content in (
            ("SKILL.md", b" \n"),
            ("SKILL.md", b"\xef\xbb\xbf"),
            ("case.md", b"\xff"),
        ):
            with self.subTest(invalid_file=invalid_file), TemporaryDirectory() as directory:
                bench = Path(directory) / "bench"
                case = bench / "efficiency" / "case.md"
                skill = bench.parent / "skills" / "review-agent-session" / "SKILL.md"
                for path in (case, skill):
                    path.parent.mkdir(parents=True)
                    path.write_bytes(content if path.name == invalid_file else b"Valid text")

                output = io.StringIO()
                with (
                    patch.object(
                        sys, "argv", ["report_replay.py", "efficiency", "--skill", "supplied"]
                    ),
                    patch.object(report_replay, "BENCH", bench),
                    patch.object(report_replay, "codex_command") as command,
                    patch.object(report_replay, "codex_json") as ask,
                    redirect_stdout(output),
                ):
                    self.assertEqual(report_replay.main(), 2)
                command.assert_not_called()
                ask.assert_not_called()
                result = json.loads(output.getvalue())
                self.assertEqual(result["outcome"], "setup_failure")
                self.assertIn(invalid_file, result["error"])

    def test_malformed_reports_fail_without_manual_review(self):
        for answer in ({}, {"report": " "}, {"report": "answer", "action": "edit"}):
            with self.subTest(answer=answer):
                code, _, result, _ = self.run_replay("efficiency", "withheld", answer)
                self.assertEqual(code, 1)
                self.assertEqual(result["outcome"], "agent_failure")


if __name__ == "__main__":
    unittest.main()
