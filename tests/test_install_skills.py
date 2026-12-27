"""External refresh must keep immutable sources and leave failed plans untouched."""

import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "install_skills", Path(__file__).resolve().parents[1] / "scripts/install_skills.py"
)
assert spec is not None and spec.loader is not None
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class ExternalRefreshTests(unittest.TestCase):
    def manifest(self):
        old = "a" * 40
        return {
            "external_skills": [
                {
                    "name": name,
                    "repository": "example/skills",
                    "commit": old,
                    "url": f"https://raw.githubusercontent.com/example/skills/{old}/skills/{name}/SKILL.md",
                    "sha256": "0" * 64,
                    "license": "MIT",
                    "license_url": f"https://raw.githubusercontent.com/example/skills/{old}/LICENSE",
                    "license_sha256": "0" * 64,
                }
                for name in ("one", "two")
            ]
        }

    def test_parallel_readers_keep_a_complete_cache_on_repeat_and_failed_refresh(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(installer, "external_cache", return_value=Path(folder)),
            patch.object(installer, "download_pinned", return_value=b"original") as download,
        ):
            manifest = self.manifest()
            cache = installer.prepare_external_skills(manifest, Path(folder))
            skill = cache / "one" / "SKILL.md"
            with patch.object(Path, "replace", side_effect=OSError("interrupted")):
                installer.prepare_external_skills(manifest, cache)
                download.return_value = b"replacement"
                with self.assertRaisesRegex(OSError, "interrupted"):
                    installer.prepare_external_skills(manifest, cache)
            self.assertEqual(skill.read_bytes(), b"original")

    def test_refresh_uses_one_revision_for_the_repository_and_hashes_payloads(self):
        original = self.manifest()
        with (
            patch.object(
                installer.subprocess,
                "run",
                return_value=SimpleNamespace(stdout="b" * 40 + "\tHEAD\n"),
            ) as remote,
            patch.object(
                installer.urllib.request,
                "urlopen",
                side_effect=lambda *a, **k: io.BytesIO(b"upstream"),
            ),
        ):
            result = installer.refresh_external_specs(original)
        self.assertEqual(remote.call_count, 1)
        for item in result["external_skills"]:
            self.assertEqual(item["commit"], "b" * 40)
            self.assertIn("/" + "b" * 40 + "/", item["url"])
            self.assertEqual(item["sha256"], installer.hashlib.sha256(b"upstream").hexdigest())
        self.assertEqual(original, self.manifest())

    def test_raw_service_outage_uses_same_commit_and_still_checks_the_bytes(self):
        url = self.manifest()["external_skills"][0]["url"]
        digest = installer.hashlib.sha256(b"expected").hexdigest()
        for payload in (b"expected", b"unexpected"):
            error = installer.urllib.error.HTTPError(url, 503, "busy", {}, None)
            with patch.object(
                installer.urllib.request, "urlopen", side_effect=[error, io.BytesIO(payload)]
            ) as download:
                if payload == b"expected":
                    self.assertEqual(installer.download_pinned(url, digest), payload)
                else:
                    with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                        installer.download_pinned(url, digest)
                self.assertEqual(
                    download.call_args.args[0].full_url,
                    "https://api.github.com/repos/example/skills/contents/skills/one/SKILL.md?ref="
                    + "a" * 40,
                )

    def test_failed_download_keeps_the_original_pins(self):
        original = self.manifest()
        with (
            patch.object(
                installer.subprocess,
                "run",
                return_value=SimpleNamespace(stdout="b" * 40 + "\tHEAD\n"),
            ),
            patch.object(installer.urllib.request, "urlopen", side_effect=OSError("offline")),
            self.assertRaisesRegex(OSError, "offline"),
        ):
            installer.refresh_external_specs(original)
        self.assertEqual(original, self.manifest())

    def test_invalid_revision_stops_before_downloading(self):
        with (
            patch.object(
                installer.subprocess,
                "run",
                return_value=SimpleNamespace(stdout="invalid\tHEAD\n"),
            ),
            patch.object(installer.urllib.request, "urlopen") as download,
        ):
            with self.assertRaisesRegex(ValueError, "resolve upstream HEAD"):
                installer.refresh_external_specs(self.manifest())
            download.assert_not_called()

    def test_folded_description_preserves_following_upstream_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / "SKILL.md"
            file.write_text(
                "---\nname: example\ndescription: >\n  First line\n  second line\n"
                'argument-hint: "[full|off]"\nlicense: MIT\n---\nBody\n'
            )
            fields, errors = installer.parse_frontmatter(file)
        self.assertEqual(errors, [])
        self.assertEqual(fields["description"], "First line second line")
        self.assertEqual(fields["argument-hint"], "[full|off]")
        self.assertEqual(fields["license"], "MIT")

    def test_locked_install_does_not_query_upstream_or_rewrite_pins(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_file = root / "agent-dependencies.json"
            manifest_file.write_text("original pins")
            with (
                patch.object(installer, "repo_root", return_value=root),
                patch.object(installer, "dependency_manifest", return_value=self.manifest()),
                patch.object(installer, "refresh_external_specs") as refresh,
                patch.object(installer, "prepare_external_skills"),
                patch.object(installer, "validate_source", return_value={"valid": True}),
                patch.object(installer, "install_skills", return_value={}),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(installer.main(["--locked", "--output", "json"]), 0)
                refresh.assert_not_called()
            self.assertEqual(manifest_file.read_text(), "original pins")

    def test_dry_run_refreshes_without_rewriting_pins_or_installing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest_file = root / "agent-dependencies.json"
            manifest_file.write_text("original pins")
            manifest = self.manifest()
            with (
                patch.object(installer, "repo_root", return_value=root),
                patch.object(installer, "dependency_manifest", return_value=manifest),
                patch.object(installer, "refresh_external_specs", return_value=manifest) as refresh,
                patch.object(installer, "prepare_external_skills"),
                patch.object(installer, "validate_source", return_value={"valid": True}),
                patch.object(installer, "install_skills", return_value={}) as install,
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(installer.main(["--dry-run", "--output", "json"]), 0)
                refresh.assert_called_once_with(manifest)
                self.assertTrue(install.call_args.args[2])
            self.assertEqual(manifest_file.read_text(), "original pins")


class SkillTargetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.names = ["shared", "codex-only", "claude-only"]
        for name in self.names:
            skill = self.source / name
            (skill / "agents").mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                f'---\nname: {name}\ndescription: "A test skill."\n---\n'
            )
            (skill / "agents" / "openai.yaml").write_text(
                f'interface:\n  display_name: "{name}"\n'
                '  short_description: "A skill for installer target tests"\n'
                f'  default_prompt: "Use ${name} for the test."\n'
            )
        self.targets = {
            host: self.root / host / "skills" for host in ("codex", "claude", "pi", "opencode")
        }
        self.manifest = {"skill_targets": {"codex-only": ["codex"], "claude-only": ["claude"]}}
        self.managed = patch.object(installer, "MANAGED_SKILLS", self.names)
        self.managed.start()
        self.addCleanup(self.managed.stop)
        self.addCleanup(self.temp.cleanup)

    def install(self, dry_run=False):
        return installer.install_skills(self.source, self.targets, dry_run, manifest=self.manifest)

    def test_codex_creating_system_skills_does_not_move_the_install(self):
        original = installer.default_codex_dir(self.root)
        self.assertEqual(original, self.root / ".agents/skills")
        installer.install_skills(self.source, {"codex": original}, False, manifest=self.manifest)
        local = self.root / ".codex/skills"
        (local / ".system").mkdir(parents=True)
        self.assertEqual(installer.default_codex_dir(self.root), original)
        installer.install_skills(self.source, {"codex": local}, False, manifest=self.manifest)
        self.assertEqual(installer.default_codex_dir(self.root), local)

    def test_preview_matches_writes_and_repeat_leaves_files_alone(self):
        self.install()
        kept = self.targets["codex"] / "codex-only" / "SKILL.md"
        before = kept.stat().st_mtime_ns
        changed = self.targets["codex"] / "shared" / "agents" / "openai.yaml"
        changed.write_text("local edit")
        preview = self.install(dry_run=True)
        self.assertEqual(preview["checkout"], "revision unknown")
        self.assertEqual(changed.read_text(), "local edit")
        with redirect_stdout(io.StringIO()) as output:
            installer.emit(preview, "text")
        self.assertIn("update: shared", output.getvalue())
        self.assertNotIn("would_skip", output.getvalue())
        actual = self.install()
        for host in self.targets:
            planned = preview["targets"][host]["skills"]
            written = actual["targets"][host]["skills"]
            self.assertEqual(
                [(s["skill"], s["action"]) for s in planned],
                [
                    (s["skill"], {"updated": "would_update", "skipped": "would_skip"}[s["action"]])
                    for s in written
                ],
            )
        backup = actual["targets"]["codex"]["skills"][0]["backup"]
        self.assertEqual((Path(backup) / "agents/openai.yaml").read_text(), "local edit")
        self.assertTrue(
            all(
                s["action"] == "skipped"
                for t in self.install()["targets"].values()
                for s in t["skills"]
            )
        )
        self.assertEqual(kept.stat().st_mtime_ns, before)

    def test_install_and_records_include_only_allowed_skills(self):
        result = self.install()
        for host, target in self.targets.items():
            with self.subTest(host=host):
                expected = ["shared"]
                if host in {"codex", "claude"}:
                    expected.append(f"{host}-only")
                self.assertEqual(sorted(p.name for p in target.iterdir()), sorted(expected))
                self.assertEqual(
                    installer.json.loads(installer.install_record(target).read_text())["skills"],
                    sorted(expected),
                )
                self.assertTrue(all(s["verified"] for s in result["targets"][host]["skills"]))

    def test_changing_targets_backs_up_previously_installed_skills(self):
        self.install()
        target = self.targets["codex"]
        original = installer.digest_path(target / "codex-only")
        (target / "unmanaged").mkdir()
        self.manifest["skill_targets"]["codex-only"] = ["claude"]
        result = self.install()
        self.assertFalse((target / "codex-only").exists())
        self.assertTrue((target / "unmanaged").exists())
        retired = result["targets"]["codex"]["retired"]
        self.assertEqual([s["skill"] for s in retired], ["codex-only"])
        self.assertEqual(installer.digest_path(Path(retired[0]["destination"])), original)
        self.assertEqual(
            installer.json.loads(installer.install_record(target).read_text())["skills"], ["shared"]
        )
        self.assertTrue((self.targets["claude"] / "codex-only" / "SKILL.md").is_file())

    def test_dry_run_and_listing_show_the_same_target_selection(self):
        result = self.install(dry_run=True)
        with patch.object(installer, "dependency_manifest", return_value=self.manifest):
            listing = installer.list_skills(self.source, self.targets)
        for host, target in self.targets.items():
            with self.subTest(host=host):
                self.assertFalse(target.exists())
                self.assertEqual(
                    [s["skill"] for s in result["targets"][host]["skills"]],
                    listing["targets"][host]["skills"],
                )

    def test_rejects_invalid_target_rules(self):
        for rules in (
            [],
            {"unknown-skill": ["codex"]},
            {"codex-only": []},
            {"codex-only": "codex"},
            {"codex-only": ["unknown-host"]},
            {"codex-only": ["codex", "codex"]},
            {"codex-only": [{}]},
        ):
            with self.subTest(rules=rules):
                manifest = {**self.manifest, "skill_targets": rules}
                result = installer.validate_source(self.source, manifest=manifest)
                self.assertFalse(result["valid"], result)

    def test_rejects_dependencies_excluded_from_an_owners_target(self):
        self.manifest["skill_dependencies"] = {"codex-only": ["claude-only"]}
        result = installer.validate_source(self.source, manifest=self.manifest)
        self.assertFalse(result["valid"])
        self.assertIn(
            "codex-only: dependency claude-only is excluded from targets: codex", result["errors"]
        )

    def test_untagged_skills_keep_installing_to_every_target(self):
        self.manifest = {}
        self.install()
        for target in self.targets.values():
            self.assertEqual(
                installer.json.loads(installer.install_record(target).read_text())["skills"],
                sorted(self.names),
            )

    def test_conflicting_selections_cannot_share_an_install_directory(self):
        shared_dir = self.root / "shared" / "skills"
        self.targets["codex"] = shared_dir
        self.targets["claude"] = shared_dir
        with self.assertRaisesRegex(ValueError, "share .* but select different skills"):
            self.install()
        self.assertFalse(shared_dir.exists())


class RetiredSkillTests(unittest.TestCase):
    """Skills that leave the repo move to backups; other installers' skills stay."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.source = root / "source"
        (self.source / "kept").mkdir(parents=True)
        (self.source / "kept" / "SKILL.md").write_text("kept\n")
        self.target = root / "agent" / "skills"
        self.target.mkdir(parents=True)
        for name in ("dropped", "start-this-up", "someone-elses"):
            (self.target / name).mkdir()
            (self.target / name / "SKILL.md").write_text(f"{name}\n")

    def tearDown(self):
        self.temp.cleanup()

    def install(self, dry_run=False):
        with (
            patch.object(installer, "MANAGED_SKILLS", ["kept"]),
            patch.object(installer, "validate_source", return_value={"valid": True}),
        ):
            return installer.install_skills(
                self.source,
                {"agent": self.target},
                dry_run,
                manifest={},
                external_source=self.source,
            )

    def record(self, *names):
        installer.install_record(self.target).write_text(
            installer.json.dumps({"skills": list(names)})
        )

    def installed(self):
        return sorted(path.name for path in self.target.iterdir())

    def test_recorded_and_known_retired_skills_move_to_backups(self):
        self.record("kept", "dropped")
        result = self.install()

        self.assertEqual(self.installed(), ["kept", "someone-elses"])
        retired = result["targets"]["agent"]["retired"]
        self.assertEqual([r["skill"] for r in retired], ["dropped", "start-this-up"])
        for item in retired:
            self.assertEqual(item["action"], "retired")
            moved = Path(item["destination"])
            self.assertEqual(moved.parent.parent.parent, installer.backup_root(self.target))
            self.assertEqual((moved / "SKILL.md").read_text(), f"{item['skill']}\n")
        self.assertEqual(
            installer.json.loads(installer.install_record(self.target).read_text())["skills"],
            ["kept"],
        )

    def test_skills_never_recorded_stay_without_a_record(self):
        self.install()
        self.assertEqual(self.installed(), ["dropped", "kept", "someone-elses"])

    def test_dry_run_moves_nothing_and_writes_no_record(self):
        self.record("kept", "dropped")
        result = self.install(dry_run=True)

        self.assertEqual(self.installed(), ["dropped", "someone-elses", "start-this-up"])
        actions = {r["skill"]: r["action"] for r in result["targets"]["agent"]["retired"]}
        self.assertEqual(actions, {"dropped": "would_retire", "start-this-up": "would_retire"})
        self.assertEqual(
            installer.json.loads(installer.install_record(self.target).read_text())["skills"],
            ["kept", "dropped"],
        )

    def test_malformed_record_is_rejected_before_installing_or_retiring(self):
        record = installer.install_record(self.target)
        record.write_text("{")
        before = self.installed()
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.installed(), before)
        self.assertEqual(record.read_text(), "{")

    def test_cancelled_record_write_restores_added_and_retired_skills(self):
        self.record("kept", "dropped")
        before = self.installed()
        with (
            patch.object(installer, "write_install_record", side_effect=KeyboardInterrupt),
            self.assertRaises(KeyboardInterrupt),
        ):
            self.install()
        self.assertEqual(self.installed(), before)

    def test_failed_record_write_restores_added_and_retired_skills(self):
        self.record("kept", "dropped")
        record = installer.install_record(self.target)
        previous = record.read_bytes()
        before = self.installed()
        with (
            patch.object(installer, "write_install_record", side_effect=OSError("read only")),
            self.assertRaisesRegex(OSError, "read only"),
        ):
            self.install()
        self.assertEqual(self.installed(), before)
        self.assertEqual(record.read_bytes(), previous)

    def test_concurrent_install_cannot_change_the_locked_target(self):
        with installer.ExitStack() as stack:
            installer.lock_install_directory(stack, self.target)
            with self.assertRaisesRegex(RuntimeError, "cannot lock skill installation"):
                self.install()
        self.assertEqual(self.installed(), ["dropped", "someone-elses", "start-this-up"])
        self.assertEqual(self.install()["targets"]["agent"]["skills"][0]["action"], "created")

    def test_failed_install_retires_nothing(self):
        self.record("kept", "dropped")
        with (
            patch.object(installer, "install_skill", side_effect=RuntimeError("boom")),
            self.assertRaisesRegex(RuntimeError, "boom"),
        ):
            self.install()

        self.assertEqual(self.installed(), ["dropped", "someone-elses", "start-this-up"])
        self.assertEqual(
            installer.json.loads(installer.install_record(self.target).read_text())["skills"],
            ["kept", "dropped"],
        )


if __name__ == "__main__":
    unittest.main()
