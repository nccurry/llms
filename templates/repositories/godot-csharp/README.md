# Sample

Sample is a Godot C# game that counts button presses. The starter supports
development on Linux x64 and Windows x64 and includes a Linux devcontainer. It
exports the game for Linux x64.

The counter step is a pure function in [Counter.Advance](src/Core/Counter.cs),
so its tests and benchmark run without the engine. The
[scene script](game/Main.cs) owns the button and the display.

## Set up a copy

Check the [platform prerequisites](docs/setup.md#native-setup). On Linux, use
Bash. On Windows, use PowerShell. Before running the bootstrap script for your
platform, read it along with `mise.toml`, `mise.lock`, `Taskfile.yml` and
`scripts/`.

If you want to rename the project, do that before the initial commit. For
example, use `Orchard` for solution, project, namespace and assembly names:

1. Rename `Sample.slnx` and the project files under `game/`, `src/Core/`,
   `tests/` and `benchmarks/`. Rename the `Sample.Tests` and
   `Sample.Benchmarks` directories as well.
2. Update project references, solution paths, C# namespaces and imports, and
   the `PRODUCT` variable in `Taskfile.yml`. In `game/project.godot` update
   the name, custom user directory and assembly name. In
   `game/export_presets.cfg` change the executable name in `export_path`
   and keep the preset name `Linux`.
3. In the game, test and benchmark package lock files replace the project
   dependency key `"sample.core"` with `"orchard.core"` wherever it occurs.
   Preserve third-party versions and hashes.
4. Search for `Sample` and update references to the product in docs and agent
   guides. Keep the names of the scene, script and scene nodes.

To activate the agent files in this copy, rename `AGENTS.template.md` to
`AGENTS.md`, `CLAUDE.template.md` to `CLAUDE.md`, `llms.template.txt` to
`llms.txt` and `scripts/AGENTS.template.md` to `scripts/AGENTS.md`.

For a new repository, run `git init -b main` to match the GitHub workflow.
If you use a different default branch, update `on.push.branches` in
`.github/workflows/check.yml`. Stage the files with
`git add --all`. If staging on Windows, record the Linux script modes
explicitly with `git add --chmod=+x -- bootstrap.sh scripts/show-file.sh`.
Check the staged files and make the initial commit.

From the copy's root, run the commands for your platform. The mise executable
path also works from a fresh shell opened at the project root.

```sh
./bootstrap.sh
./.tools/bin/mise exec -- task run
```

```powershell
.\bootstrap.ps1
.\.tools\bin\mise.exe exec -- task run
```

`task run` opens the game on a graphical desktop. On a terminal-only host,
run `task test:e2e` for the headless check. In a shell with the pinned tools on
PATH, the rest of this guide uses `task` directly. Otherwise, use the same
`mise exec --` prefix as above.

## Make your first edit

1. Change `InitialCount` in `src/Core/Counter.cs` from 0 to 2.
2. Update the initial count assertion in `tests/Sample.Tests/CounterTests.cs`
   and the `initialCount` and `expectedCount` values in
   `tests/Sample.Tests/HeadlessGameTests.cs` to 2 and 3.
3. Run `task run`. Select **Send a flash** and look for the change from 2 to 3.
   Run `task check` for routine validation and `task ci` for the full suite,
   including the headless end-to-end tests.

If you leave only the end-to-end count expectations at their old values,
`task check` passes and `task ci` fails. See the [test guide](docs/testing.md)
for the affected checks and reports.

## More about this copy

- [Documentation](docs/README.md) covers setup and troubleshooting, CI,
  worktrees, architecture and benchmarks.
- [Contributing](CONTRIBUTING.md) covers checks and dependency updates.
- [Security](SECURITY.md) covers reporting. Choose a license and a private
  reporting route before publishing your project.
