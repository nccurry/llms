# Sample

Sample is a Go command-line program that prints a greeting. The starter supports
Linux x64 and Windows x64 and includes a Linux devcontainer.

The sample has one command and one internal package.
[greeting.For](internal/greeting/greeting.go) builds the greeting, and other
modules cannot import it. The [command](cmd/sample/main.go) takes its arguments
and streams as parameters and owns the exit codes.

## Set up a copy

Check the [platform prerequisites](docs/setup.md#native-setup). On Linux, use
Bash. On Windows, use PowerShell. Before running the bootstrap script for your
platform, read it along with `mise.toml`, `mise.lock`, `Taskfile.yml` and
`scripts/`.

If you want to rename the project, do that before the initial commit. For
example, use `Orchard` in headings and `orchard` for the command and folder:

1. Change the module in `go.mod` from `example.com/sample` to your module path,
   such as `example.com/orchard`. Change imports of that module to match.
2. Move `cmd/sample/` to `cmd/orchard/`, change `PRODUCT` in `Taskfile.yml`
   to `orchard` and update the usage text in `cmd/orchard/main.go`. The
   end-to-end test derives the expected command name from the executable.
3. Update project names and command paths in the README, agent files and
   [architecture guide](docs/architecture/README.md). Search for `sample`
   case-insensitively to find any other product identifiers. Keep third-party
   dependency versions and checksums as they are.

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
./.tools/bin/mise exec -- task run -- greet Ada
```

```powershell
.\bootstrap.ps1
.\.tools\bin\mise.exe exec -- task run -- greet Ada
```

The program prints `Hello, Ada!`. In a shell with the pinned tools on PATH,
the rest of this guide uses `task` directly. Otherwise, use the same
`mise exec --` prefix as above.

## Make your first edit

1. In `internal/greeting/`, change the greeting prefix from `Hello` to `Welcome`.
2. Update the matching unit expectations in that directory and the end-to-end
   expectations in `tests/e2e/`. Keep the invalid-input cases.
3. Run `task run -- greet Ada` and look for `Welcome, Ada!`. Run `task check`
   for routine validation and `task ci` for the full suite, including the
   end-to-end test of the executable.

If you leave only the end-to-end greeting expectation at its old value,
`task check` passes and `task ci` fails. See the [test guide](docs/testing.md)
for the affected checks and reports.

## More about this copy

- [Documentation](docs/README.md) covers setup and troubleshooting, CI,
  worktrees, architecture and benchmarks.
- [Contributing](CONTRIBUTING.md) covers checks and dependency updates.
- [Security](SECURITY.md) covers reporting. Choose a license and a private
  reporting route before publishing your project.
