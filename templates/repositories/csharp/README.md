# Sample

Sample is a C# command-line program that prints a greeting. The starter supports
Linux x64 and Windows x64 and includes a Linux devcontainer.

The sample uses a C# 15 union on .NET 11. [Greeting.Create](src/Sample/Greeting.cs)
returns either a greeting string or a typed `MissingName` error. The
[CLI](src/Sample/Program.cs) matches both cases and owns the exit codes.
Add a case to `GreetingResult` to see the compiler flag an incomplete match.

## Set up a copy

Check the [platform prerequisites](docs/setup.md#native-setup). On Linux, use
Bash. On Windows, use PowerShell. Before running the bootstrap script for your
platform, read it along with `mise.toml`, `mise.lock`, `Taskfile.yml` and
`scripts/`.

If you want to rename the project, do that before the initial commit. For
example, use `Orchard` for solution, project, namespace and command names:

1. Rename `Sample.slnx` and the project files and directories under `src/`,
   `tests/` and `benchmarks/`. Replace `Sample` with `Orchard` in project and
   solution paths, project references, C# namespace declarations and imports,
   and the `PRODUCT` variable in `Taskfile.yml`.
2. In the test and benchmark `packages.lock.json` files, rename the project
   reference key `"sample"` to `"orchard"`. Keep third-party package versions
   and hashes as they are. Usage text derives its name from the assembly.
3. Update the project name and paths in the README, the agent files and the
   [architecture guide](docs/architecture/README.md). Search for `Sample` to
   find any other product identifiers.

To activate the agent files in this copy, rename `AGENTS.template.md` to
`AGENTS.md`, `CLAUDE.template.md` to `CLAUDE.md`, `llms.template.txt` to
`llms.txt` and `scripts/AGENTS.template.md` to `scripts/AGENTS.md`.

For a new repository, run `git init -b main` to match the GitHub workflow.
If you use a different default branch, update `on.push.branches` in
`.github/workflows/check.yml`. Stage the files with `git add --all`. If staging
on Windows, record the Linux script modes explicitly with
`git add --chmod=+x -- bootstrap.sh scripts/show-file.sh`.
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

1. In `src/Sample/Greeting.cs`, change the greeting prefix from `Hello` to
   `Welcome`.
2. Update the matching unit and end-to-end expectations in
   `tests/Sample.Tests/`. Keep the invalid-input cases.
3. Run `task run -- greet Ada` and look for `Welcome, Ada!`. Run `task check`
   for routine validation and `task ci` for the full suite, including the
   end-to-end test of the published application.

If you leave only the end-to-end greeting expectation at its old value,
`task check` passes and `task ci` fails. See the [test guide](docs/testing.md)
for the affected checks and reports.

## More about this copy

- [Documentation](docs/README.md) covers setup and troubleshooting, CI,
  worktrees, architecture and benchmarks.
- [Contributing](CONTRIBUTING.md) covers checks and dependency updates.
- [Security](SECURITY.md) covers reporting. Choose a license and a private
  reporting route before publishing your project.
