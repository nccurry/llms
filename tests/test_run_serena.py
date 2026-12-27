"""Verify host selection and SDK failure before Serena starts."""

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


launcher = load_script("run_serena")
setup = load_script("manage_agent_tools")


class SerenaHostSelectionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "checkout"
        self.project.mkdir()
        self.executable = "dotnet.exe" if os.name == "nt" else "dotnet"
        self.shim = self.make_host("mise/shims", direct=False)
        self.direct = self.make_host("system/dotnet")
        self.selected = self.make_host("mise/installs/dotnet/11.0.101")
        environment = {
            "PATH": os.pathsep.join([str(self.shim.parent), str(self.direct.parent)]),
            "MISE_DATA_DIR": str(self.root / "mise"),
        }
        environment_patch = patch.dict(os.environ, environment, clear=True)
        environment_patch.start()
        self.addCleanup(environment_patch.stop)
        home = patch.object(Path, "home", return_value=self.root)
        home.start()
        self.addCleanup(home.stop)

    def make_host(self, relative, *, direct=True, runtime="11.0.0"):
        root = self.root / relative
        root.mkdir(parents=True)
        if direct:
            (root / "host/fxr").mkdir(parents=True)
            (root / "shared/Microsoft.NETCore.App" / runtime).mkdir(parents=True)
        host = root / self.executable
        host.touch()
        host.chmod(0o755)
        return host

    def test_direct_host_wins_over_shim_without_global_json(self):
        with patch.object(launcher.subprocess, "run") as run:
            launcher.configure_dotnet(self.project)
        run.assert_not_called()
        self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(self.direct.parent))

    def test_mise_install_is_used_when_path_has_no_direct_host(self):
        os.environ["PATH"] = str(self.shim.parent)
        (self.project / "global.json").write_text("{}", encoding="utf-8")
        with patch.object(
            launcher, "selects_sdk", side_effect=lambda host, _: host == self.selected
        ):
            launcher.configure_dotnet(self.project)
        self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(self.selected.parent))

    def test_project_checks_use_the_launcher_and_remove_keeps_native_cli(self):
        with (
            patch.object(setup, "installed_version", return_value=setup.tools()["serena"].version),
            patch.object(
                setup.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)
            ) as run,
        ):
            for operation in ("health-check", "index", "remove"):
                with self.subTest(operation=operation):
                    args = ["project", operation, str(self.project)]
                    self.assertEqual(setup.run_tool("serena", args), 0)
                    prefix = (
                        setup.tool_command("serena")
                        if operation == "remove"
                        else setup.serena_launch_command()
                    )
                    self.assertEqual(run.call_args.args[0], [*prefix, *args])

    def test_project_sdk_uses_matching_host_from_mise_install(self):
        older_host = self.make_host("older/dotnet", runtime="8.0.0")
        os.environ["PATH"] = str(older_host.parent) + os.pathsep + os.environ["PATH"]
        (self.project / "global.json").write_text("{}", encoding="utf-8")

        def probe(command, **options):
            self.assertEqual(command[1:], ["--version"])
            self.assertEqual(options["cwd"], self.project)
            self.assertNotEqual(Path(command[0]), self.shim)
            self.assertNotEqual(Path(command[0]), older_host)
            return subprocess.CompletedProcess(command, int(Path(command[0]) != self.selected))

        with patch.object(launcher.subprocess, "run", side_effect=probe) as run:
            launcher.configure_dotnet(self.project)
        self.assertEqual(Path(run.call_args_list[0].args[0][0]), self.direct)
        self.assertEqual(Path(run.call_args.args[0][0]), self.selected)
        self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(self.selected.parent))

    def test_missing_sdk_leaves_path_intact(self):
        (self.project / "global.json").write_text("{}", encoding="utf-8")
        previous_path = os.environ["PATH"]
        failed_probe = subprocess.CompletedProcess([], 1)
        with (
            patch.object(launcher, "dotnet_directories", return_value=iter([self.direct.parent])),
            patch.object(launcher.subprocess, "run", return_value=failed_probe),
            self.assertRaisesRegex(RuntimeError, r"SDK required by global.json.*unavailable"),
        ):
            launcher.configure_dotnet(self.project)
        self.assertEqual(os.environ["PATH"], previous_path)


class InstalledSerenaLauncherTests(unittest.TestCase):
    def test_managed_launch_reports_missing_sdk_from_the_selected_checkout(self):
        tool = setup.tools()["serena"]
        if not setup.uv_python(tool).is_file() or setup.installed_version("serena") != tool.version:
            reason = "the pinned Serena interpreter is missing; run tools:install"
            if os.environ.get("LLMS_REQUIRE_PINNED_TOOLS"):
                self.fail(reason)
            self.skipTest(reason)

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            project = root / "target checkout"
            nested = project / "nested"
            nested.mkdir(parents=True)
            (project / ".git").mkdir()
            (project / "global.json").write_text(
                '{"sdk":{"version":"999.0.100","rollForward":"disable"}}', encoding="utf-8"
            )
            with patch.dict(os.environ, {"SERENA_HOME": str(root / "serena")}):
                server = setup.host_servers(setup.ADAPTERS["codex"])["serena"]
            executable, script, *flags = [server["command"], *server["args"]]
            environment = {
                **os.environ,
                **server["env"],
                "DOTNET_CLI_HOME": str(root / "dotnet"),
            }
            for cwd, arguments in (
                (nested, flags),
                (root, ["--project", str(project)]),
                (root, ["project", "health-check", str(project)]),
                (root, ["project", "index", str(project)]),
            ):
                with self.subTest(cwd=cwd, arguments=arguments):
                    result = subprocess.run(
                        [executable, script, *arguments],
                        cwd=cwd,
                        env=environment,
                        capture_output=True,
                        text=True,
                        timeout=60,
                        check=False,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("SDK required by global.json", result.stderr)
                    self.assertIn(str(project), result.stderr)
