#!/usr/bin/env python3
"""Install pinned agent tools and configure their user-level integrations."""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.util
import io
import json
import os
import platform
import re
import shlex
import shutil
import stat
import subprocess
import tarfile
import tempfile
import threading
import time
import tomllib
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Callable, Mapping
from contextlib import suppress
from pathlib import Path
from types import MappingProxyType
from typing import Any, NamedTuple, Protocol, cast

ROOT = Path(__file__).resolve().parents[1]


def user_data_home() -> Path:
    """Return the per-user data folder that mise and uv also use."""
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")


# Agents use these tools in every repository, so they live outside this checkout.
TOOLS = user_data_home() / "agent-tools"
# The scripts that agent configuration starts; tools:install copies them out of the checkout.
LAUNCHER_FILES = (
    "run_serena.py",
    "run_gitnexus.mjs",
    "run_gitnexus_hook.mjs",
    "quote_powershell.mjs",
)


BACKUP_RUNS_KEPT = 60


JSONC_PENDING = "would merge JSONC after tools:install; source validation pending"


MANAGED_SETTINGS_ERROR = "requires remote managed settings"


REMOTE_SERVER_FIELDS = (
    "url",
    "headers",
    "headersHelper",
    "http_headers",
    "env_http_headers",
    "bearer_token_env_var",
    "oauth",
)


MANIFEST = ROOT / "agent-dependencies.json"

NPM_RUNNERS = ("native", "node")

# Names that become file names or command arguments stay plain: no separators, drive letters or
# leading dashes, so a manifest entry cannot reach outside TOOLS or add an option.
PLAIN_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
PACKAGE_NAME = re.compile(r"^(@[A-Za-z0-9][A-Za-z0-9._-]*/)?[A-Za-z0-9][A-Za-z0-9._-]*$")
VERSION_TEXT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+!-]*$")
GITHUB_REPOSITORY = re.compile(
    r"https://github\.com/[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*/?"
)
RELEASE_TAG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(/[A-Za-z0-9][A-Za-z0-9._-]*)*")
PLAIN_RULE = (
    "must be a plain name: letters, digits, '.', '_' and '-', starting with a letter or digit"
)


class ManifestError(ValueError):
    """agent-dependencies.json is invalid; the message names the entry and field."""


class Tool(NamedTuple):
    """One validated entry of `tools` in agent-dependencies.json."""

    name: str
    version: str
    installer: str
    bin: str  # the main program the tool installs
    extra_bins: tuple[str, ...]  # other programs it installs; informational
    package: str = ""  # uv and npm: the package name
    python: str = ""  # uv: the Python version of its environment
    dependency_overrides: Mapping[str, str] = MappingProxyType({})  # uv: package -> pinned version
    runs_with: str = ""  # npm: native or node
    entry: str = ""  # npm run with node: the script inside the package
    source: str = ""  # github-release: the repository URL
    release: str = ""  # github-release: the download folder of the pinned tag
    checksums: Mapping[str, str] = MappingProxyType({})  # github-release: asset -> SHA-256


def manifest_error(name: str, field: str, rule: str) -> ManifestError:
    return ManifestError(f"agent-dependencies.json tools.{name}.{field} {rule}")


def is_plain(value: object, pattern: re.Pattern[str] = PLAIN_NAME) -> bool:
    return isinstance(value, str) and bool(pattern.fullmatch(value)) and ".." not in value


def is_relative_path(value: object) -> bool:
    """Tell whether the value is a file path inside a folder.

    No root, drive, backslash or `..`, and no part that is only dots and spaces or that ends in
    a dot or space, because Windows trims those.
    """
    return (
        isinstance(value, str)
        and bool(value)
        and value.isprintable()
        and not value.startswith("/")
        and "\\" not in value
        and ":" not in value
        and all(part.strip(" .") and part == part.rstrip(" .") for part in value.split("/"))
    )


def plain_field(
    name: str,
    spec: dict[str, Any],
    field: str,
    pattern: re.Pattern[str] = PLAIN_NAME,
    rule: str = PLAIN_RULE,
) -> str:
    value = spec.get(field)
    if not isinstance(value, str) or not is_plain(value, pattern):
        raise manifest_error(name, field, rule)
    return value


def uv_fields(name: str, spec: dict[str, Any], version: str) -> dict[str, Any]:
    overrides = spec.get("dependency_overrides", {})
    valid = isinstance(overrides, dict) and all(
        is_plain(package, PACKAGE_NAME) and is_plain(pinned, VERSION_TEXT)
        for package, pinned in cast("dict[object, object]", overrides).items()
    )
    if not valid:
        raise manifest_error(name, "dependency_overrides", "must map package names to versions")
    return {
        "package": plain_field(name, spec, "package", PACKAGE_NAME, "must be a package name"),
        "python": plain_field(
            name, spec, "python", VERSION_TEXT, "must be a Python version such as 3.13"
        ),
        "dependency_overrides": cast("dict[str, str]", overrides),
    }


def npm_fields(name: str, spec: dict[str, Any], version: str) -> dict[str, Any]:
    runs_with = spec.get("runs_with")
    if runs_with not in NPM_RUNNERS:
        raise manifest_error(name, "runs_with", "must be one of " + ", ".join(NPM_RUNNERS))
    entry = spec.get("entry", "")
    if runs_with == "node" and not is_relative_path(entry):
        raise manifest_error(
            name, "entry", "must be a path inside the package when runs_with is node"
        )
    return {
        "package": plain_field(name, spec, "package", PACKAGE_NAME, "must be a package name"),
        "runs_with": runs_with,
        "entry": entry,
    }


def release_fields(name: str, spec: dict[str, Any], version: str) -> dict[str, Any]:
    source = spec.get("source")
    if not isinstance(source, str) or not GITHUB_REPOSITORY.fullmatch(source):
        raise manifest_error(
            name, "source", "must be a GitHub repository URL when installer is github-release"
        )
    release = spec.get("release")
    prefix = source.rstrip("/") + "/releases/download/"
    tag = release.removeprefix(prefix) if isinstance(release, str) else ""
    if not (
        isinstance(release, str)
        and release.startswith(prefix)
        and is_plain(tag, RELEASE_TAG)
        and tag.endswith(version)
        and len(tag) > len(version)
    ):
        raise manifest_error(
            name,
            "release",
            "must be <source>/releases/download/<tag>, with the tag ending in the version",
        )
    checksums = spec.get("checksums")
    if not isinstance(checksums, dict) or not all(
        isinstance(asset, str) and isinstance(digest, str)
        for asset, digest in cast("dict[object, object]", checksums).items()
    ):
        raise manifest_error(name, "checksums", "must map asset names to SHA-256 checksums")
    return {
        "source": source,
        "release": release,
        "checksums": cast("dict[str, str]", checksums),
    }


def parse_tool(name: str, entry: object) -> Tool:
    """Check one manifest entry and return it as a typed record."""
    if not is_plain(name) or not isinstance(entry, dict):
        raise ManifestError(
            f"agent-dependencies.json tools.{name} must be a plain name and an object"
        )
    spec = cast("dict[str, Any]", entry)
    installer = spec.get("installer")
    if not isinstance(installer, str) or installer not in INSTALLERS:
        raise manifest_error(name, "installer", "must be one of " + ", ".join(INSTALLERS))
    version = plain_field(name, spec, "version", VERSION_TEXT, "must be a version")
    extra = spec.get("extra_bins", [])
    if not isinstance(extra, list) or not all(
        is_plain(item) for item in cast("list[object]", extra)
    ):
        raise manifest_error(name, "extra_bins", "must be a list of plain names")
    if installer != "npm":
        for field in ("runs_with", "entry"):
            if field in spec:
                raise manifest_error(name, field, "is only for tools whose installer is npm")
    return Tool(
        name=name,
        version=version,
        installer=installer,
        bin=plain_field(name, spec, "bin"),
        extra_bins=tuple(cast("list[str]", extra)),
        **INSTALLERS[installer].fields(name, spec, version),
    )


def parse_tools(data: dict[str, Any]) -> dict[str, Tool]:
    tools = data.get("tools")
    if not isinstance(tools, dict):
        raise ManifestError("agent-dependencies.json tools must be an object")
    return {
        name: parse_tool(name, entry) for name, entry in cast("dict[str, object]", tools).items()
    }


def manifest() -> dict[str, Any]:
    """Read agent-dependencies.json, stopping with a ManifestError if any tool entry is invalid."""
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or cast("dict[str, Any]", data).get("schema_version") != 1:
        raise ManifestError("Unsupported agent-dependencies.json schema")
    document = cast("dict[str, Any]", data)
    parse_tools(document)
    return document


def tools() -> dict[str, Tool]:
    """Return the manifest's tools as typed records, in manifest order."""
    return parse_tools(manifest())


def uv_directories() -> dict[str, str]:
    """Return uv's default per-user folders, written out to replace older configured values."""
    if os.name == "nt":
        python = Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / "uv/python"
        cache = user_data_home() / "uv/cache"
    else:
        python = user_data_home() / "uv/python"
        cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "uv"
    return {"UV_PYTHON_INSTALL_DIR": str(python), "UV_CACHE_DIR": str(cache)}


def tool_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        UV_TOOL_DIR=str(TOOLS / "uv"),
        UV_TOOL_BIN_DIR=str(TOOLS / "bin"),
        **uv_directories(),
        npm_config_cache=str(TOOLS / "npm-cache"),
        # The committed lock must resolve from the public registry only.
        npm_config_userconfig=os.devnull,
        npm_config_registry="https://registry.npmjs.org/",
        GITNEXUS_STORAGE_ROOT=str(TOOLS / "gitnexus-indexes"),
        CQ_ADDR="",
        # Embeddings are off, so skip onnxruntime's unverified CUDA download,
        # and keep npm installs from sending Scarf install telemetry.
        ONNXRUNTIME_NODE_INSTALL="skip",
        SCARF_ANALYTICS="false",
    )
    env.pop("GITNEXUS_STORAGE_PATH", None)
    paths = [str(TOOLS / "bin")]
    receipt = TOOLS / "runtime.json"
    runtime: dict[str, Any] = (
        json.loads(receipt.read_text(encoding="utf-8")) if receipt.is_file() else {}
    )
    for name in ("node", "uv", "task"):
        executable = runtime.get(name) or shutil.which(name)
        if executable:
            paths.append(str(Path(executable).parent))
    if os.name == "nt":
        paths.append(str(Path(env.get("SystemRoot", "C:/Windows")) / "System32"))
    # uv's isolated interpreter prepends a temporary Scripts/bin directory.
    # Host configuration must not retain that short-lived invocation path.
    inherited = env.get("LLMS_ORIGINAL_PATH", env.get("PATH", ""))
    env["PATH"] = os.pathsep.join(stable_paths(paths + inherited.split(os.pathsep)))
    return env


def stable_paths(entries: list[str]) -> list[str]:
    """Keep absolute, existing, non-temporary directories once each, in order."""
    temporary_roots = [
        os.path.normcase(os.path.realpath(root))
        for root in (tempfile.gettempdir(), Path.home() / ".codex/tmp")
    ]
    seen: set[str] = set()
    kept: list[str] = []
    for entry in entries:
        key = os.path.normcase(os.path.normpath(entry))
        real = os.path.normcase(os.path.realpath(entry)) if entry else ""
        if (
            not entry
            or key in seen
            or not os.path.isabs(entry)
            or not os.path.isdir(entry)
            or any(real == root or real.startswith(root + os.sep) for root in temporary_roots)
        ):
            continue
        kept.append(entry)
        seen.add(key)
    return kept


