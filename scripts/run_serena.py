"""Run Serena commands that start language servers with a direct .NET host."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

# Serena 2.1.0's Roslyn server requires .NET 10 or later.
ROSLYN_RUNTIME_MAJOR = 10


def dotnet_directories() -> Iterator[Path]:
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        path = Path(directory)
        if path.is_absolute():
            yield path

    for variable in ("DOTNET_ROOT", "ProgramFiles", "ProgramW6432"):
        value = os.environ.get(variable)
        if value and Path(value).is_absolute():
            yield Path(value) if variable == "DOTNET_ROOT" else Path(value) / "dotnet"

    user = Path.home()
    yield user / ".dotnet"
    if os.name != "nt":
        yield Path("/usr/share/dotnet")
        yield Path("/usr/local/share/dotnet")

    mise_default = user / "AppData/Local/mise" if os.name == "nt" else user / ".local/share/mise"
    data_home = os.environ.get("XDG_DATA_HOME")
    mise_roots = [mise_default]
    if data_home:
        mise_roots.insert(0, Path(data_home) / "mise")
    mise_data_dir = os.environ.get("MISE_DATA_DIR")
    if mise_data_dir:
        mise_roots.insert(0, Path(mise_data_dir))
    for root in mise_roots:
        if root.is_absolute():
            installs = root / "installs/dotnet"
            yield from sorted(installs.glob("*"), reverse=True)


def direct_dotnet_hosts() -> Iterator[Path]:
    executable = "dotnet.exe" if os.name == "nt" else "dotnet"
    seen: set[Path] = set()
    for directory in dotnet_directories():
        host = directory / executable
        if not host.is_file():
            continue
        host = host.resolve()
        # The real host sits beside host/fxr. A mise shim can have the same filename.
        if host in seen:
            continue
        seen.add(host)
        if not os.access(host, os.X_OK) or not (host.parent / "host/fxr").is_dir():
            continue
        for runtime in (host.parent / "shared/Microsoft.NETCore.App").glob("*"):
            major = runtime.name.partition(".")[0]
            if runtime.is_dir() and major.isdecimal() and int(major) >= ROSLYN_RUNTIME_MAJOR:
                yield host
                break


def selects_sdk(host: Path, project: Path) -> bool:
    try:
        # Let .NET apply global.json, including the checkout's roll-forward policy.
        return (
            subprocess.run(  # noqa: S603 - an installed host with the .NET layout
                [str(host), "--version"], cwd=project, capture_output=True, timeout=5, check=False
            ).returncode
            == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        return False


def configure_dotnet(project: Path | None) -> None:
    if project is not None and any(
        (directory / "global.json").is_file() for directory in (project, *project.parents)
    ):
        host = next((host for host in direct_dotnet_hosts() if selects_sdk(host, project)), None)
        if host is None:
            raise RuntimeError(
                f"The SDK required by global.json in {project} is unavailable. "
                f"Put a dotnet installation with that SDK and a .NET {ROSLYN_RUNTIME_MAJOR}+ "
                "runtime on PATH."
            )
    else:
        host = next(direct_dotnet_hosts(), None)
    if host is not None:
        if os.name == "nt":
            # Python's executable search can otherwise look in cwd ahead of PATH.
            os.environ["NODEFAULTCURRENTDIRECTORYINEXEPATH"] = "1"
        os.environ["PATH"] = str(host.parent) + os.pathsep + os.environ.get("PATH", "")


def main(arguments: list[str]) -> int:
    # Use Serena's installed interpreter and CLI parser. Running the command here means
    # the MCP client owns the same process that runs Serena, including its stdio.
    import click  # noqa: PLC0415  # pyright: ignore[reportMissingImports]
    from serena.cli import find_project_root, top_level  # noqa: PLC0415  # pyright: ignore[reportMissingImports]

    if arguments[:2] in (["project", "health-check"], ["project", "index"]):
        prefix, operation, *arguments = arguments
        command = top_level.commands[prefix].commands[operation]
        program = f"serena {prefix} {operation}"
    else:
        command = top_level.commands["start-mcp-server"]
        program = "serena start-mcp-server"
    try:
        with command.make_context(program, arguments) as context:
            selected = context.params.get("project_file_arg") or context.params["project"]
            if context.params.get("project_from_cwd") and selected is None:
                selected = find_project_root()
            project = Path(selected).resolve() if selected and Path(selected).is_dir() else None
            try:
                configure_dotnet(project)
            except RuntimeError as error:
                raise click.ClickException(str(error)) from error
            command.invoke(context)
    except click.ClickException as error:
        error.show()
        return error.exit_code
    except click.exceptions.Exit as error:
        return error.exit_code
    except (click.Abort, KeyboardInterrupt):
        print("Aborted!", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
