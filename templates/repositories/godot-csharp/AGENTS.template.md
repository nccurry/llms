# Sample agent instructions

- Use the commands in [Taskfile.yml](Taskfile.yml). Run `task check` for
  routine validation and `task ci` for the full suite, including the
  end-to-end tests. Use `task format` for intentional formatting changes.
- Change unit and end-to-end expectations together when changing the counter.
  Keep the real button click in the end-to-end test.
- Follow the [setup guide](docs/setup.md) for the pinned tools. Keep dependency
  updates explicit and generated output under ignored directories.
- Use named tasks for automation. For a one-off check, run
  `task test:adhoc -- executable arguments` so it gets the same local CPU
  limits. Keep interactive runs and benchmarks on their own tasks.
- Confirm the active checkout before editing. See [worktrees](docs/worktrees.md)
  for output ownership, reports and worker settings.
- See the [docs index](docs/README.md) for script conventions and test guidance.

## Godot C#

- Keep the counter simulation in `src/Core/`, free of Godot types. Keep input
  and display in the scene and its script.
- When you rename a scene node, update the paths in `game/Main.cs`.
- Keep nullable reference types on. Fix warnings instead of suppressing them.
- Put package versions in `Directory.Packages.props` and shared settings in
  `Directory.Build.props`. Refresh both sets of locks as the
  [setup guide](docs/setup.md#updating-tools-and-dependencies) says.
