"""Setup tolerates Claude managed-settings failures and preserves other errors."""

import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "manage_agent_tools", ROOT / "scripts/manage_agent_tools.py"
)
assert spec is not None and spec.loader is not None
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)

CLAUDE_WITHOUT_ENVIRONMENT_STEP = setup.ADAPTERS["claude"]._replace(environment_step=None)


class ClientRuntimeTests(unittest.TestCase):
    def test_opencode_checks_each_managed_server_even_on_success(self):
        reply = subprocess.CompletedProcess(
            [], 0, "cq connected\nserena failed: private detail", ""
        )
        with (
            patch.object(setup, "managed_servers", return_value={"cq": {}, "serena": {}}),
            patch.object(subprocess, "run", return_value=reply),
        ):
            warning = setup.client_warnings("opencode", "client")[0]
            self.assertIn("serena", warning)
            self.assertNotIn("private detail", warning)
            reply.stdout = "cq connected\nserena \x1b[90mconnected"
            self.assertEqual(setup.client_warnings("opencode", "client"), [])

    def test_database_version_mismatch(self):
        reply = subprocess.CompletedProcess(
            [], 1, "", "Database is not empty and has no session table"
        )
        with patch.object(subprocess, "run", return_value=reply):
            self.assertIn("v2 database", setup.client_warnings("opencode", "client")[0])

    def test_claude_auth_and_folder_trust_are_independent(self):
        replies = [
            subprocess.CompletedProcess([], 1, '{"loggedIn":false}', ""),
            subprocess.CompletedProcess([], 0, "Not checked (folder not trusted)", ""),
        ]
        with patch.object(subprocess, "run", side_effect=replies):
            warnings = setup.client_warnings("claude", "client")
        self.assertIn("signed out", warnings[0])
        self.assertIn("folder trust", warnings[1])

    def test_claude_keeps_sign_in_warning_when_connection_check_times_out(self):
        replies = [
            subprocess.CompletedProcess([], 1, '{"loggedIn":false}', ""),
            subprocess.TimeoutExpired("client", 20),
        ]
        with patch.object(subprocess, "run", side_effect=replies):
            warnings = setup.client_warnings("claude", "client")
        self.assertIn("signed out", warnings[0])
        self.assertIn("runtime check failed", warnings[1])

    def test_pi_offline_model_discovery_and_timeout(self):
        reply = subprocess.CompletedProcess([], 0, '{"data":{"models":[]}}', "")
        with patch.object(subprocess, "run", return_value=reply) as run:
            self.assertIn("/login", setup.client_warnings("pi", "client")[0])
            self.assertIn("--offline", run.call_args.args[0])
            run.side_effect = subprocess.TimeoutExpired("client", 20)
            self.assertIn("failed", setup.client_warnings("pi", "client")[0])

    def test_opencode_v2_keeps_explicit_protocol(self):
        data: dict[str, Any] = {"mcp": {"serena": {"type": "local", "protocol": "custom"}}}
        with (
            patch.object(Path, "exists", return_value=True),
            patch.object(setup, "read_host_json", return_value=data),
            patch.object(setup.shutil, "which", return_value="opencode"),
            patch.object(setup, "run", return_value="opencode v2.6.7"),
            patch.object(setup, "write_json_config"),
        ):
            setup.merge_opencode_servers(
                setup.OPENCODE, {"serena": {"command": "serena", "args": []}}
            )
        self.assertEqual(data["mcp"]["servers"]["serena"]["protocol"], "custom")


