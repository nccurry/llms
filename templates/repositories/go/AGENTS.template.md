# Sample agent instructions

- Use the commands in [Taskfile.yml](Taskfile.yml). Run `task check` for routine
  validation and `task ci` for the full suite, including the end-to-end tests.
  Use `task format` for intentional formatting changes.
- Change unit and end-to-end expectations together when changing the command's
  output. Keep stdout, stderr and exit status checks in the end-to-end tests.
- Follow the [setup guide](docs/setup.md) for the pinned tools. Keep dependency
  updates explicit and generated output under ignored directories.
- Use named tasks for automation. For a one-off check, run
  `task test:adhoc -- executable arguments` so it gets the same local CPU
  limits. Keep interactive runs and benchmarks on their own tasks.
- Confirm the active checkout before editing. See [worktrees](docs/worktrees.md)
  for output ownership, reports and worker settings.
- See the [docs index](docs/README.md) for script conventions and test guidance.

## Go

- Keep packages under `internal/` unless another module has to import them.
- Return errors with context, as in `fmt.Errorf("load config: %w", err)`.
- Put unit tests in `_test.go` files beside the code. Use table tests for cases
  that share one rule.
- Name the linter and give a reason in every `//nolint` comment.
