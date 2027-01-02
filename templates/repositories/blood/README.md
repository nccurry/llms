# Sample

Sample is a Blood command-line program that prints a greeting. The starter supports
Linux x64 and Windows x64 and includes a Linux devcontainer.

The sample has two packages. [greeting](greeting/greeting.blood) builds the
greeting. Its `caps`, the list of system access a package may use, is empty, so
it cannot reach files or the network. The [command](sample/main.blood) lists the
access it needs and owns the exit codes. Call `std.sys.Fs.read_text` in
`greeting` to see the compiler refuse it.

## Set up a copy

Check the [platform prerequisites](docs/setup.md#native-setup). On Linux, use
Bash. On Windows, use PowerShell. Before running the bootstrap script for your
platform, read it along with `mise.toml`, `mise.lock`, `Taskfile.yml` and
`scripts/`.

If you want to rename the project, do that before the initial commit. For
example, use `Orchard` in headings and `orchard` for the package, folder and
command:

1. Move `sample/` to `orchard/` and change `"sample"` to `"orchard"` under
   `members` in `workspace.blood`.
2. In `orchard/package.blood`, change `name` to `"orchard"` and `entry` to
   `"orchard.main"`. In `orchard/main.blood`, change `namespace sample` to
   `namespace orchard` and `sample` in the usage text to `orchard`.
3. Change `PRODUCT` in `Taskfile.yml` to `orchard`. The executable and the
   end-to-end test use this name.
4. Update project names and paths in the README, agent files and
   [architecture guide](docs/architecture/README.md). Search case-insensitively
   for other product names.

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

1. In `greeting/greeting.blood`, change the greeting prefix from `Hello` to
   `Welcome`.
2. Update the matching expectations in `greeting/greeting_tests.blood` and
   `scripts/Test-Product.ps1`. Keep the invalid-input cases.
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
