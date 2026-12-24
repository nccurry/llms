# Architecture

`src/Sample/Program.cs` maps command-line arguments to the greeting operation
and owns usage, exit status and output streams. `src/Sample/Greeting.cs`
constructs the greeting and is shared by the command, unit tests and benchmark.
`tests/Sample.Tests/PublishedGreetingTests.cs` starts the published DLL with the
pinned .NET host and checks the public contract.

[Taskfile.yml](../../Taskfile.yml) owns the order of development and CI checks.
See [testing](../testing.md) for the boundaries between those checks.
