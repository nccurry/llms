# Architecture

`sample/main.blood` maps command-line arguments to the greeting operation and
owns usage, exit status and output streams. `greeting/greeting.blood` builds the
greeting and is shared by the command, the unit tests and the benchmark.
`scripts/Test-Product.ps1` starts the compiled executable to check the public
contract.

Each package lists the system access it may use under `caps` in its
`package.blood`. The command may read its arguments and write to its streams.
The greeting has none, so Blood refuses file or network access there. Blood
does not block `std.perf` timers, so keep those out of logic that has to give
the same result every time.

[Taskfile.yml](../../Taskfile.yml) owns the order of development and CI checks.
See [testing](../testing.md) for the boundaries between those checks.
