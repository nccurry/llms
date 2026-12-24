# Architecture

`cmd/sample/` maps command-line arguments to the greeting operation and owns
usage, exit status and output streams. `internal/greeting/` constructs the
greeting and is shared by the command, unit tests and benchmark. `tests/e2e/`
starts the compiled executable to check the public contract.

[Taskfile.yml](../../Taskfile.yml) owns the order of development and CI checks.
See [testing](../testing.md) for the boundaries between those checks.