def run(
    args: list[str],
    *,
    timeout: int = 600,
    cwd: Path | None = None,
    input_text: str | None = None,
) -> str:
    result = subprocess.run(  # noqa: S603 - args are fixed tool commands built by this script
        args,
        check=False,
        cwd=cwd,
        env=tool_env(),
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(
            f"{Path(args[0]).name} exited {result.returncode}: {result.stdout[-5000:]}"
        )
    return result.stdout.strip()


def node_command() -> str:
    receipt = TOOLS / "runtime.json"
    if receipt.is_file():
        recorded = json.loads(receipt.read_text(encoding="utf-8")).get("node")
        if recorded and Path(recorded).is_file():
            return recorded
    command = shutil.which("node")
    if not command:
        raise RuntimeError("Node is missing. Run ./bootstrap.sh deps:install first.")
    return command


def npm_command() -> list[str]:
    node = Path(node_command()).resolve()
    candidates = [
        node.parent / "node_modules/npm/bin/npm-cli.js",
        node.parent.parent / "lib/node_modules/npm/bin/npm-cli.js",
    ]
    for path in candidates:
        if path.is_file():
            return [str(node), str(path)]
    raise RuntimeError("The selected Node installation does not contain npm.")


# ---- Tools: each manifest entry names its installer. An installer is a record of functions
# that build the install command, the command that runs the tool, and the version lookups.


def bin_path(binary: str) -> Path:
    return TOOLS / "bin" / (binary + (".exe" if os.name == "nt" else ""))


def never_stale(tool: Tool) -> bool:
    return False


def no_problems(tool: Tool) -> list[str]:
    return []


def no_locks(group: list[Tool]) -> list[dict[str, Any]]:
    return []


def command_of(tool: Tool) -> list[str]:
    return INSTALLERS[tool.installer].command(tool)


def version_from_command(tool: Tool) -> str | None:
    """Ask the tool for its version with `--version`; None when the output has none."""
    output = run([*command_of(tool), "--version"], timeout=30)
    match = re.search(r"\d+\.\d+\.\d+", output)
    return match.group() if match else None


class Installer(NamedTuple):
    """What differs between the ways a tool can be installed."""

    fields: Callable[[str, dict[str, Any], str], dict[str, Any]]  # check this type's own fields
    command: Callable[[Tool], list[str]]  # the command that runs the tool
    install: Callable[[Tool], None]  # install the pinned version
    latest_version: Callable[[Tool], str]  # look up the newest published version (network)
    installed_version: Callable[[Tool], str | None] = version_from_command
    # True when the right version is installed but something it depends on is not.
    is_stale: Callable[[Tool], bool] = never_stale
    # What is wrong with the installed tool beyond its version, as doctor messages.
    problems: Callable[[Tool], list[str]] = no_problems
    # Write the committed lock for the tools of this type (`tools:lock`).
    lock: Callable[[list[Tool]], list[dict[str, Any]]] = no_locks
    # One install covers every tool of this type, so one run installs them all.
    shared_install: bool = False


# ---- uv: a Python package in its own environment, made by `uv tool install`


def uv_python(tool: Tool) -> Path:
    """Return the Python of the tool's own environment."""
    return TOOLS / "uv" / tool.package / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def required_uv() -> str:
    uv = shutil.which("uv")
    if not uv:
        raise RuntimeError("uv is missing. Run ./bootstrap.sh deps:install first.")
    return uv


def constraints_source(tool: Tool) -> Path:
    """Return the committed constraints file that `tools:lock` writes for a uv tool."""
    return ROOT / f"agent-tools/{tool.name}-constraints.txt"


def overrides_file(tool: Tool) -> Path:
    path = TOOLS / f"{tool.name}-overrides.txt"
    update_file(
        path,
        "".join(
            f"{package}=={version}\n" for package, version in tool.dependency_overrides.items()
        ),
    )
    return path


def constraints_current(tool: Tool) -> bool:
    installed = TOOLS / f"{tool.name}-constraints.txt"
    source = constraints_source(tool)
    return not source.is_file() or (
        installed.is_file() and installed.read_bytes() == source.read_bytes()
    )


def override_versions(tool: Tool) -> dict[str, str]:
    """Read the versions of the `dependency_overrides` packages now installed."""
    if not tool.dependency_overrides:
        return {}
    code = (
        "import importlib.metadata as m, json; print(json.dumps({p:m.version(p) for p in "
        + repr(list(tool.dependency_overrides))
        + "}))"
    )
    try:
        return json.loads(run([str(uv_python(tool)), "-c", code], timeout=20))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        return {}


def overrides_problems(tool: Tool) -> list[str]:
    if override_versions(tool) == tool.dependency_overrides:
        return []
    return [
        f"{tool.name}'s pinned security patches (dependency_overrides in "
        "agent-dependencies.json) are not installed; run ./bootstrap.sh tools:install"
    ]


def bin_command(tool: Tool) -> list[str]:
    return [str(bin_path(tool.bin))]


def uv_installed_version(tool: Tool) -> str | None:
    return run(
        [
            str(uv_python(tool)),
            "-c",
            "import sys, importlib.metadata as m; print(m.version(sys.argv[1]))",
            tool.package,
        ],
        timeout=20,
    )


def uv_is_stale(tool: Tool) -> bool:
    return bool(overrides_problems(tool)) or not constraints_current(tool)


def uv_install(tool: Tool) -> None:
    command = [
        required_uv(),
        "tool",
        "install",
        "--python",
        tool.python,
        "--force",
        f"{tool.package}=={tool.version}",
        "--overrides",
        str(overrides_file(tool)),
    ]
    source = constraints_source(tool)
    if source.is_file():
        command.extend(["--constraints", str(source)])
    run(command)
    if source.is_file():
        update_file(TOOLS / f"{tool.name}-constraints.txt", source.read_text(encoding="utf-8"))


def uv_latest_version(tool: Tool) -> str:
    return json.loads(download(f"https://pypi.org/pypi/{tool.package}/json"))["info"]["version"]


def lock_uv_tool(tool: Tool) -> dict[str, Any]:
    """Resolve a uv tool's whole dependency tree once, for every platform."""
    uv = required_uv()
    source = constraints_source(tool)
    with tempfile.TemporaryDirectory(prefix=f"llms-{tool.name}-lock-") as workspace:
        output = Path(workspace) / "constraints.txt"
        run(
            [
                uv,
                "pip",
                "compile",
                "-",
                "--universal",
                "--python-version",
                tool.python,
                "--overrides",
                str(overrides_file(tool)),
                "--no-header",
                "--no-annotate",
                "--output-file",
                str(output),
            ],
            input_text=f"{tool.package}=={tool.version}\n",
        )
        action = update_file(source, output.read_text(encoding="utf-8"))
    return {"lockfile": str(source), "action": action}


def lock_uv_tools(group: list[Tool]) -> list[dict[str, Any]]:
    return [lock_uv_tool(tool) for tool in group]


# ---- npm: packages in one shared folder, installed together from the committed lock


def tools_with(installer: str) -> list[Tool]:
    return [tool for tool in tools().values() if tool.installer == installer]


def npm_package() -> dict[str, Any]:
    package = {
        "name": "llms-agent-tools",
        "version": "0.0.0",
        "private": True,
        "dependencies": {tool.package: tool.version for tool in tools_with("npm")},
    }
    if overrides := manifest().get("npm_overrides"):
        package["overrides"] = overrides
    return package


def npm_lock_current() -> bool:
    source = ROOT / "agent-tools/package-lock.json"
    installed = TOOLS / "npm/package-lock.json"
    package = TOOLS / "npm/package.json"
    return (
        source.is_file()
        and installed.is_file()
        and package.is_file()
        and source.read_bytes() == installed.read_bytes()
        and json.loads(package.read_text(encoding="utf-8")) == npm_package()
    )


def install_npm_tools(tool: Tool) -> None:
    source = ROOT / "agent-tools/package-lock.json"
    lock_text = source.read_text(encoding="utf-8")
    lock = json.loads(lock_text)
    package = npm_package()
    if lock.get("packages", {}).get("", {}).get("dependencies") != package["dependencies"]:
        raise RuntimeError("npm lock does not match the declared tool pins; run task tools:lock")

    TOOLS.mkdir(parents=True, exist_ok=True)
    destination = TOOLS / "npm"
    with tempfile.TemporaryDirectory(prefix=".npm-install-", dir=TOOLS) as workspace:
        staged = Path(workspace) / "npm"
        staged.mkdir()
        (staged / "package.json").write_text(json.dumps(package, indent=2) + "\n", encoding="utf-8")
        (staged / "package-lock.json").write_text(lock_text, encoding="utf-8")
        run(
            [*npm_command(), "ci", "--prefix", str(staged), "--no-audit", "--no-fund"],
            timeout=1200,
        )
        previous = None
        if destination.exists():
            previous = Path(tempfile.mkdtemp(prefix="npm-backup-", dir=TOOLS)) / "npm"
            destination.rename(previous)
        try:
            staged.rename(destination)
        except BaseException:
            if previous is not None and not destination.exists():
                previous.rename(destination)
            raise
        if previous is not None:
            # Windows can keep files in the retired tree open while agents exit.
            with suppress(OSError):
                shutil.rmtree(previous.parent)


def lock_npm_tools(group: list[Tool]) -> list[dict[str, Any]]:
    if not group:
        return []
    with tempfile.TemporaryDirectory(prefix="llms-npm-lock-") as workspace:
        path = Path(workspace)
        (path / "package.json").write_text(json.dumps(npm_package()), encoding="utf-8")
        destination = ROOT / "agent-tools/package-lock.json"
        if destination.exists():
            shutil.copyfile(destination, path / "package-lock.json")
        run(
            [
                *npm_command(),
                "install",
                "--package-lock-only",
                "--ignore-scripts",
                "--prefix",
                str(path),
                "--no-audit",
                "--no-fund",
            ]
        )
        action = update_file(destination, (path / "package-lock.json").read_text(encoding="utf-8"))
    return [{"lockfile": str(destination), "action": action}]


def npm_command_for(tool: Tool) -> list[str]:
    package_root = TOOLS / "npm/node_modules" / tool.package
    metadata_path = package_root / "package.json"
    if metadata_path.is_file():
        bins = json.loads(metadata_path.read_text(encoding="utf-8"))["bin"]
        entry = bins if isinstance(bins, str) else bins[tool.bin]
    else:
        # The manifest's entry point lets a fresh-machine preview describe absent tools.
        entry = tool.entry if tool.runs_with == "node" else tool.bin
    path = package_root / entry
    if tool.runs_with == "native":
        return [str(path.with_suffix(".exe") if os.name == "nt" else path)]
    return [node_command(), str(path)]


def npm_stale(tool: Tool) -> bool:
    return not npm_lock_current()


def npm_latest_version(tool: Tool) -> str:
    return json.loads(download(f"https://registry.npmjs.org/{tool.package}/latest"))["version"]


# ---- github-release: an archive from a GitHub release, checked against the manifest's SHA-256

RELEASE_SYSTEMS = {"Windows": "Windows", "Linux": "Linux", "Darwin": "Darwin"}
RELEASE_MACHINES = {
    "amd64": "x86_64",
    "x86_64": "x86_64",
    "arm64": "arm64",
    "aarch64": "arm64",
}


def release_executable(payload: bytes, system: str, binary: str, name: str) -> bytes:
    """Return the one executable inside a release archive (.zip on Windows, .tar.gz elsewhere)."""
    if system == "Windows":
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            files = [member for member in archive.namelist() if Path(member).name == binary]
            if len(files) != 1:
                raise RuntimeError(f"{name} archive must contain exactly one executable")
            return archive.read(files[0])
    with tarfile.open(fileobj=io.BytesIO(payload)) as tar:
        members = [
            member
            for member in tar.getmembers()
            if member.isfile() and Path(member.name).name == binary
        ]
        if len(members) != 1:
            raise RuntimeError(f"{name} archive must contain exactly one executable")
        stream = tar.extractfile(members[0])
        if stream is None:
            raise RuntimeError(f"{name} archive executable could not be read")
        return stream.read()


def release_install(tool: Tool) -> None:
    system = RELEASE_SYSTEMS[platform.system()]
    machine = RELEASE_MACHINES[platform.machine().lower()]
    asset = f"{tool.bin}_{system}_{machine}.{'zip' if system == 'Windows' else 'tar.gz'}"
    payload = download(f"{tool.release}/{asset}")
    if hashlib.sha256(payload).hexdigest() != tool.checksums[asset]:
        raise RuntimeError(f"{tool.name} release checksum mismatch: {asset}")
    binary = tool.bin + (".exe" if system == "Windows" else "")
    executable = release_executable(payload, system, binary, tool.name)
    destination = TOOLS / "bin" / binary
    destination.parent.mkdir(parents=True, exist_ok=True)
    staged = destination.with_suffix(".new")
    staged.write_bytes(executable)
    staged.chmod(0o755)
    staged.replace(destination)


def release_latest_version(tool: Tool) -> str:
    """Find the newest stable release, whose tag is the pinned tag with its version swapped."""
    repository = urllib.parse.urlparse(tool.source).path.strip("/")
    prefix = tool.release.partition("/download/")[2].removesuffix(tool.version)
    releases = json.loads(
        download(f"https://api.github.com/repos/{repository}/releases?per_page=30")
    )
    for release in releases:
        if release["tag_name"].startswith(prefix) and not release["prerelease"]:
            return release["tag_name"].removeprefix(prefix)
    raise RuntimeError(f"{tool.name}: no stable release with a tag starting {prefix!r} was found")


INSTALLERS: dict[str, Installer] = {
    "uv": Installer(
        fields=uv_fields,
        command=bin_command,
        install=uv_install,
        latest_version=uv_latest_version,
        installed_version=uv_installed_version,
        is_stale=uv_is_stale,
        problems=overrides_problems,
        lock=lock_uv_tools,
    ),
    "npm": Installer(
        fields=npm_fields,
        command=npm_command_for,
        install=install_npm_tools,
        latest_version=npm_latest_version,
        is_stale=npm_stale,
        lock=lock_npm_tools,
        shared_install=True,
    ),
    "github-release": Installer(
        fields=release_fields,
        command=bin_command,
        install=release_install,
        latest_version=release_latest_version,
    ),
}


def tool_command(name: str) -> list[str]:
    return command_of(tools()[name])


def node_script(name: str) -> str:
    """Return the script of a tool that runs with Node, for launchers that supply Node."""
    _, *script = tool_command(name)
    if len(script) != 1:
        raise RuntimeError(f"{name} does not run with Node, so it has no script to launch")
    return script[0]


def installed_version(name: str) -> str | None:
    try:
        tool = tools()[name]
        return INSTALLERS[tool.installer].installed_version(tool)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyError):
        return None


