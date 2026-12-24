# Architecture

`src/main.rs` maps command-line arguments to the greeting operation and owns
usage, exit status and output streams. `src/lib.rs` builds the greeting
and is shared by the command and the Criterion benchmark. `tests/e2e.rs`
starts the compiled executable to check the public contract.

[Taskfile.yml](../../Taskfile.yml) owns the order of development and CI checks.
See [testing](../testing.md) for the boundaries between those checks.
