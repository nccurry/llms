# Decisions

## One game scene with an engine-independent counter

The main scene exercises a real UI button. Keep the deterministic counter step
in Core so routine tests and benchmarks run without Godot. The smoke harness
exercises the main scene on both platforms and the packaged Linux game.

## Shared .NET checks

Use xUnit v3 with VSTest discovery and report validation. Use BenchmarkDotNet's
in-process toolchain to measure the simulation with pinned dependencies.
Follow the [setup guide](../setup.md) when updating the engine or SDK.
