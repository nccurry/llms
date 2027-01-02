# Decisions

Keep Task as the entry point for required checks on developer machines and in
CI. This keeps the command and its dependencies visible in one place when the
checks change.

Use one main scene with a real UI button. Keep the deterministic counter step in
Core so routine tests and benchmarks run without Godot. The end-to-end tests run
the main scene on both platforms and the exported Linux game.

Use xUnit v3 with VSTest discovery and report validation. Use BenchmarkDotNet's
in-process toolchain to measure the simulation with pinned dependencies.
Follow the [setup guide](../setup.md) when updating the engine or SDK.

Add a decision here when a change has a lasting trade-off. Record the choice,
the reason and when to revisit it.