class AgentSetupTests(unittest.TestCase):
    def configure(self, home, error, failing_tool=None):
        def run(command, **kwargs):
            if ("claude-code" in command or command[-2:] == ["--target", "claude"]) and (
                failing_tool is None or Path(command[0]).name == failing_tool
            ):
                raise RuntimeError(error)
            return "installed"

        manifest = {
            "tools": {
                "serena": {"version": "1"},
                "cq": {"version": "1"},
                "gitnexus": {"version": "1", "integration_enabled": False},
            }
        }
        servers = {
            "serena": {"command": "/managed/serena", "args": []},
            "cq": {"command": "/managed/cq", "args": ["serve"]},
        }
        with (
            patch.object(Path, "home", return_value=home),
            patch.object(setup, "TOOLS", home / "tools"),
            patch.object(setup, "manifest", return_value=manifest),
            patch.object(setup, "installed_version", return_value="1"),
            patch.object(setup, "selected_hosts", return_value=("claude", "pi", "opencode")),
            patch.object(setup, "serena_configuration", return_value={}),
            # Claude's settings step is not under test: swap it out on the adapter.
            patch.dict(setup.ADAPTERS, {"claude": CLAUDE_WITHOUT_ENVIRONMENT_STEP}),
            patch.object(setup.shutil, "which", return_value="/managed/claude"),
            patch.object(setup, "tool_command", side_effect=lambda name: [f"/managed/{name}"]),
            patch.object(setup, "host_servers", return_value=servers),
            patch.object(setup, "run", side_effect=run),
        ):
            return setup.configure("all")

    def test_claude_managed_settings_failure_allows_manual_config_and_other_hosts(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            result = self.configure(
                home, "Your organization requires remote managed settings to load"
            )
            self.assertEqual(
                [host["host"] for host in result["hosts"]], ["claude", "pi", "opencode"]
            )
            limitations = result["hosts"][0]["limitations"]
            self.assertEqual(len(limitations), 2)
            self.assertIn("serena setup claude-code failed", limitations[0])
            self.assertIn("cq plugin setup unavailable", limitations[1])
            config = json.loads((home / ".claude.json").read_text())
            self.assertEqual(config["mcpServers"]["serena"]["command"], "/managed/serena")
            self.assertEqual(config["mcpServers"]["cq"]["command"], "/managed/cq")
            self.assertTrue((home / ".config/opencode/opencode.json").is_file())

    def test_unexpected_setup_failures_still_fail(self):
        for tool in ("serena", "cq"):
            with (
                self.subTest(tool=tool),
                tempfile.TemporaryDirectory() as temp,
                self.assertRaisesRegex(RuntimeError, "unexpected failure"),
            ):
                self.configure(Path(temp), "unexpected failure", failing_tool=tool)


class ConfigWriteTests(unittest.TestCase):
    """Writes to agent config keep the owner's other settings and files intact."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        tools = patch.object(setup, "TOOLS", self.root / "tools")
        tools.start()
        self.addCleanup(tools.stop)

    def test_update_through_symlink_keeps_the_link(self):
        target = self.root / "dotfiles/settings.json"
        target.parent.mkdir()
        target.write_text("{}\n")
        link = self.root / "settings.json"
        try:
            link.symlink_to(target)
        except OSError as error:  # Windows needs Developer Mode or admin rights for symlinks.
            self.skipTest(f"cannot create a symlink here: {error}")

        self.assertEqual(setup.update_file(link, '{"a": 1}\n'), "updated")

        self.assertTrue(link.is_symlink())
        self.assertEqual(target.read_text(), '{"a": 1}\n')

    @unittest.skipIf(os.name == "nt", "Windows uses ACLs, checked in test_windows_branches")
    def test_update_drops_group_and_world_write(self):
        path = self.root / "hooks.json"
        path.write_text("{}\n")
        path.chmod(0o664)
        setup.update_file(path, "{}\n")
        self.assertEqual(path.stat().st_mode & 0o777, 0o644)
        path.chmod(0o666)
        setup.update_file(path, '{"a": 1}\n')
        self.assertEqual(path.stat().st_mode & 0o777, 0o644)

    def test_backups_keep_only_recent_runs(self):
        path = self.root / "config.toml"
        path.write_text("x = 1\n")
        with patch.object(setup, "BACKUP_RUNS_KEPT", 2):
            for _ in range(4):
                setup.backup_configuration(path)
        self.assertEqual(len(list((self.root / "tools/config-backups").iterdir())), 2)

    def test_stable_paths_drop_relative_missing_and_temporary_entries(self):
        kept = self.root / "bin"
        kept.mkdir()
        codex_tmp = self.root / ".codex/tmp/arg0"
        codex_tmp.mkdir(parents=True)
        system_tmp = self.root / "systmp/uv-run"
        system_tmp.mkdir(parents=True)
        with (
            patch.object(Path, "home", return_value=self.root),
            patch.object(setup.tempfile, "gettempdir", return_value=str(self.root / "systmp")),
        ):
            self.assertEqual(
                setup.stable_paths(
                    [
                        str(kept),
                        "bin",
                        str(self.root / "gone"),
                        str(codex_tmp),
                        str(system_tmp),
                        str(kept),
                    ]
                ),
                [str(kept)],
            )

    def test_restore_servers_keeps_edits_made_during_setup(self):
        path = self.root / ".claude.json"
        path.write_text(json.dumps({"mcpServers": {"mine": {"command": "a"}}}))
        snapshot = setup.snapshot_configs({path})
        # An installer replaces the servers while the host saves other state.
        path.write_text(
            json.dumps({"mcpServers": {"gitnexus": {"command": "npx"}}, "projects": {"p": 1}})
        )

        setup.restore_servers(snapshot, setup.ADAPTERS["claude"])

        self.assertEqual(
            json.loads(path.read_text()),
            {"mcpServers": {"mine": {"command": "a"}}, "projects": {"p": 1}},
        )

    def test_serena_registration_preserves_unrelated_codex_server_on_success_or_failure(self):
        path = self.root / "config.toml"
        adapter = setup.CODEX._replace(config_path=lambda: path)
        original = '[mcp_servers.docs]\ntype = "http"\nurl = "https://example.invalid"\n'

        def register(command, **kwargs):
            path.write_text(original.replace('type = "http"\n', ""))
            if fails:
                raise RuntimeError("client not found or not functional")
            return "registered"

        for fails in (False, True):
            path.write_text(original)
            limitations = []
            with (
                patch.object(setup, "run", side_effect=register),
                patch.object(setup, "private_permissions"),
                patch.object(setup, "tool_command", return_value=["serena"]),
            ):
                setup.register_serena(adapter, [], limitations)
            self.assertEqual(bool(limitations), fails)
            self.assertEqual(path.read_text(), original)

    def test_restore_servers_on_codex_toml_keeps_comments(self):
        path = self.root / "config.toml"
        path.write_text('# mine\nmodel = "x"\n\n[mcp_servers.mine]\ncommand = "a"\n')
        snapshot = setup.snapshot_configs({path})
        path.write_text('# mine\nmodel = "y"\n\n[mcp_servers.cq]\ncommand = "cq"\n')

        setup.restore_servers(snapshot, setup.ADAPTERS["codex"])

        text = path.read_text()
        self.assertIn("# mine", text)
        self.assertIn('model = "y"', text)
        self.assertIn("[mcp_servers.mine]", text)
        self.assertNotIn("cq", text)

    def test_restore_servers_removes_a_server_only_file_it_created(self):
        created = self.root / "opencode.json"
        kept = self.root / "config.json"
        snapshot = setup.snapshot_configs({created, kept})
        created.write_text(json.dumps({"$schema": "s", "mcp": {"cq": {}}}))
        kept.write_text(json.dumps({"theme": "dark", "mcp": {"cq": {}}}))

        setup.restore_servers(snapshot, setup.ADAPTERS["opencode"])

        self.assertFalse(created.exists())
        self.assertEqual(json.loads(kept.read_text()), {"theme": "dark"})

    def test_claude_environment_path_is_rebuilt_not_extended(self):
        home = self.root / "home"
        (home / ".claude").mkdir(parents=True)
        settings = home / ".claude/settings.json"
        settings.write_text(json.dumps({"env": {"PATH": "/stale/dir", "KEEP": "1"}}))
        with (
            patch.object(Path, "home", return_value=home),
            # Keep the rest of the environment: Windows PowerShell cannot start without SystemRoot.
            patch.object(setup, "tool_env", return_value={**os.environ, "PATH": "/usr/bin"}),
        ):
            setup.configure_claude_environment()
        self.assertEqual(
            json.loads(settings.read_text())["env"],
            {"PATH": "/usr/bin", "KEEP": "1", "CQ_ADDR": ""},
        )


class HookTests(unittest.TestCase):
    """Managed hooks replace their own entries and leave the owner's alone."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        (self.home / ".claude").mkdir()
        self.settings = self.home / ".claude/settings.json"
        for patcher in (
            patch.object(Path, "home", return_value=self.home),
            patch.object(setup, "TOOLS", self.home / "tools"),
            patch.object(setup, "node_command", return_value="/managed/node"),
            patch.object(
                setup,
                "tool_command",
                side_effect=lambda name: ["/managed/node", f"/managed/{name}.js"],
            ),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def events(self):
        hooks = json.loads(self.settings.read_text())["hooks"]
        return {
            event: [
                (group.get("matcher"), hook.get("args", [hook["command"]])[0])
                for group in groups
                for hook in group["hooks"]
            ]
            for event, groups in hooks.items()
        }

    def test_serena_hooks_are_added_once_beside_owner_hooks(self):
        owner = {"type": "command", "command": "/home/me/sync.sh"}
        self.settings.write_text(
            json.dumps({"hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [owner]}]}})
        )

        self.assertEqual(setup.configure_serena_hooks(setup.ADAPTERS["claude"]), "updated")
        self.assertEqual(setup.configure_serena_hooks(setup.ADAPTERS["claude"]), "unchanged")

        self.assertEqual(
            self.events(),
            {
                "PreToolUse": [("Edit", "/home/me/sync.sh"), (None, "remind")],
                "SessionStart": [("startup|resume|clear|compact", "activate")],
                "SessionEnd": [(None, "cleanup")],
            },
        )

    def test_gitnexus_search_hook_is_dropped_and_commit_hook_kept_once(self):
        script = (self.home / ".claude/hooks/gitnexus/gitnexus-hook.cjs").as_posix()
        shell_form = {"type": "command", "command": f"node {script}"}
        exec_form = {"type": "command", "command": "node", "args": [script]}
        self.settings.write_text(
            json.dumps(
                {
                    "hooks": {
                        "PreToolUse": [{"matcher": "Grep|Glob|Bash", "hooks": [shell_form]}],
                        "PostToolUse": [{"matcher": "Bash", "hooks": [shell_form, exec_form]}],
                    }
                }
            )
        )

        setup.configure_gitnexus_hooks(setup.ADAPTERS["claude"])

        hooks = json.loads(self.settings.read_text())["hooks"]
        self.assertEqual(hooks["PreToolUse"], [])
        [post] = hooks["PostToolUse"]
        self.assertEqual(len(post["hooks"]), 1)
        self.assertEqual(post["hooks"][0]["command"], "/managed/node")


class DoctorTests(unittest.TestCase):
    def test_serena_uses_launcher_path_and_can_fall_back_to_pinned_pwsh(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(setup, "ROOT", Path(folder)),
            patch.object(setup, "required_tool_paths", return_value=set()),
        ):
            root = Path(folder)
            (root / "lint").mkdir()
            (root / "lint/mise.toml").write_text('[tools]\npowershell = "7.6.10"')
            path = root / "profile"
            path.mkdir()
            env = {"env": {"PATH": str(path)}}
            check = setup.server_environment_problems
            args = (setup.CODEX, root / "config.toml", "serena", env)
            self.assertIn("pwsh", check(*args, env)[0])
            pinned = root / ".tools/lint-mise/data/installs/powershell/7.6.10"
            pinned.mkdir(parents=True)
            binary = pinned / ("pwsh.exe" if os.name == "nt" else "pwsh")
            binary.touch(mode=0o755)
            actual = setup.serena_path(str(path))
            self.assertIn(str(pinned), actual.split(os.pathsep))
            self.assertEqual(check(*args, {"env": {"PATH": actual}}), [])
            self.assertEqual(setup.serena_path(actual), actual)

    def test_hook_review_includes_modified_disabled_and_unavailable(self):
        hooks = [
            {
                "source": "user",
                "eventName": event,
                "enabled": True,
                "trustStatus": "trusted",
                "command": setup.serena_hook(setup.CODEX, action)["command"],
            }
            for event, _, action in setup.CODEX.serena_hooks
        ]
        launch = {"command": "node reminder", "commandWindows": "powershell encoded"}
        hooks.append(
            {
                "source": "user",
                "eventName": "PostToolUse",
                "enabled": True,
                "trustStatus": "trusted",
                "command": launch["commandWindows" if os.name == "nt" else "command"],
            }
        )
        with (
            patch.object(setup, "gitnexus_hook_launch", return_value=launch),
            patch.object(setup, "codex_hooks", return_value=hooks) as inspect,
        ):
            self.assertEqual(setup.codex_hook_warnings("codex"), [])
            hooks[0]["trustStatus"] = "untrusted"
            hooks[1]["enabled"] = False
            hooks[-1]["trustStatus"] = "modified"
            warning = setup.codex_hook_warnings("codex")[0]
            for value in ("/hooks", "untrusted", "disabled", "PostToolUse (modified)"):
                self.assertIn(value, warning)
            hooks.clear()
            self.assertIn("missing", setup.codex_hook_warnings("codex")[0])
            inspect.side_effect = OSError()
            self.assertIn("could not be checked", setup.codex_hook_warnings("codex")[0])

    def test_host_problems_name_the_server_and_file(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            config = home / ".claude.json"
            config.write_text(
                json.dumps({"mcpServers": {"serena": {"command": "/old/serena", "args": []}}})
            )
            servers = {
                "serena": {"command": "/managed/serena", "args": []},
                "cq": {"command": "/managed/cq", "args": []},
            }
            with (
                patch.object(Path, "home", return_value=home),
                patch.object(setup, "TOOLS", home / "tools"),
                patch.object(setup, "host_servers", return_value=servers),
                patch.object(setup, "required_tool_paths", return_value=set()),
                patch.object(setup, "claude_plugin_enabled", return_value=False),
                patch.object(setup, "configure_serena_hooks", return_value="unchanged"),
            ):
                reasons = setup.host_problems("claude")
        self.assertEqual(
            reasons,
            [
                f"serena server in {config} runs a different command",
                f"cq server missing from {config}",
            ],
        )
