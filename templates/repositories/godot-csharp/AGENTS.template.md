# Sample agent instructions

- Use the commands in [Taskfile.yml](Taskfile.yml). Run `task check` for
  routine validation and `task ci` for the full suite including the headless
  product checks. Use `task format` for intentional formatting changes.
- Keep the counter simulation in Core and the Godot input and display in the
  scene. Update the unit and product assertions when changing the counter.
- Follow the [setup guide](docs/setup.md) for engine and SDK pins. Keep
  dependency updates explicit and generated files under ignored directories.
- Use named tasks for automation. For a one-off check, run
  `task test:adhoc -- executable arguments` so it gets the same local CPU
  limits. Keep interactive runs and benchmarks on their own tasks.
- Confirm the active checkout before editing. See [worktrees](docs/worktrees.md)
  for output ownership, reports and worker settings.
- See the [docs index](docs/README.md) for test and script guidance.
