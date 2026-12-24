# Decisions

Keep Task as the entry point for required checks on developer machines and in
CI. This keeps the command and its dependencies visible in one place when the
checks change.

Use the .NET standard library to parse the example command and launch the
published application. Use xUnit v3 with the VSTest adapter for discovery,
validation and TRX reports. Revisit the runner when another supported runner
can enforce the same discovery and reporting checks.

Use BenchmarkDotNet's in-process toolchain to measure greeting construction
in a Release build using already restored packages. Revisit the toolchain
when a benchmark needs launches under multiple runtimes.

Add a decision here when a change has a lasting trade-off. Record the choice,
the reason and when to revisit it.