def latest_version(name: str) -> str:
    tool = tools()[name]
    return INSTALLERS[tool.installer].latest_version(tool)


def download(url: str) -> bytes:
    if urllib.parse.urlparse(url).scheme != "https":
        raise ValueError(f"refusing to download a non-https URL: {url}")
    request = urllib.request.Request(  # noqa: S310 - https is checked above
        url, headers={"User-Agent": "llms-bootstrap"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 - https is checked above
        return response.read()


def link_directory(link: Path, target: Path) -> None:
    """Point link at target. Windows gets a junction, which needs no special rights."""
    if link.is_dir() and link.resolve() == target.resolve():
        return
    link.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        if os.path.lexists(link):
            link.rmdir()
        run(["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(target)], timeout=30)
        return
    staged = link.with_name(f".{link.name}-{os.getpid()}")
    staged.symlink_to(target, target_is_directory=True)
    staged.replace(link)


def launcher(name: str) -> Path:
    return TOOLS / "launchers" / name


def runtime_link(name: str) -> Path:
    """Return the folder of a program mise installed, at a path that no update changes."""
    return TOOLS / "runtime" / name


def install_launchers() -> None:
    for name in LAUNCHER_FILES:
        source = ROOT / "scripts" / name
        update_file(launcher(name), source.read_text(encoding="utf-8"))


def link_powershell() -> None:
    """Link the PowerShell that lint/mise.toml pins, when mise has installed it."""
    pins = ROOT / "lint/mise.toml"
    if not pins.is_file():
        return
    version = tomllib.loads(pins.read_text(encoding="utf-8"))["tools"]["powershell"]
    data = Path(os.environ.get("MISE_DATA_DIR") or user_data_home() / "mise")
    folder = data / "installs/powershell" / version
    if folder.is_dir():
        link_directory(runtime_link("powershell"), folder)


def record_runtime() -> None:
    """Link Node, uv and the real Task at stable paths, and write the receipt of those paths."""
    if not shutil.which("node"):
        raise RuntimeError("Node is missing. Run ./bootstrap.sh deps:install first.")
    TOOLS.mkdir(parents=True, exist_ok=True)
    runtime = {name: shutil.which(name) for name in ("node", "uv", "task")}
    # .tools/bin/task forwards to this repo's bootstrap; agents get the real Task.
    wrappers = ROOT / ".tools/bin"
    if runtime["task"] and Path(runtime["task"]).parent == wrappers:
        mise = wrappers / ("mise.exe" if os.name == "nt" else "mise")
        runtime["task"] = run([str(mise), "which", "task"], timeout=30)
    for name, command in runtime.items():
        if command:
            executable = Path(command)
            link_directory(runtime_link(name), executable.parent)
            runtime[name] = str(runtime_link(name) / executable.name)
    link_powershell()
    update_file(TOOLS / "runtime.json", json.dumps(runtime, indent=2) + "\n")


def install_tool(tool: Tool, installed_types: set[str]) -> dict[str, Any]:
    """Install one tool if its version or its dependencies are not the pinned ones."""
    installer = INSTALLERS[tool.installer]
    needs_install = installed_version(tool.name) != tool.version or installer.is_stale(tool)
    if needs_install:
        installer.install(tool)
        installed_types.add(tool.installer)
    actual = installed_version(tool.name)
    if actual != tool.version:
        raise RuntimeError(f"{tool.name}: expected {tool.version}, installed version is {actual!r}")
    problems = installer.problems(tool)
    if problems:
        raise RuntimeError(problems[0])
    covered = installer.shared_install and tool.installer in installed_types
    return {
        "tool": tool.name,
        "version": actual,
        "action": "installed" if needs_install or covered else "unchanged",
        "command": command_of(tool),
    }


def install() -> dict[str, Any]:
    record_runtime()
    install_launchers()
    installed_types: set[str] = set()
    return {"tools": [install_tool(tool, installed_types) for tool in tools().values()]}


def lock() -> dict[str, Any]:
    """Write every tool type's committed lock; the shared (npm) lock comes first."""
    locks: list[dict[str, Any]] = []
    ordered = sorted(INSTALLERS.items(), key=lambda item: not item[1].shared_install)
    for installer_name, installer in ordered:
        locks.extend(installer.lock(tools_with(installer_name)))
    return {"locks": locks}


def private_permissions(path: Path, *, copy_from: Path | None = None) -> None:
    if os.name == "nt":
        powershell = (
            Path(os.environ.get("SystemRoot", "C:/Windows"))  # noqa: SIM112 - Windows spells this variable SystemRoot
            / "System32/WindowsPowerShell/v1.0/powershell.exe"
        )
        command = [
            str(powershell),
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / "scripts/set_private_permissions.ps1"),
            "-Path",
            str(path),
        ]
        if copy_from is not None:
            command.extend(["-CopyFrom", str(copy_from)])
        run(command, timeout=20)
    elif copy_from is not None:
        # Keep the owner's choice, but never let others rewrite agent config.
        path.chmod(stat.S_IMODE(copy_from.stat().st_mode) & ~0o022)
    else:
        path.chmod(0o700 if path.is_dir() else 0o600)


def update_file(
    path: Path,
    text: str,
    *,
    dry_run: bool = False,
    expected_digest: str | None = None,
) -> str:
    # Write through a symlink (e.g. a dotfiles checkout) instead of replacing it.
    path = path.resolve() if path.is_symlink() else path
    old = path.read_text(encoding="utf-8") if path.exists() else None
    digest = hashlib.sha256(old.encode("utf-8")).hexdigest() if old is not None else ""
    if expected_digest is not None and digest != expected_digest:
        raise RuntimeError(f"Configuration changed during rendering: {path}")
    if old == text:
        if not dry_run and os.name != "nt" and path.stat().st_mode & 0o022:
            private_permissions(path, copy_from=path)
        return "unchanged"
    if dry_run:
        return "would update" if old is not None else "would create"
    if old is not None:
        backup_configuration(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=path.name + ".llms-", dir=path.parent)
    staged = Path(name)
    try:
        # Restrict a new Windows file before writing, even in a shared folder.
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            private_permissions(staged)
            output.write(text)
        if path.exists():
            private_permissions(staged, copy_from=path)
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != old:
            raise RuntimeError(f"Configuration changed during update: {path}")
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
    return "updated" if old is not None else "created"


def backup_configuration(path: Path) -> None:
    if not path.is_file():
        return
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns()}"
    backup = TOOLS / "config-backups" / stamp / path.name
    backup.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    for directory in (backup.parent, backup.parent.parent):
        private_permissions(directory)
    with os.fdopen(os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as output:
        output.write(path.read_bytes())
    # Backups can hold credentials; keep enough to undo recent runs, no more.
    stamps = sorted(backup.parent.parent.iterdir(), reverse=True)
    for stale in stamps[BACKUP_RUNS_KEPT:]:
        shutil.rmtree(stale, ignore_errors=True)


def jsonc_pending(path: Path) -> bool:
    """Tell whether the file is JSONC and the pinned JSONC parser is not installed yet."""
    return path.suffix == ".jsonc" and not (TOOLS / "npm/package.json").is_file()


def write_json_config(path: Path, data: dict[str, Any], *, dry_run: bool) -> str:
    text = (
        jsonc_document(path, data)["text"]
        if path.suffix == ".jsonc"
        else json.dumps(data, indent=2) + "\n"
    )
    return update_file(path, text, dry_run=dry_run)


def serena_home() -> Path:
    selected = os.environ.get("SERENA_HOME", "").strip()
    return Path(selected or Path.home() / ".serena").resolve()


def serena_launch_command() -> list[str]:
    return [str(uv_python(tools()["serena"])), str(launcher("run_serena.py"))]


def serena_configuration(*, apply: bool = False, dry_run: bool = False) -> dict[str, Any]:
    settings = manifest()["tools"]["serena"]["config"]
    python = uv_python(tools()["serena"])
    if not python.is_file():
        return {
            "action": "requires tools:install",
            "configured": False,
            "settings": settings,
        }
    result = json.loads(
        run(
            [
                str(python),
                str(ROOT / "scripts/render_serena_config.py"),
                json.dumps(settings),
                str(serena_home() / "serena_config.yml"),
            ],
            timeout=30,
        )
    )
    text = result.pop("text")
    original_digest = result.pop("original_digest")
    path = Path(result["config"])
    result["configured"] = path.is_file() and result["current"] == settings
    if apply:
        result["action"] = update_file(path, text, dry_run=dry_run, expected_digest=original_digest)
        result["configured"] = result["configured"] or not dry_run
        # Only seed this checkout. Serena's auto-detection can pick just one language.
        project = ROOT / ".serena/project.yml"
        if not project.exists() and not project.is_symlink() and not project.parent.is_symlink():
            result["project_action"] = update_file(
                project,
                f"project_name: {json.dumps(ROOT.name)}\n"
                "language_servers: [python, powershell]\nagent_interface: tools\n",
                dry_run=dry_run,
                expected_digest="",
            )
    return result


def serena_path(path: str) -> str:
    """Keep a working system pwsh, otherwise use the pinned installation."""
    folder = runtime_link("powershell")
    if shutil.which("pwsh", path=path) or not folder.is_dir():
        return path
    return os.pathsep.join([str(folder), path])


def servers() -> dict[str, Any]:
    environment = tool_env()
    launch_env = {
        key: environment[key] for key in ("PATH", "UV_PYTHON_INSTALL_DIR", "UV_CACHE_DIR")
    }
    serena_python, serena_launcher = serena_launch_command()
    configured = {
        "serena": {
            "command": serena_python,
            "args": [
                serena_launcher,
                "--project-from-cwd",
                "--context",
                "",  # host_servers sets the host's own value
                "--open-web-dashboard",
                "false",
            ],
            "env": {
                **launch_env,
                "PATH": serena_path(launch_env["PATH"]),
                "SERENA_HOME": str(serena_home()),
            },
            "startup_timeout_sec": 60,
        },
        "gitnexus": {
            "command": node_command(),
            "args": [
                str(launcher("run_gitnexus.mjs")),
                node_script("gitnexus"),
                "mcp",
            ],
            "env": {
                **launch_env,
                "GITNEXUS_STORAGE_ROOT": environment["GITNEXUS_STORAGE_ROOT"],
            },
        },
        "cq": {
            "command": tool_command("cq")[0],
            "args": ["mcp"],
            "env": {**launch_env, "CQ_ADDR": ""},
        },
    }
    if not manifest()["tools"]["gitnexus"].get("integration_enabled", True):
        del configured["gitnexus"]
    return configured


class ConfigWriter(Protocol):
    def __call__(
        self, adapter: HostAdapter, servers: dict[str, Any], /, *, dry_run: bool = False
    ) -> str: ...


class EnvironmentStep(Protocol):
    def __call__(self, *, dry_run: bool = False) -> str: ...


class StandardProfile(NamedTuple):
    """A host whose profile folder an environment variable can move."""

    is_standard: Callable[[], bool]
    startup_error: str  # uses {directory}
    doctor_problem: str  # uses {directory}


def no_servers(adapter: HostAdapter, path: Path) -> dict[str, Any]:
    return {}


class HostAdapter(NamedTuple):
    """Everything setup needs to know about one host.

    `configure`, `preview`, `host_problems` and the helpers under them take host
    details only from here. To add a host, define one adapter and add it to
    `ADAPTERS`. Functions held in a field take the adapter as their first
    argument, so they read the adapter's own settings (paths aside).
    `scripts/install_skills.py` keeps its own host list; `doctor` skips the
    skills check for a host it does not know and says so.
    """

    name: str  # also the host's command-line client and cq's `--target`
    # The file setup reports and checks: the MCP servers file, or for Pi its instructions file.
    config_path: Callable[[], Path]
    # Write the managed servers to the config file; return the action taken.
    write_config: ConfigWriter
    # Name each way the host's setup differs from what `configure` writes.
    check_config: Callable[[HostAdapter, Path], list[str]]
    serena_client: str  # `serena setup <client>` and `serena-hooks --client=<client>`
    gitnexus_client: str  # `gitnexus setup -c <client>`
    serena_context: str  # Serena's `--context` for this host
    # Files other than the config and hooks files that configure backs up first.
    backup_paths: Callable[[], list[Path]] = list
    # Other files an upstream installer might write this host's servers to.
    extra_server_files: Callable[[], set[Path]] = set
    # Folders that can also hold this host's skills; empty: only the installer's folder.
    skill_roots: Callable[[], list[Path]] = list
    manages_servers: bool = True  # False: no MCP servers, only a CLI mapping
    servers_key: str = "mcpServers"  # the config section that holds the servers
    env_key: str = "env"  # a server's environment, under that name
    command_is_list: bool = False  # server command and args are one list
    read_servers: Callable[[HostAdapter, Path], dict[str, Any]] = no_servers
    keeps_startup_timeout: bool = False
    dropped_servers: Callable[[], tuple[str, ...]] = tuple
    hooks_file: str | None = None  # under the home folder; None: no hooks file
    hook_exec_form: bool = False  # hooks hold `command` and `args`, not one command line
    serena_hooks: tuple[tuple[str, str, str], ...] = ()  # (event, matcher, action)
    runs_serena_setup: bool = False
    # Set: serena and cq setup need the host's own client; this is the limitation to report.
    client_required_limitation: str | None = None
    # Set: a "requires remote managed settings" failure is reported, not raised; uses {error}.
    managed_settings_limitation: str | None = None
    profile: StandardProfile | None = None
    environment_step: EnvironmentStep | None = None
    migrate_config: Callable[[HostAdapter, list[str]], None] | None = None
    note: str = "MCP servers configured; client connection and hook trust require verification"

    def server_files(self) -> set[Path]:
        return {self.config_path(), *self.extra_server_files()}


def adapter_for(host: str) -> HostAdapter:
    try:
        return ADAPTERS[host]
    except KeyError:
        raise ValueError(f"Unknown host: {host}") from None


def selected_hosts(target: str) -> tuple[str, ...]:
    return tuple(ADAPTERS) if target == "all" else (target,)


def host_servers(adapter: HostAdapter) -> dict[str, Any]:
    selected = servers()
    for name in adapter.dropped_servers():
        selected.pop(name, None)
    if not adapter.keeps_startup_timeout:
        for server in selected.values():
            server.pop("startup_timeout_sec", None)
    arguments = selected["serena"]["args"]
    arguments[arguments.index("--context") + 1] = adapter.serena_context
    return selected


def managed_servers(adapter: HostAdapter) -> dict[str, Any]:
    return host_servers(adapter) if adapter.manages_servers else {}


def existing_server(adapter: HostAdapter, name: str) -> bool:
    path = adapter.config_path()
    return path.exists() and name in adapter.read_servers(adapter, path)


def hook_files(adapter: HostAdapter) -> tuple[Path, Path]:
    """Return the host's hooks file and the folder-relative GitNexus hook script."""
    if adapter.hooks_file is None:
        raise ValueError(f"{adapter.name} has no hooks file")
    hooks = Path.home() / adapter.hooks_file
    return hooks, hooks.parent / "hooks/gitnexus/gitnexus-hook.cjs"


# PowerShell treats all of these as a single quote inside a '...' string.
# Keep in step with quotePowerShell in quote_powershell.mjs.
POWERSHELL_SINGLE_QUOTES = re.compile("['\u2018\u2019\u201a\u201b]")


def powershell_quote(value: str) -> str:
    """Return value as one PowerShell single-quoted string, doubling every quote character."""
    return "'" + POWERSHELL_SINGLE_QUOTES.sub(lambda match: match.group() * 2, value) + "'"


def gitnexus_hook_launch(adapter: HostAdapter) -> dict[str, Any]:
    _, hook = hook_files(adapter)
    arguments = [
        Path(node_command()).as_posix(),
        launcher("run_gitnexus_hook.mjs").as_posix(),
        (TOOLS / "gitnexus-indexes").as_posix(),
        hook.as_posix(),
        Path(node_script("gitnexus")).as_posix(),
    ]
    if adapter.hook_exec_form:
        return {"command": arguments[0], "args": arguments[1:]}
    script = "& " + " ".join(powershell_quote(arg) for arg in arguments)
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    powershell = (
        Path(os.environ.get("SystemRoot", "C:/Windows"))  # noqa: SIM112 - Windows spells this variable SystemRoot
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    ).as_posix()
    return {
        "command": shlex.join(arguments),
        "commandWindows": (
            f"{powershell} -NoProfile -NonInteractive -WindowStyle Hidden -EncodedCommand {encoded}"
        ),
    }


def gitnexus_owned_hooks(data: dict[str, Any], adapter: HostAdapter) -> list[dict[str, Any]]:
    _, hook = hook_files(adapter)
    owned: list[dict[str, Any]] = []

    def collect(item: object) -> None:
        if isinstance(item, dict):
            value = cast("dict[str, Any]", item)
            command = value.get("command", "")
            arguments = value.get("args", [])
            references: list[Any] = (
                [command, *arguments] if isinstance(arguments, list) else [command]
            )
            if any(
                isinstance(part, str)
                and any(
                    needle in part.replace("\\", "/")
                    for needle in (hook.as_posix(), shlex.quote(hook.as_posix()))
                )
                for part in references
            ):
                owned.append(value)
            for child in value.values():
                collect(child)
        elif isinstance(item, list):
            for child in cast("list[object]", item):
                collect(child)

    collect(data.get("hooks", {}))
    return owned


def configure_gitnexus_hooks(adapter: HostAdapter) -> None:
    if adapter.hooks_file is None:
        return
    path, _ = hook_files(adapter)
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    for hook in gitnexus_owned_hooks(data, adapter):
        for key in ("command", "args", "commandWindows"):
            hook.pop(key, None)
        hook.update(gitnexus_hook_launch(adapter))
    # Upstream recognizes shell-form commands only; Claude exec form would
    # otherwise accumulate a second registration on every native setup pass.
    owned = {id(hook) for hook in gitnexus_owned_hooks(data, adapter)}
    for event, groups in data.get("hooks", {}).items():
        seen: set[str] = set()
        for group in groups:
            retained: list[dict[str, Any]] = []
            for hook in group.get("hooks", []):
                matcher = group.get("matcher", "")
                if id(hook) in owned:
                    # The search augment reopens the graph database on every
                    # Grep/Glob/Bash call (~0.9 s, ~700 MB); agents can query
                    # the GitNexus MCP server instead. Keep the stale-index check.
                    if event == "PreToolUse" or matcher in seen:
                        continue
                    seen.add(matcher)
                retained.append(hook)
            group["hooks"] = retained
        data["hooks"][event] = [group for group in groups if group.get("hooks")]
    update_file(path, json.dumps(data, indent=2) + "\n")


# The program Serena installs for host hooks; `extra_bins` in the manifest only documents it.
SERENA_HOOKS = "serena-hooks"


def serena_hook(adapter: HostAdapter, action: str) -> dict[str, Any]:
    binary = str(bin_path(SERENA_HOOKS))
    arguments = [action, "--client=" + adapter.serena_client]
    hook: dict[str, Any] = {"type": "command", "timeout": 3 if action == "cleanup" else 5}
    if adapter.hook_exec_form:
        hook.update(command=binary, args=arguments)
    else:
        join = subprocess.list2cmdline if os.name == "nt" else shlex.join
        hook["command"] = join([binary, *arguments])
    return hook


def configure_serena_hooks(adapter: HostAdapter, *, dry_run: bool = False) -> str:
    """Remind agents to use Serena; without hooks they rarely load its tools."""
    if not adapter.serena_hooks:
        return "not applicable"
    path, _ = hook_files(adapter)
    data: dict[str, Any] = (
        json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}
    )
    hooks = data.setdefault("hooks", {})
    for event in list(hooks):
        for group in hooks[event]:
            group["hooks"] = [
                hook
                for hook in group.get("hooks", [])
                if SERENA_HOOKS not in " ".join([hook.get("command", ""), *hook.get("args", [])])
            ]
        hooks[event] = [group for group in hooks[event] if group.get("hooks")]
        if not hooks[event]:
            del hooks[event]
    for event, matcher, action in adapter.serena_hooks:
        group: dict[str, Any] = {"hooks": [serena_hook(adapter, action)]}
        if matcher:
            group = {"matcher": matcher, **group}
        hooks.setdefault(event, []).append(group)
    return update_file(path, json.dumps(data, indent=2) + "\n", dry_run=dry_run)


def server_command_problems(
    adapter: HostAdapter, path: Path, name: str, wanted: dict[str, Any], actual: dict[str, Any]
) -> list[str]:
    """Report how a server entry's connection, command or on/off state differs from the plan."""
    reasons: list[str] = []
    if any(key in actual for key in REMOTE_SERVER_FIELDS):
        reasons.append(f"{name} server in {path} has remote connection fields")
    if (adapter.command_is_list and actual.get("type") != "local") or (
        not adapter.command_is_list and actual.get("type") not in {None, "stdio"}
    ):
        reasons.append(f"{name} server in {path} is not a local command")
    wanted_command = (
        [wanted["command"], *wanted["args"]] if adapter.command_is_list else wanted["command"]
    )
    if actual.get("command") != wanted_command or (
        not adapter.command_is_list and actual.get("args") != wanted["args"]
    ):
        reasons.append(f"{name} server in {path} runs a different command")
    if actual.get("enabled") is False or actual.get("disabled") is True:
        reasons.append(f"{name} server in {path} is turned off")
    return reasons


def server_environment_problems(
    adapter: HostAdapter, path: Path, name: str, wanted: dict[str, Any], actual: dict[str, Any]
) -> list[str]:
    """Report how a server entry's environment values or PATH differ from the plan."""
    reasons: list[str] = []
    environment = actual.get(adapter.env_key, {})
    if any(
        environment.get(key) != value
        for key, value in wanted.get("env", {}).items()
        if key != "PATH"
    ):
        reasons.append(f"{name} server in {path} has different environment values")
    actual_paths = {
        os.path.normcase(os.path.normpath(value))
        for value in environment.get("PATH", "").split(os.pathsep)
        if value
    }
    if not required_tool_paths().issubset(actual_paths):
        reasons.append(f"{name} server PATH in {path} lacks the pinned tool folders")
    if (
        name == "serena"
        and "PATH" in wanted.get("env", {})
        and not shutil.which("pwsh", path=environment.get("PATH", ""))
    ):
        reasons.append(
            f"Serena PATH in {path} lacks pwsh. Install PowerShell 7 or run tools:install"
        )
    return reasons


def gitnexus_hook_problems(adapter: HostAdapter) -> list[str]:
    hooks_path, hook_script = hook_files(adapter)
    hook_data: dict[str, Any] = (
        json.loads(hooks_path.read_text(encoding="utf-8-sig")) if hooks_path.is_file() else {}
    )
    owned = gitnexus_owned_hooks(hook_data, adapter)
    launch = gitnexus_hook_launch(adapter)
    if (
        not hook_script.is_file()
        or not owned
        or any(any(hook.get(k) != v for k, v in launch.items()) for hook in owned)
    ):
        return [f"GitNexus hooks in {hooks_path} are missing or stale"]
    return []


def server_problems(adapter: HostAdapter, path: Path) -> list[str]:
    reasons: list[str] = []
    container = adapter.read_servers(adapter, path)
    expected = host_servers(adapter)
    for name, wanted in expected.items():
        actual = container.get(name)
        if actual is None:
            reasons.append(f"{name} server missing from {path}")
            continue
        reasons.extend(server_command_problems(adapter, path, name, wanted, actual))
        reasons.extend(server_environment_problems(adapter, path, name, wanted, actual))
    if adapter.serena_hooks and configure_serena_hooks(adapter, dry_run=True) != "unchanged":
        reasons.append(f"Serena hooks in {hook_files(adapter)[0]} are missing or stale")
    if "gitnexus" in expected and adapter.hooks_file is not None:
        reasons.extend(gitnexus_hook_problems(adapter))
    return reasons


# ---- Codex: TOML `mcp_servers` in ~/.codex/config.toml


def codex_config_path() -> Path:
    return Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "config.toml"


def standard_codex_profile() -> bool:
    return codex_config_path().parent.resolve() == (Path.home() / ".codex").resolve()


def codex_backup_paths() -> list[Path]:
    return [codex_config_path().parent / "AGENTS.md"]


def codex_skill_roots() -> list[Path]:
    return [Path.home() / ".agents/skills", Path.home() / ".codex/skills"]


def read_codex_servers(adapter: HostAdapter, path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8")).get(adapter.servers_key, {})


def merge_codex(adapter: HostAdapter, servers: dict[str, Any], *, dry_run: bool = False) -> str:
    import tomlkit  # noqa: PLC0415 - only Codex files need tomlkit, so import it when used

    path = adapter.config_path()
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    document = tomlkit.parse(text)
    configured = document.setdefault(adapter.servers_key, tomlkit.table())
    for name, server in servers.items():
        existing = configured.setdefault(name, tomlkit.table())
        for key in (*REMOTE_SERVER_FIELDS, "type"):
            existing.pop(key, None)
        for key, value in server.items():
            if key == "env":
                existing.setdefault(adapter.env_key, tomlkit.table()).update(value)
            else:
                existing[key] = value
    agents = document.setdefault("agents", tomlkit.table())
    if "max_concurrent_threads_per_session" not in agents and "max_threads" not in agents:
        agents["max_concurrent_threads_per_session"] = 3
    result = tomlkit.dumps(document)
    tomllib.loads(result)
    return update_file(path, result, dry_run=dry_run)


CODEX = HostAdapter(
    name="codex",
    config_path=codex_config_path,
    write_config=merge_codex,
    check_config=server_problems,
    serena_client="codex",
    gitnexus_client="codex",
    serena_context="codex",
    backup_paths=codex_backup_paths,
    skill_roots=codex_skill_roots,
    servers_key="mcp_servers",
    read_servers=read_codex_servers,
    keeps_startup_timeout=True,
    hooks_file=".codex/hooks.json",
    serena_hooks=(
        ("SessionStart", "startup|resume", "activate"),
        ("PreToolUse", "Bash", "remind"),
        ("SessionEnd", "", "cleanup"),
    ),
    runs_serena_setup=True,
    profile=StandardProfile(
        is_standard=standard_codex_profile,
        startup_error=(
            "CODEX_HOME is set to {directory}; agents:configure supports only "
            "the default ~/.codex. Unset CODEX_HOME and rerun, or use skills:install, "
            "which supports a custom CODEX_HOME."
        ),
        doctor_problem="CODEX_HOME is {directory}; agents:configure supports only ~/.codex",
    ),
)


# ---- Claude: JSON `mcpServers` in ~/.claude.json, hooks and env in ~/.claude/settings.json


CLAUDE_SETTINGS_FILE = ".claude/settings.json"  # under the home folder


def claude_settings_path() -> Path:
    return Path.home() / CLAUDE_SETTINGS_FILE


def claude_plugin_enabled() -> bool:
    path = claude_settings_path()
    settings: dict[str, Any] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return any(
        value is True and name.split("@", 1)[0] == "cq"
        for name, value in settings.get("enabledPlugins", {}).items()
    )


def configure_claude_environment(*, dry_run: bool = False) -> str:
    path = claude_settings_path()
    settings: dict[str, Any] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    environment = settings.setdefault("env", {})
    # Rebuild rather than extend the previous value, so stale entries drop out.
    environment.update(PATH=tool_env()["PATH"], CQ_ADDR="")
    return update_file(path, json.dumps(settings, indent=2) + "\n", dry_run=dry_run)


def claude_config_path() -> Path:
    return Path.home() / ".claude.json"


def read_claude_servers(adapter: HostAdapter, path: Path) -> dict[str, Any]:
    return read_host_json(path).get(adapter.servers_key, {})


def merge_mcp_servers_json(
    adapter: HostAdapter, servers: dict[str, Any], *, dry_run: bool = False
) -> str:
    """Write stdio servers as command, args and environment."""
    path = adapter.config_path()
    if dry_run and jsonc_pending(path):
        return JSONC_PENDING
    data = read_host_json(path) if path.exists() else {}
    for name, server in servers.items():
        existing = data.setdefault(adapter.servers_key, {}).setdefault(name, {})
        for key in REMOTE_SERVER_FIELDS:
            existing.pop(key, None)
        environment = {**existing.get(adapter.env_key, {}), **server.get("env", {})}
        entry = {adapter.env_key if key == "env" else key: value for key, value in server.items()}
        entry[adapter.env_key] = environment
        existing.update(entry, type="stdio")
    return write_json_config(path, data, dry_run=dry_run)


def claude_dropped_servers() -> tuple[str, ...]:
    return ("cq",) if claude_plugin_enabled() else ()


def migrate_claude_cq_entry(adapter: HostAdapter, limitations: list[str]) -> None:
    """Move this script's old cq server entry into Claude's settings for the cq plugin."""
    path = adapter.config_path()
    if not (claude_plugin_enabled() and path.exists()):
        return
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    manual = data.get(adapter.servers_key, {}).get("cq", {})
    if manual.get("command") == tool_command("cq")[0]:
        settings_path = claude_settings_path()
        settings = json.loads(settings_path.read_text(encoding="utf-8"))
        environment = settings.setdefault("env", {})
        # Global env reaches every Claude process; move only the
        # values this script wrote, and report anything else.
        for key, value in manual.get(adapter.env_key, {}).items():
            if key in {"UV_PYTHON_INSTALL_DIR", "UV_CACHE_DIR"}:
                environment.setdefault(key, value)
            elif key not in {"PATH", "CQ_ADDR"}:
                limitations.append(
                    f"dropped {key} from the old cq server entry; set it again where cq needs it"
                )
        update_file(settings_path, json.dumps(settings, indent=2) + "\n")
        del data[adapter.servers_key]["cq"]
        update_file(path, json.dumps(data, indent=2) + "\n")
    elif manual:
        raise RuntimeError(
            "An existing unmanaged Claude cq server conflicts with the cq plugin; "
            "preserve its settings and resolve that entry before configuring"
        )


def claude_problems(adapter: HostAdapter, path: Path) -> list[str]:
    reasons = server_problems(adapter, path)
    if claude_plugin_enabled():
        settings = json.loads(claude_settings_path().read_text(encoding="utf-8"))
        if "cq" in adapter.read_servers(adapter, path):
            reasons.append(f"an old cq server entry in {path} duplicates the cq plugin")
        if settings.get("env", {}).get("CQ_ADDR") != "":
            reasons.append(
                "CQ_ADDR in ~/.claude/settings.json is not empty, so cq may sync remotely"
            )
    return reasons


CLAUDE = HostAdapter(
    name="claude",
    config_path=claude_config_path,
    write_config=merge_mcp_servers_json,
    check_config=claude_problems,
    serena_client="claude-code",
    gitnexus_client="claude",
    serena_context="claude-code",
    read_servers=read_claude_servers,
    dropped_servers=claude_dropped_servers,
    hooks_file=CLAUDE_SETTINGS_FILE,
    hook_exec_form=True,
    serena_hooks=(
        ("SessionStart", "startup|resume|clear|compact", "activate"),
        ("PreToolUse", "", "remind"),
        ("SessionEnd", "", "cleanup"),
    ),
    runs_serena_setup=True,
    client_required_limitation=(
        "cq's Claude plugin installation requires Claude CLI; "
        "rerun agents:configure after installing that client"
    ),
    managed_settings_limitation=(
        "cq plugin setup unavailable; rerun agents:configure after claude auth login: {error}"
    ),
    environment_step=configure_claude_environment,
    migrate_config=migrate_claude_cq_entry,
)


# ---- Pi: no MCP servers; cq's CLI mapping in ~/.pi/agent/AGENTS.md and settings.json


def pi_settings_path() -> Path:
    return Path.home() / ".pi/agent/settings.json"


def pi_config_path() -> Path:
    return Path.home() / ".pi/agent/AGENTS.md"


def configure_pi(*, dry_run: bool = False) -> str:
    settings_path = pi_settings_path()
    settings: dict[str, Any] = (
        json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    )
    prefix = settings.get("shellCommandPrefix", "").rstrip()
    local_prefix = "export CQ_ADDR='';"
    if not prefix.endswith(local_prefix):
        settings["shellCommandPrefix"] = (
            prefix + (" " if prefix.endswith(";") else "; ") if prefix else ""
        ) + local_prefix
    return update_file(settings_path, json.dumps(settings, indent=2) + "\n", dry_run=dry_run)


def write_pi_mapping(
    _adapter: HostAdapter, _servers: dict[str, Any], *, dry_run: bool = False
) -> str:
    """Write cq's CLI mapping, not an invented MCP adapter; Pi takes no servers."""
    action = configure_pi(dry_run=dry_run)
    return action if dry_run else "configured CLI mapping"


def pi_problems(adapter: HostAdapter, path: Path) -> list[str]:
    reasons: list[str] = []
    text = path.read_text(encoding="utf-8")
    settings_path = pi_settings_path()
    settings: dict[str, Any] = (
        json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    )
    cq_block = re.search(r"<!-- cq:start -->(.*?)<!-- cq:end -->", text, re.S)
    if not (cq_block and f"The cq binary is: `{tool_command('cq')[0]}`." in cq_block.group(1)):
        reasons.append(f"cq instructions in {path} are missing or point elsewhere")
    if not settings.get("shellCommandPrefix", "").rstrip().endswith("export CQ_ADDR='';"):
        reasons.append(f"{settings_path} does not keep cq local (CQ_ADDR)")
    return reasons


PI = HostAdapter(
    name="pi",
    config_path=pi_config_path,
    write_config=write_pi_mapping,
    check_config=pi_problems,
    serena_client="pi",
    gitnexus_client="pi",
    serena_context="ide",
    backup_paths=lambda: [pi_settings_path()],
    manages_servers=False,
    note="cq CLI mapping; other CLIs available through Task",
)


# ---- OpenCode: JSON or JSONC `mcp` (v1) or `mcp.servers` (v2) under ~/.config/opencode

# The files OpenCode reads, in the order it prefers them.
OPENCODE_FILES = ("opencode.jsonc", "opencode.json", "config.json")


def opencode_directory() -> Path:
    return Path.home() / ".config/opencode"


def opencode_config_path() -> Path:
    directory = opencode_directory()
    return next(
        (directory / name for name in OPENCODE_FILES if (directory / name).is_file()),
        directory / OPENCODE_FILES[1],
    )


def opencode_server_files() -> set[Path]:
    return {opencode_directory() / name for name in OPENCODE_FILES}


def opencode_backup_paths() -> list[Path]:
    return [opencode_directory() / "AGENTS.md"]


def read_opencode_servers(adapter: HostAdapter, path: Path) -> dict[str, Any]:
    mcp = read_host_json(path).get(adapter.servers_key, {})
    return mcp.get("servers", mcp)


def merge_opencode_servers(
    adapter: HostAdapter, servers: dict[str, Any], *, dry_run: bool = False
) -> str:
    """Write local servers under `mcp` (v1) or `mcp.servers` (v2), whichever OpenCode reads."""
    path = adapter.config_path()
    if dry_run and jsonc_pending(path):
        return JSONC_PENDING
    data = read_host_json(path) if path.exists() else {}
    # OpenCode 2 uses mcp.servers; keep v1 when an installed host requires it.
    binary = shutil.which(adapter.name)
    version = run([binary, "--version"], timeout=15) if binary else "2"
    mcp: dict[str, Any] = data.setdefault(adapter.servers_key, {})
    if version.startswith("1.") and "servers" not in mcp:
        container = mcp
    else:
        container = mcp.setdefault("servers", {})
        for name, entry in list(mcp.items()):
            if (
                name != "servers"
                and isinstance(entry, dict)
                and cast("dict[str, Any]", entry).get("type") in {"local", "remote"}
            ):
                if name not in container:
                    container[name] = entry
                del mcp[name]
    for name, server in servers.items():
        existing = container.setdefault(name, {})
        # Serena uses the initialize handshake. OpenCode v2 can negotiate the wrong protocol.
        if name == "serena" and container is not mcp and not version.startswith("1."):
            existing.setdefault("protocol", "legacy")
        for key in REMOTE_SERVER_FIELDS:
            existing.pop(key, None)
        environment = {**existing.get(adapter.env_key, {}), **server.get("env", {})}
        existing.update(
            {
                "type": "local",
                "command": [server["command"], *server["args"]],
                adapter.env_key: environment,
            }
        )
    return write_json_config(path, data, dry_run=dry_run)


OPENCODE = HostAdapter(
    name="opencode",
    config_path=opencode_config_path,
    write_config=merge_opencode_servers,
    check_config=server_problems,
    serena_client="opencode",
    gitnexus_client="opencode",
    serena_context="ide",
    backup_paths=opencode_backup_paths,
    extra_server_files=opencode_server_files,
    servers_key="mcp",
    env_key="environment",
    command_is_list=True,
    read_servers=read_opencode_servers,
)

# The host list: its order is the order setup configures hosts in.
ADAPTERS: dict[str, HostAdapter] = {
    adapter.name: adapter for adapter in (CODEX, CLAUDE, PI, OPENCODE)
}


def require_standard_profiles(target: str) -> None:
    adapters = [adapter_for(host) for host in selected_hosts(target)]
    for adapter in adapters:
        profile = adapter.profile
        if profile and not profile.is_standard():
            raise RuntimeError(profile.startup_error.format(directory=adapter.config_path().parent))
    for adapter in adapters:
        path = adapter.config_path()
        if not adapter.manages_servers or not path.is_file():
            continue
        if jsonc_pending(path):
            continue  # Preview reports that JSONC validation awaits installation.
        entry = adapter.read_servers(adapter, path).get("serena", {})
        environment = entry.get(adapter.env_key, {})
        override = environment.get("SERENA_HOME", "").strip()
        if override and (
            not Path(override).is_absolute() or Path(override).resolve() != serena_home()
        ):
            raise RuntimeError(
                f"{adapter.name} has a different Serena home. Set SERENA_HOME to its existing "
                "absolute home before configuring, or deliberately remove that host override."
            )


def jsonc_document(
    path: Path, desired: dict[str, Any] | None = None, *, text: str | None = None
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "text": path.read_text(encoding="utf-8-sig") if text is None else text
    }
    if desired is not None:
        payload["desired"] = desired
    return json.loads(
        run(
            [
                node_command(),
                str(ROOT / "scripts/update_jsonc.mjs"),
                str(TOOLS / "npm/package.json"),
            ],
            input_text=json.dumps(payload),
        )
    )


def read_host_json(path: Path, text: str | None = None) -> dict[str, Any]:
    if path.suffix == ".jsonc":
        return jsonc_document(path, text=text)["data"]
    return json.loads(path.read_text(encoding="utf-8-sig") if text is None else text)


def snapshot_configs(paths: set[Path]) -> dict[Path, str | None]:
    return {path: path.read_text(encoding="utf-8") if path.is_file() else None for path in paths}


def restore_servers(snapshot: dict[Path, str | None], adapter: HostAdapter) -> None:
    """Undo an upstream installer's MCP server edits, keeping all other changes.

    Upstream installers replace server entries this script manages, and some
    write a config file the host does not read. Only the server section is put
    back, onto the current file, so edits made meanwhile by a running host
    survive. A file the installer created that holds nothing else is removed.
    The host's adapter names the server section.
    """
    import tomlkit  # noqa: PLC0415 - only Codex files need tomlkit, so import it when used

    for path, original in snapshot.items():
        if not path.is_file():
            continue
        current = path.read_text(encoding="utf-8")
        if current == original:
            continue
        digest = hashlib.sha256(current.encode("utf-8")).hexdigest()
        key = adapter.servers_key
        document: Any
        previous: Any
        remaining: set[str]
        if path.suffix == ".toml":
            document = tomlkit.parse(current)
            previous = tomlkit.parse(original or "")
            if key in previous:
                document[key] = previous[key]
            else:
                document.pop(key, None)
            remaining = set(document)
            text = tomlkit.dumps(document)
        else:
            document = read_host_json(path, current)
            previous = read_host_json(path, original) if original else {}
            if key in previous:
                document[key] = previous[key]
            else:
                document.pop(key, None)
            remaining = set(document)
            text = (
                jsonc_document(path, document)["text"]
                if path.suffix == ".jsonc"
                else json.dumps(document, indent=2) + "\n"
            )
        if original is None and remaining <= {"$schema"}:
            backup_configuration(path)
            path.unlink()
        else:
            update_file(path, text, expected_digest=digest)


def required_tool_paths() -> set[str]:
    receipt = TOOLS / "runtime.json"
    runtime: dict[str, Any] = (
        json.loads(receipt.read_text(encoding="utf-8")) if receipt.is_file() else {}
    )
    paths = [
        TOOLS / "bin",
        *(Path(value).parent for value in runtime.values() if value),
    ]
    return {os.path.normcase(os.path.normpath(str(path))) for path in paths}


def preview(target: str) -> dict[str, Any]:
    require_standard_profiles(target)
    planned: list[dict[str, Any]] = []
    for host in selected_hosts(target):
        adapter = adapter_for(host)
        path = adapter.config_path()
        expected = managed_servers(adapter)
        action = adapter.write_config(adapter, expected, dry_run=True)
        environment_action = (
            adapter.environment_step(dry_run=True) if adapter.environment_step else None
        )
        planned.append(
            {
                "host": host,
                "config": str(path),
                "action": action,
                "managed_servers": list(expected),
                "environment_action": environment_action,
                "serena_hooks": configure_serena_hooks(adapter, dry_run=True),
                "upstream_setup": (
                    "would run supported upstream installers; "
                    "native plugin changes are host-dependent"
                ),
            }
        )
    return {
        "serena": serena_configuration(apply=True, dry_run=True),
        "hosts": planned,
        "writes": False,
    }


def skill_health(target: str) -> dict[str, Any]:
    spec = importlib.util.spec_from_file_location(
        "llms_install_skills", ROOT / "scripts/install_skills.py"
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("scripts/install_skills.py could not be loaded")
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    source = ROOT / "skills"
    dependencies = installer.dependency_manifest(source)
    validation = installer.validate_source(source, manifest=dependencies)
    sources = {name: source / name for name in installer.MANAGED_SKILLS}
    sources.update(
        {name: installer.external_cache() / name for name in installer.external_specs(dependencies)}
    )
    known = installer.resolve_targets(installer.parse_args([]))
    wanted = selected_hosts(target)
    targets = {host: path for host, path in known.items() if host in wanted and validation["valid"]}
    skipped = [
        f"{host}: skills not checked; scripts/install_skills.py does not know this host"
        for host in wanted
        if host not in known
    ]
    problems = list(validation["errors"])
    hosts: list[dict[str, Any]] = []
    for host, path in targets.items():
        selected = installer.skill_names_for_target(list(sources), host, dependencies)
        missing = [
            name
            for name in selected
            if installer.digest_path(path / name) != installer.digest_path(sources[name])
            or not (path / name / "SKILL.md").is_file()
        ]
        roots = adapter_for(host).skill_roots() or [path]
        conflicts = [
            root / name
            for name in selected
            for root in roots
            if root != path
            and (root / name).is_dir()
            and installer.digest_path(root / name) != installer.digest_path(sources[name])
        ]
        if missing:
            problems.append(
                f"{host}: skills missing or changed: {', '.join(missing)}; "
                f"preview with {installer.bootstrap()} skills:dry-run TARGET={host}"
            )
        problems.extend(
            f"{host}: {alternate} differs from the source and may load instead. "
            f"Compare with {path / alternate.name}. Save local edits before moving the "
            "alternate copy outside skill search paths. Reinstalling leaves it in place."
            for alternate in conflicts
        )
        hosts.append(
            {
                "host": host,
                "directory": str(path),
                "expected_count": len(selected),
                "digest_verified": not missing,
                "conflicts": sorted({p.name for p in conflicts}),
                "conflict_paths": [str(p) for p in conflicts],
                "missing_or_changed": missing,
                "runtime_discovery_verified": False,
            }
        )
    result = {
        "hosts": hosts,
        "source_valid": validation["valid"],
        "problems": problems,
        "source": str(source),
        "checkout": installer.checkout_label(source),
    }
    if skipped:
        result["skipped"] = skipped
    return result


def require_pinned_tools() -> None:
    missing = [
        name
        for name, spec in manifest()["tools"].items()
        if installed_version(name) != spec["version"]
    ]
    if missing:
        raise RuntimeError(
            "Pinned tools are missing: "
            + ", ".join(missing)
            + ". Run ./bootstrap.sh tools:install first."
        )


def run_with_server_restore(
    adapter: HostAdapter, command: list[str], server_paths: set[Path]
) -> str:
    """Run an upstream installer, then put back the MCP servers it rewrote."""
    snapshot = snapshot_configs(server_paths)
    try:
        return run(command, timeout=90)
    finally:
        restore_servers(snapshot, adapter)


def back_up_host_files(adapter: HostAdapter) -> list[Path]:
    paths = [adapter.config_path(), *adapter.backup_paths()]
    if adapter.hooks_file is not None:
        paths.append(hook_files(adapter)[0])
    for path in paths:
        backup_configuration(path)
    return paths


def register_serena(adapter: HostAdapter, upstream: list[str], limitations: list[str]) -> None:
    """Register an absent Serena server through upstream; preserve existing entries."""
    if not adapter.runs_serena_setup:
        return
    if adapter.client_required_limitation is not None and not shutil.which(adapter.name):
        return
    if existing_server(adapter, "serena"):
        return
    try:
        upstream.append(
            run_with_server_restore(
                adapter,
                [*tool_command("serena"), "setup", adapter.serena_client],
                adapter.server_files(),
            )
        )
    except RuntimeError as error:
        if "not found or not functional" not in str(error) and not (
            adapter.managed_settings_limitation is not None and MANAGED_SETTINGS_ERROR in str(error)
        ):
            raise
        limitations.append(
            f"serena setup {adapter.serena_client} failed, so this script wrote Serena's MCP "
            f"entry itself: {error}"
        )


def back_up_server_files(adapter: HostAdapter, backed_up: list[Path]) -> set[Path]:
    # Upstream installers own their skills and hooks but rewrite MCP server
    # entries; the managed merge below writes those.
    server_paths = adapter.server_files()
    for path in server_paths - set(backed_up):
        backup_configuration(path)
    return server_paths


def set_up_gitnexus(adapter: HostAdapter, server_paths: set[Path], upstream: list[str]) -> None:
    if not (
        adapter.manages_servers and manifest()["tools"]["gitnexus"].get("integration_enabled", True)
    ):
        return
    upstream.append(
        run_with_server_restore(
            adapter,
            [*tool_command("gitnexus"), "setup", "-c", adapter.gitnexus_client],
            server_paths,
        )
    )
    configure_gitnexus_hooks(adapter)


def run_cq_install(
    adapter: HostAdapter, server_paths: set[Path], upstream: list[str], limitations: list[str]
) -> None:
    """Use cq's maintained skill/instruction installer.

    Claude's plugin route needs the Claude CLI; other hosts can be configured
    without their binaries.
    """
    if adapter.client_required_limitation is not None and not shutil.which(adapter.name):
        limitations.append(adapter.client_required_limitation)
        return
    try:
        upstream.append(
            run_with_server_restore(
                adapter,
                [*tool_command("cq"), "install", "--target", adapter.name],
                server_paths if adapter.manages_servers else set(),
            )
        )
    except RuntimeError as error:
        if adapter.managed_settings_limitation is None or MANAGED_SETTINGS_ERROR not in str(error):
            raise
        limitations.append(adapter.managed_settings_limitation.format(error=error))


def write_managed_config(adapter: HostAdapter, limitations: list[str]) -> tuple[Path, str]:
    selected = managed_servers(adapter)
    if adapter.migrate_config:
        adapter.migrate_config(adapter, limitations)
    return adapter.config_path(), adapter.write_config(adapter, selected)


def configure_host(adapter: HostAdapter) -> dict[str, Any]:
    upstream: list[str] = []
    limitations: list[str] = []
    backed_up = back_up_host_files(adapter)
    if adapter.environment_step:
        adapter.environment_step()
    server_paths = back_up_server_files(adapter, backed_up)
    register_serena(adapter, upstream, limitations)
    set_up_gitnexus(adapter, server_paths, upstream)
    run_cq_install(adapter, server_paths, upstream, limitations)
    hooks_action = configure_serena_hooks(adapter)
    path, action = write_managed_config(adapter, limitations)
    return {
        "host": adapter.name,
        "config": str(path),
        "action": action,
        "serena_hooks": hooks_action,
        "client_available": bool(shutil.which(adapter.name)),
        "upstream_installers": bool(upstream),
        "limitations": limitations,
        "note": adapter.note,
    }


def configure(target: str) -> dict[str, Any]:
    require_standard_profiles(target)
    require_pinned_tools()
    install_launchers()
    serena = serena_configuration(apply=True)
    results = [configure_host(adapter_for(host)) for host in selected_hosts(target)]
    return {
        "serena": serena,
        "hosts": results,
        "disabled_integrations": [
            name
            for name, spec in manifest()["tools"].items()
            if spec.get("integration_enabled") is False
        ],
    }


def host_problems(host: str) -> list[str]:
    """Name each way a host's managed configuration differs from what configure writes."""
    adapter = adapter_for(host)
    path = adapter.config_path()
    if adapter.profile and not adapter.profile.is_standard():
        return [adapter.profile.doctor_problem.format(directory=path.parent)]
    if not path.is_file():
        return [f"{path} not found"]
    return adapter.check_config(adapter, path)


def codex_hooks(binary: str) -> list[dict[str, Any]]:
    """Ask Codex about trust without running hooks or changing any approvals."""
    hooks_id = 2
    requests = [
        {
            "id": 1,
            "method": "initialize",
            "params": {
                "clientInfo": {"name": "doctor", "version": "1"},
                "capabilities": {"experimentalApi": True},
            },
        },
        {"method": "initialized", "params": None},
        {"id": hooks_id, "method": "hooks/list", "params": {"cwds": [str(ROOT)]}},
    ]
    # Closing stdin before the reply can make app-server drop the request.
    with subprocess.Popen(  # noqa: S603 - fixed local Codex invocation
        [binary, "app-server", "--listen", "stdio://"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        cwd=ROOT,
    ) as process:
        if not process.stdin or not process.stdout:
            raise RuntimeError("Codex pipes unavailable")
        timer = threading.Timer(10, process.kill)
        timer.start()
        try:
            process.stdin.write("".join(json.dumps(r) + "\n" for r in requests))
            process.stdin.flush()
            for line in process.stdout:
                response = json.loads(line)
                if response.get("id") == hooks_id:
                    return response["result"]["data"][0]["hooks"]
        finally:
            process.stdin.close()
            process.wait()
            timer.cancel()
    raise ValueError("no hooks/list response")


def codex_hook_warnings(binary: str) -> list[str]:
    expected = {serena_hook(CODEX, action)["command"] for _, _, action in CODEX.serena_hooks}
    if manifest()["tools"]["gitnexus"].get("integration_enabled", True):
        launch = gitnexus_hook_launch(CODEX)
        expected.add(launch["commandWindows" if os.name == "nt" else "command"])
    pending: list[str] = []
    try:
        for hook in codex_hooks(binary):
            command = hook.get("command")
            if hook.get("source") != "user" or command not in expected:
                continue
            expected.remove(command)
            status = hook["trustStatus"] if hook["enabled"] else "disabled"
            if status != "trusted":
                pending.append(f"{hook['eventName']} ({status})")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, RuntimeError):
        return ["Codex hook trust could not be checked. Review /hooks in Codex."]
    if expected:
        pending.append(f"{len(expected)} configured hook(s) missing from the client")
    return ["Codex: review /hooks before relying on " + ", ".join(pending)] if pending else []


def opencode_warnings(probe: Callable[..., subprocess.CompletedProcess[str]]) -> list[str]:
    check = probe("mcp", "list")
    if "no session table" in check.stderr + check.stdout:
        return [
            "OpenCode: check for a v1 CLI with a v2 database. Match the desktop "
            "and CLI major versions before retrying opencode mcp list."
        ]
    if not check.returncode and "No MCP servers configured" in check.stdout:
        time.sleep(2)  # The background service can still be loading its configuration.
        check = probe("mcp", "list")
    if check.returncode:
        return ["OpenCode failed to start. Run opencode mcp list for details."]
    output = re.sub(r"\x1b\[[0-9;]*m", "", check.stdout)
    missing = [
        name
        for name in managed_servers(OPENCODE)
        if not re.search(rf"\b{re.escape(name)}[ \t]+connected\b", output)
    ]
    if missing:
        return [
            "OpenCode: no confirmed connection for "
            + ", ".join(missing)
            + ". Run opencode mcp list and check the server settings."
        ]
    return []


def claude_warnings(
    probe: Callable[..., subprocess.CompletedProcess[str]], warnings: list[str]
) -> None:
    status = probe("auth", "status", "--json")
    if not json.loads(status.stdout)["loggedIn"]:
        warnings.append("Claude: signed out. Run claude auth login to use Claude Code.")
    check = probe("mcp", "get", "serena")
    if "folder not trusted" in check.stdout + check.stderr:
        warnings.append("Claude: run claude in this checkout to review folder trust.")
    elif check.returncode or not re.search(r"Status:.*\bConnected\b", check.stdout):
        warnings.append("Claude: check the Serena connection with claude mcp get serena.")


def pi_warnings(
    probe: Callable[..., subprocess.CompletedProcess[str]], warnings: list[str]
) -> None:
    reply = probe(
        "--offline",
        "--no-session",
        "--mode",
        "rpc",
        request='{"type":"get_available_models"}\n',
    )
    reply.check_returncode()
    if not json.loads(reply.stdout)["data"]["models"]:
        warnings.append("Pi: no models available. Check your provider or use /login in Pi.")


def client_warnings(host: str, binary: str) -> list[str]:
    """Check the caller's client without sending prompts or copying private output."""

    def probe(*args: str, request: str = "") -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PATH"] = env.get("LLMS_ORIGINAL_PATH", env["PATH"])
        return subprocess.run(  # noqa: S603 - resolved client and fixed arguments
            [binary, *args],
            cwd=ROOT,
            env=env,
            input=request,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )

    warnings: list[str] = []
    try:
        if host == "claude":
            claude_warnings(probe, warnings)
        elif host == "pi":
            pi_warnings(probe, warnings)
        elif host == "opencode":
            return opencode_warnings(probe)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        warnings.append(f"{host}: runtime check failed. Check the CLI in this shell.")
    return warnings


def doctor(target: str) -> dict[str, Any]:
    pins = [
        {
            "tool": name,
            "expected": spec["version"],
            "installed": installed_version(name),
        }
        for name, spec in manifest()["tools"].items()
    ]
    problems = [
        f"{t['tool']}: installed {t['installed'] or 'none'}, expected {t['expected']}; "
        "run ./bootstrap.sh tools:install"
        for t in pins
        if t["installed"] != t["expected"]
    ]
    for tool in tools().values():
        problems.extend(INSTALLERS[tool.installer].problems(tool))
    hosts: list[dict[str, Any]] = []
    warnings: list[str] = []
    for host in selected_hosts(target):
        runtime: list[str] = []
        reasons = host_problems(host)
        binary = shutil.which(host, path=os.environ.get("LLMS_ORIGINAL_PATH"))
        if not binary:
            warnings.append(
                f"{host}: CLI not found on PATH. Check installation and shell PATH (docs/setup.md)."
            )
        elif host == "codex" and not reasons:
            warnings.extend(codex_hook_warnings(binary))
        elif not reasons:
            runtime = client_warnings(host, binary)
            warnings.extend(runtime)
        problems.extend(
            f"{host}: {reason}; run ./bootstrap.sh agents:configure TARGET={host}"
            for reason in reasons
        )
        hosts.append(
            {
                "host": host,
                "configured": not reasons,
                "reasons": reasons,
                "client_available": bool(binary),
                "connection_verified": host == "opencode"
                and bool(binary)
                and not reasons
                and not runtime,
            }
        )
    skills = skill_health(target)
    problems.extend(skills["problems"])
    serena = serena_configuration()
    if serena.get("project_languages") == ["powershell"]:
        warnings.append(
            "Serena selected only PowerShell for this checkout. For Python symbols, set "
            "language_servers: [python, powershell] in .serena/project.local.yml."
        )
    if not serena["configured"]:
        problems.append(
            "Serena dashboard settings differ from agent-dependencies.json; "
            "run ./bootstrap.sh agents:configure"
        )
    return {
        "tools": pins,
        "serena": serena,
        "hosts": hosts,
        "skills": skills,
        "problems": problems,
        "healthy": not problems,
        "warnings": warnings,
        "disabled_integrations": [
            name
            for name, spec in manifest()["tools"].items()
            if spec.get("integration_enabled") is False
        ],
        "note": "Restart each client and try a query to verify the connection.",
    }


def print_hosts(result: dict[str, Any]) -> None:
    for host in result.get("hosts", []):
        if isinstance(host, str):
            print(f"host: {host}")
        else:
            state = host.get("action", "configured" if host.get("configured") else "NOT configured")
            print(f"{host['host']}: {state}")
            for limitation in host.get("limitations", []):
                print(f"  skipped (needs follow-up): {limitation}")
    skills = result.get("skills", {})
    if skills:
        print(f"Skill source: {skills['source']} ({skills['checkout']})")
    for host in skills.get("hosts", []):
        state = "match local source" if host["digest_verified"] else "some missing or changed"
        if host["conflicts"]:
            state += ", conflicting copies found"
        print(f"{host['host']} skills: {host['expected_count']} expected, {state}")


def print_tools(result: dict[str, Any]) -> None:
    if result.get("serena"):
        serena = result["serena"]
        print("Serena preferences: " + serena.get("action", f"configured={serena['configured']}"))
        if "project_action" in serena:
            print(f"Serena project in this checkout: {serena['project_action']}")
    for tool in result.get("tools", []):
        selected = tool.get("version", tool.get("pinned", tool.get("expected")))
        observed = tool.get("installed", tool.get("version"))
        update = f"; available {tool['latest']}" if "latest" in tool else ""
        print(f"{tool['tool']}: selected {selected}; installed {observed}{update}")


def emit(result: dict[str, Any], output: str) -> None:
    if output == "json":
        print(json.dumps(result, indent=2))
        return
    if result.get("error"):
        print(f"{result['command']}: {result['error']}")
        return
    for lock in result.get("locks", []):
        print(f"lock: {lock['action']}; {lock['lockfile']}")
    print_tools(result)
    print_hosts(result)
    for problem in result.get("problems", []):
        print(f"problem: {problem}")
    for warning in result.get("warnings", []):
        print(f"warning: {warning}")
    if result.get("disabled_integrations"):
        print("Disabled integrations: " + ", ".join(result["disabled_integrations"]))
    if result.get("note"):
        print(result["note"])


class UnknownToolError(ValueError):
    """`--tool` names a tool that is not in agent-dependencies.json."""


def require_known_tool(name: str) -> None:
    known = manifest()["tools"]
    if name not in known:
        raise UnknownToolError(f"unknown tool '{name}'; choose one of {', '.join(known)}")


def run_tool(name: str, extra_arguments: list[str]) -> int:
    """Run one pinned tool in the caller's directory and return its exit status."""
    spec = manifest()["tools"][name]
    if spec.get("integration_enabled") is False:
        raise RuntimeError(
            f"{name} is turned off "
            "(integration_enabled: false in agent-dependencies.json); "
            f"its license is at {spec.get('license_url')}"
        )
    if installed_version(name) != spec["version"]:
        raise RuntimeError(
            f"The pinned {name} is not installed. Run ./bootstrap.sh tools:install first."
        )
    arguments = extra_arguments[1:] if extra_arguments[:1] == ["--"] else extra_arguments
    cwd = Path(os.environ.get("LLMS_CALLER_CWD", str(Path.cwd())))
    command = tool_command(name)
    environment = tool_env()
    if name == "serena":
        environment["SERENA_HOME"] = str(serena_home())
        if arguments[:1] == ["start-mcp-server"]:
            command = serena_launch_command()
            arguments = arguments[1:]
        elif arguments[:2] in (["project", "health-check"], ["project", "index"]):
            command = serena_launch_command()
    return subprocess.run(  # noqa: S603 - runs the pinned tool the user asked for
        [*command, *arguments], check=False, cwd=cwd, env=environment
    ).returncode


def preview_result(target: str) -> dict[str, Any]:
    result = preview(target)
    result["tools"] = [
        {
            "tool": name,
            "pinned": spec["version"],
            "installed": installed_version(name),
            "integration_enabled": spec.get("integration_enabled", True),
        }
        for name, spec in manifest()["tools"].items()
    ]
    return result


def versions_result(target: str, *, latest: bool) -> dict[str, Any]:
    result: dict[str, Any] = {
        "tools": [
            {
                "tool": name,
                "pinned": spec["version"],
                "installed": installed_version(name),
                "source": spec["source"],
            }
            for name, spec in manifest()["tools"].items()
        ],
        "hosts": list(selected_hosts(target)),
        "writes": False,
    }
    if latest:
        for entry in result["tools"]:
            entry["latest"] = latest_version(entry["tool"])
    return result


class Command(NamedTuple):
    """A `--command` value: the task that runs it and how it produces its result."""

    task: str  # named in errors, so the message matches what the user typed
    result: Callable[[str], dict[str, Any]] | None  # None: `run` handles itself


def installed_versions(target: str) -> dict[str, Any]:
    return versions_result(target, latest=False)


def latest_versions(target: str) -> dict[str, Any]:
    return versions_result(target, latest=True)


def install_result(target: str) -> dict[str, Any]:
    return install()


def lock_result(target: str) -> dict[str, Any]:
    return lock()


COMMANDS: dict[str, Command] = {
    "install": Command("tools:install", install_result),
    "configure": Command("agents:configure", configure),
    "doctor": Command("doctor", doctor),
    "preview": Command("install:dry-run", preview_result),
    "versions": Command("deps:versions", installed_versions),
    "check": Command("deps:check", latest_versions),
    "run": Command("tools:run", None),
    "lock": Command("tools:lock", lock_result),
}


def parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command", choices=tuple(COMMANDS), required=True)
    parser.add_argument("--target", choices=("all", *ADAPTERS), default="all")
    parser.add_argument("--output", choices=("json", "text"), default="text")
    # The valid names come from agent-dependencies.json, so main() checks them.
    parser.add_argument("--tool")
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.command == "run" and not args.tool:
        parser.error("--command run requires --tool")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_arguments(argv)
    command = COMMANDS[args.command]
    try:
        # Check the manifest first, so a bad entry stops the command before any download.
        manifest()
        if args.tool:
            require_known_tool(args.tool)
        if command.result is None:
            return run_tool(args.tool, args.arguments)
        result = command.result(args.target)
        result["command"] = args.command
        emit(result, args.output)
        return 1 if result.get("problems") else 0
    except (ManifestError, UnknownToolError) as error:
        emit({"command": command.task, "error": str(error)}, args.output)
        return 1
    except (
        OSError,
        ValueError,
        RuntimeError,
        KeyError,
        subprocess.SubprocessError,
    ) as error:
        emit({"command": args.command, "error": str(error)}, args.output)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
