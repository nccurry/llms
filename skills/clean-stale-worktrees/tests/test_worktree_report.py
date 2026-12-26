import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "worktree_report.py"
spec = importlib.util.spec_from_file_location("worktree_report", SCRIPT)
assert spec is not None and spec.loader is not None
worktree_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worktree_report)


def run(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


def commit(cwd, name, text, message=None):
    (Path(cwd) / name).write_text(text, encoding="utf-8")
    run(cwd, "add", name)
    run(cwd, "commit", "-q", "-m", message or f"change {name}")


class GitFailureTests(unittest.TestCase):
    def test_failed_status_is_not_reported_as_clean(self):
        result = subprocess.CompletedProcess([], 128, "", "index error")
        with (
            patch.object(worktree_report, "git", return_value=result),
            self.assertRaisesRegex(SystemExit, "cannot read worktree status.*index error"),
        ):
            worktree_report.local_changes("checkout")

    def test_failed_fetch_does_not_use_cached_delivery_state(self):
        with (
            patch.object(
                worktree_report, "out", side_effect=["common", "worktree checkout", "origin"]
            ),
            patch.object(
                worktree_report,
                "git",
                return_value=subprocess.CompletedProcess([], 128, "", "remote unavailable"),
            ),
            self.assertRaisesRegex(SystemExit, "cannot refresh remote.*remote unavailable"),
        ):
            worktree_report.build_report("checkout", "origin", None, True, False)


class WorktreeReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.remote = base / "remote.git"
        self.repo = base / "repo"
        self.wt = base / "repo-wt" / "c1"
        run(base, "init", "-q", "--bare", "-b", "main", str(self.remote))
        run(base, "init", "-q", "-b", "main", str(self.repo))
        for key, value in (("user.name", "Test"), ("user.email", "t@example.com")):
            run(self.repo, "config", key, value)
        commit(self.repo, "a.txt", "a\n")
        run(self.repo, "remote", "add", "origin", str(self.remote))
        run(self.repo, "push", "-q", "origin", "main")

        run(self.repo, "worktree", "add", "-q", "-b", "merged", str(self.wt / "merged"), "main")

        run(self.repo, "worktree", "add", "-q", "-b", "squashed", str(self.wt / "squashed"), "main")
        commit(self.wt / "squashed", "b.txt", "b\n")
        commit(self.repo, "b.txt", "b\n", "squash merge of b")
        run(self.repo, "push", "-q", "origin", "main")

        run(self.repo, "worktree", "add", "-q", "-b", "open", str(self.wt / "open"), "main")
        commit(self.wt / "open", "c.txt", "c\n")
        (self.wt / "open" / "new.txt").write_text("draft\n", encoding="utf-8")
        run(self.repo, "worktree", "lock", "--reason", "owner; keep until x", str(self.wt / "open"))

        run(self.repo, "worktree", "add", "-q", "--detach", str(base / "review"), "main")
        run(self.repo, "fetch", "-q", "origin")

    def tearDown(self):
        self.tmp.cleanup()

    def report(self):
        data = worktree_report.build_report(str(self.repo), "origin", None, False, False)
        return {Path(w["path"]).name: w for w in data["worktrees"]}, data

    def test_target_and_primary(self):
        worktrees, data = self.report()
        self.assertEqual(data["target"], "origin/main")
        self.assertTrue(worktrees["repo"]["primary"])

    def test_delivery_states(self):
        worktrees, _ = self.report()
        self.assertEqual(worktrees["merged"]["inTarget"], "ancestor")
        self.assertEqual(worktrees["squashed"]["inTarget"], "content")
        self.assertEqual(worktrees["open"]["inTarget"], "no")
        self.assertEqual(worktrees["open"]["ahead"], 1)

    def test_local_changes_lock_and_campaign(self):
        worktrees, _ = self.report()
        self.assertEqual(worktrees["open"]["changes"]["untracked"], 1)
        self.assertEqual(worktrees["open"]["locked"], "owner; keep until x")
        self.assertEqual(worktrees["open"]["campaign"], "c1")
        self.assertIsNone(worktrees["review"]["campaign"])
        self.assertTrue(worktrees["review"]["detached"])

    def test_missing_target_warns_without_fallback(self):
        data = worktree_report.build_report(str(self.repo), "origin", "nosuch", False, False)
        self.assertIsNone(data["target"])
        self.assertIn("nosuch", data["warning"])
        self.assertNotIn("inTarget", data["worktrees"][0])

    def test_table_renders(self):
        _, data = self.report()
        text = worktree_report.table(data)
        self.assertIn("(detached)", text)
        self.assertIn("owner; keep until x", text)

    def test_verification_tracks_checkout_and_branch_separately(self):
        path = self.wt / "merged"
        run(self.repo, "worktree", "remove", str(path))

        report = worktree_report.verify_removals(str(self.repo), [str(path)], ["merged"])
        self.assertEqual(
            report["checkouts"], [{"path": str(path), "pathExists": False, "registered": False}]
        )
        self.assertEqual(report["branches"], [{"branch": "merged", "refExists": True}])
        self.assertFalse(report["verified"])

        run(self.repo, "branch", "-d", "merged")
        self.assertTrue(
            worktree_report.verify_removals(str(self.repo), [str(path)], ["merged"])["verified"]
        )

    def test_verification_detects_missing_directory_with_stale_registration(self):
        path = self.wt / "merged"
        path.rename(self.wt / "moved")
        report = worktree_report.verify_removals(str(self.repo), [str(path)], [])
        self.assertEqual(
            report["checkouts"], [{"path": str(path), "pathExists": False, "registered": True}]
        )
        self.assertFalse(report["verified"])

    def test_verification_detects_checkout_leftovers_after_unregistration(self):
        path = self.wt / "merged"
        run(self.repo, "worktree", "remove", str(path))
        path.mkdir()
        report = worktree_report.verify_removals(str(self.repo), [str(path)], [])
        self.assertEqual(
            report["checkouts"], [{"path": str(path), "pathExists": True, "registered": False}]
        )
        self.assertFalse(report["verified"])

    @unittest.skipIf(os.name == "nt", "Windows paths cannot contain carriage returns")
    def test_verification_matches_exact_registration_path(self):
        path = self.wt / "with\rreturn"
        run(self.repo, "worktree", "add", "-q", "--detach", str(path), "main")
        path.rename(self.wt / "moved")
        report = worktree_report.verify_removals(str(self.repo), [str(path)], [])
        self.assertTrue(report["checkouts"][0]["registered"])
        self.assertFalse(report["verified"])

    def test_verification_stops_when_git_cannot_list_all_refs(self):
        broken = self.repo / ".git" / "refs" / "heads" / "broken"
        broken.write_text("invalid ref\n", encoding="utf-8")
        with self.assertRaises(SystemExit):
            worktree_report.verify_removals(str(self.repo), [], ["broken"])

    def test_verification_matches_branch_with_unicode_line_separator(self):
        branch = "with\u0085separator"
        run(self.repo, "branch", branch)
        report = worktree_report.verify_removals(str(self.repo), [], [branch])
        self.assertTrue(report["branches"][0]["refExists"])
        self.assertFalse(report["verified"])

    def test_inventory_finds_unrecorded_checkout_and_output(self):
        output = self.wt / "_output"
        output.mkdir()
        (output / "receipt").write_bytes(b"needed")
        archive = self.wt / "bundle.tar"
        archive.write_bytes(b"archive")
        report = worktree_report.campaign_inventory(
            str(self.repo), self.wt, [str(self.wt / "missing")], True
        )
        self.assertIn(str(self.wt / "merged"), report["unrecorded"])
        self.assertIn(str(output), report["unrecorded"])
        file_row = next(row for row in report["entries"] if row["path"] == str(archive))
        self.assertEqual(file_row["usage"], {"apparentBytes": 7, "errors": []})
        self.assertEqual(report["missing"], [str(self.wt / "missing")])
        row = next(row for row in report["entries"] if row["path"] == str(output))
        self.assertEqual(row["usage"], {"apparentBytes": 6, "errors": []})
        self.assertFalse(row["registered"])
        self.assertTrue((output / "receipt").is_file())

    @unittest.skipIf(os.name == "nt", "Symlink creation requires Windows privileges")
    def test_usage_does_not_follow_external_symlinks(self):
        output = self.wt / "_output"
        output.mkdir()
        (output / "local").write_bytes(b"ok")
        (output / "external").symlink_to(self.repo, target_is_directory=True)
        (output / "file-link").symlink_to(self.repo / "a.txt")
        self.assertEqual(worktree_report.disk_usage(output)["apparentBytes"], 2)
        self.assertIsNone(worktree_report.disk_usage(output / "external")["apparentBytes"])

    def test_usage_skips_junctions_and_reports_unreadable_directory_entries(self):
        output = self.wt / "_output"
        output.mkdir()
        (output / "local").write_bytes(b"ok")
        junction = output / "junction"
        junction.mkdir()
        (junction / "external").write_bytes(b"must not be counted")
        unreadable = output / "unreadable"
        unreadable.mkdir()
        (unreadable / "external").write_bytes(b"must not be counted")
        original_lstat = Path.lstat

        def inspect(item):
            if item == junction:
                return SimpleNamespace(
                    st_mode=original_lstat(item).st_mode, st_reparse_tag=0xA0000003
                )
            if item == unreadable:
                raise PermissionError("cannot inspect directory entry")
            return original_lstat(item)

        with (
            patch.object(
                worktree_report.stat, "IO_REPARSE_TAG_MOUNT_POINT", 0xA0000003, create=True
            ),
            patch.object(Path, "lstat", inspect),
        ):
            usage = worktree_report.disk_usage(output)
        self.assertEqual(usage, {"apparentBytes": 2, "errors": ["cannot inspect directory entry"]})

    def test_inventory_matches_unusual_worktree_paths_once(self):
        names = ["with\u0085separator"]
        if os.name != "nt":
            names.append("with\rreturn")
        for name in names:
            with self.subTest(name=name):
                checkout = self.wt / name
                run(self.repo, "worktree", "add", "-q", "--detach", str(checkout), "main")
                report = worktree_report.campaign_inventory(
                    str(self.repo), self.wt, [checkout.as_posix()], False
                )
                rows = [row for row in report["entries"] if row["path"] == str(checkout)]
                (row,) = rows
                self.assertTrue(row["registered"])
                self.assertTrue(row["onDisk"])
                self.assertTrue(row["recordedCheckout"])
                self.assertNotIn(str(checkout), report["unrecorded"])

    def test_inventory_rejects_out_of_scope_records(self):
        with self.assertRaisesRegex(SystemExit, "inside the campaign"):
            worktree_report.campaign_inventory(str(self.repo), self.wt, [str(self.repo)], False)

    def test_cli_accounts_for_output_after_last_checkout(self):
        campaign = self.wt.parent / "retired"
        output = campaign / "_output"
        output.mkdir(parents=True)
        receipt = output / "receipt.bundle"
        receipt.write_bytes(b"retained task input")
        command = [
            sys.executable,
            str(SCRIPT),
            "--path",
            str(self.repo),
            "--campaign-root",
            str(campaign),
            "--disk-usage",
        ]
        unknown = json.loads(subprocess.check_output(command, text=True))
        self.assertIsNone(unknown["unrecorded"])
        empty = json.loads(subprocess.check_output([*command, "--recorded-checkout"], text=True))
        self.assertEqual(empty["unrecorded"], [str(output)])
        retained = json.loads(
            subprocess.check_output(
                [*command, "--recorded-checkout", "--recorded-output", str(output)], text=True
            )
        )
        self.assertEqual(retained["unrecorded"], [])
        self.assertEqual(retained["missing"], [])
        (row,) = retained["entries"]
        self.assertTrue(row["recordedOutput"])
        self.assertFalse(row["recordedCheckout"])
        self.assertEqual(row["usage"]["apparentBytes"], len(b"retained task input"))
        self.assertEqual(receipt.read_bytes(), b"retained task input")

    def test_inventory_accounts_for_explicit_external_output(self):
        output = self.repo.parent / "custom-target"
        output.mkdir()
        (output / "binary").write_bytes(b"built")
        missing = self.repo.parent / "removed-target"
        report = worktree_report.campaign_inventory(
            str(self.repo), self.wt, None, True, [str(output), str(missing)]
        )
        row = next(row for row in report["entries"] if row["path"] == str(output))
        self.assertTrue(row["recordedOutput"])
        self.assertEqual(row["usage"]["apparentBytes"], 5)
        self.assertEqual(report["missing"], [str(missing)])

    def test_cli_reconciles_external_output_before_and_after_checkout_removal(self):
        checkout = self.wt / "merged"
        output = self.repo.parent / "private-output"
        sibling = self.repo.parent / "sibling-output"
        output.mkdir()
        sibling.mkdir()
        artifact = output / "binary"
        artifact.write_bytes(b"build")
        sibling_artifact = sibling / "binary"
        sibling_artifact.write_bytes(b"sibling build")
        git_index = self.repo / ".git" / "index"
        before_index = git_index.stat().st_mtime_ns, git_index.read_bytes()
        command = [
            sys.executable,
            str(SCRIPT),
            "--path",
            str(self.repo),
            "--campaign-root",
            str(self.wt),
            "--disk-usage",
            "--recorded-checkout",
            str(checkout),
            "--recorded-output",
            str(output),
        ]

        preview = json.loads(subprocess.check_output(command, text=True))
        rows = {row["path"]: row for row in preview["entries"]}
        self.assertTrue(rows[str(checkout)]["registered"])
        self.assertTrue(rows[str(output)]["recordedOutput"])
        self.assertTrue(rows[str(output)]["onDisk"])
        self.assertNotIn(str(sibling), rows)
        self.assertEqual((git_index.stat().st_mtime_ns, git_index.read_bytes()), before_index)
        self.assertEqual(artifact.read_bytes(), b"build")
        self.assertEqual(sibling_artifact.read_bytes(), b"sibling build")

        artifact.unlink()
        output.rmdir()
        run(self.repo, "worktree", "remove", str(checkout))
        after = json.loads(subprocess.check_output(command, text=True))
        self.assertCountEqual(after["missing"], [str(checkout), str(output)])
        repeat = json.loads(subprocess.check_output(command, text=True))
        self.assertEqual(repeat, after)
        self.assertEqual(sibling_artifact.read_bytes(), b"sibling build")

    def test_cli_distinguishes_reused_directory_from_original_registration(self):
        checkout = self.wt / "merged"
        command = [
            sys.executable,
            str(SCRIPT),
            "--path",
            str(self.repo),
            "--campaign-root",
            str(self.wt),
            "--recorded-checkout",
            str(checkout),
        ]
        first = json.loads(subprocess.check_output(command, text=True))
        row = next(row for row in first["entries"] if row["path"] == str(checkout))
        self.assertTrue(row["registered"])

        run(self.repo, "worktree", "remove", str(checkout))
        checkout.mkdir()
        replacement = checkout / "new-owner"
        replacement.write_bytes(b"keep this")
        second = json.loads(subprocess.check_output(command, text=True))
        row = next(row for row in second["entries"] if row["path"] == str(checkout))
        self.assertTrue(row["recordedCheckout"])
        self.assertTrue(row["onDisk"])
        self.assertFalse(row["registered"])
        self.assertEqual(replacement.read_bytes(), b"keep this")

    @unittest.skipIf(os.name == "nt", "Symlink creation requires Windows privileges")
    def test_cli_reports_external_symlink_without_measuring_target(self):
        link = self.repo.parent / "output-alias"
        link.symlink_to(self.repo, target_is_directory=True)
        report = json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--path",
                    str(self.repo),
                    "--campaign-root",
                    str(self.wt),
                    "--disk-usage",
                    "--recorded-output",
                    str(link),
                ],
                text=True,
            )
        )
        row = next(row for row in report["entries"] if row["path"] == str(link))
        self.assertTrue(row["onDisk"])
        self.assertIsNone(row["usage"]["apparentBytes"])
        self.assertTrue(row["usage"]["errors"])
        self.assertEqual(link.readlink(), self.repo)

    def test_cli_rejects_parent_segments_in_inventory_paths(self):
        self.assert_invalid_inventory_paths(self.wt / "merged" / "..", "must not contain")

    @unittest.skipIf(os.name == "nt", "Symlink creation requires Windows privileges")
    def test_cli_rejects_linked_inventory_ancestors(self):
        link = self.wt / "linked-parent"
        link.symlink_to(self.wt.parent, target_is_directory=True)
        self.assert_invalid_inventory_paths(link / self.wt.name, "without linked ancestors")

    def assert_invalid_inventory_paths(self, alternate_root, message):
        for root, records in (
            (alternate_root, []),
            (self.wt, ["--recorded-checkout", str(alternate_root / "merged")]),
            (self.wt, ["--recorded-output", str(alternate_root / "merged")]),
        ):
            with self.subTest(root=root, records=records):
                result = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT),
                        "--path",
                        str(self.repo),
                        "--campaign-root",
                        str(root),
                        "--disk-usage",
                        *records,
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_cli_verification_refuses_success_after_git_refuses_removal(self):
        checkout = self.wt / "open"  # Locked and contains untracked source.
        draft = checkout / "new.txt"
        before = draft.read_bytes()
        removal = subprocess.run(
            ["git", "-C", str(self.repo), "worktree", "remove", str(checkout)],
            check=False,
            capture_output=True,
        )
        self.assertNotEqual(removal.returncode, 0)
        verification = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--path",
                str(self.repo),
                "--removed-checkout",
                str(checkout),
                "--removed-branch",
                "open",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(verification.returncode, 1)
        report = json.loads(verification.stdout)
        self.assertFalse(report["verified"])
        self.assertEqual(
            report["checkouts"],
            [{"path": str(checkout), "pathExists": True, "registered": True}],
        )
        self.assertEqual(report["branches"], [{"branch": "open", "refExists": True}])
        self.assertEqual(draft.read_bytes(), before)

    def test_usage_surfaces_incomplete_measurement(self):
        def incomplete_walk(path, onerror):
            onerror(PermissionError("unreadable directory"))
            return iter(())

        with patch.object(worktree_report.os, "walk", side_effect=incomplete_walk):
            usage = worktree_report.disk_usage(self.wt)
        self.assertEqual(usage["errors"], ["unreadable directory"])


if __name__ == "__main__":
    unittest.main()
