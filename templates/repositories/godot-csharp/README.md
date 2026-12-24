# Sample

Sample is a Godot C# starter. Open the beacon counter and select **Send a
flash**. The number rises from 0 to 1. Develop on Linux x64, Windows x64 or in
the Linux devcontainer. The required export targets Linux x64.

## Set up a copy

Copy the directory contents, including dotfiles, to a new directory. Check
the [platform prerequisites](docs/setup.md#native-setup) and review the
bootstrap, tool pins and checksums before running setup.

To rename Sample to Orchard before the initial commit:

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

To activate the agent instructions in this copy, rename `AGENTS.template.md`
to `AGENTS.md`, `CLAUDE.template.md` to `CLAUDE.md`, `llms.template.txt` to
`llms.txt` and `scripts/AGENTS.template.md` to `scripts/AGENTS.md`.

Initialize with `git init -b main` to match the GitHub workflow. For another
default branch, update the push branch in `.github/workflows/check.yml`.
Stage the files with `git add --all`. On Windows also run
`git add --chmod=+x -- bootstrap.sh scripts/show-file.sh` to record the
Linux script modes. Review and commit the initial files.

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
run `task test:e2e` for the headless check. The rest of this guide uses
`task` directly. Use the same `mise exec --` prefix when the pinned tools
are outside your PATH.

## Make your first edit

1. Change `InitialCount` in `src/Core/Counter.cs` from 0 to 2.
2. Update the initial count assertion in `tests/Sample.Tests/CounterTests.cs`
   and the `initialCount` and `expectedCount` values in
   `tests/Sample.Tests/HeadlessGameTests.cs` to 2 and 3.
3. Run `task run`. Select **Send a flash** and look for the change from 2 to 3.
   Run `task check` for routine validation and `task ci` for the full suite,
   including headless product tests.

Leaving the product expectations at 0 and 1 after updating the unit
assertion passes `task check` and fails `task ci`. See the
[test guide](docs/testing.md) for reports and rerun commands.

## More about this copy

- [Documentation](docs/README.md) covers setup, CI, worktrees, architecture
  and benchmarks.
- [Contributing](CONTRIBUTING.md) covers checks and dependency updates.
- [Security](SECURITY.md) covers reporting. Choose a license and a private
  reporting route before publishing.
