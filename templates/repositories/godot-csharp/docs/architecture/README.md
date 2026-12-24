# Architecture

`game/project.godot` starts `game/Main.tscn`. The scene owns the layout
and `game/Main.cs` handles the button, display and smoke mode. Both
interactive and headless launches use the same button and pure
`Counter.Advance` operation from `src/Core/Counter.cs`.

The root solution builds the game, engine-independent core, xUnit tests and
BenchmarkDotNet project. Godot finds that solution through the
`project/solution_directory` setting. The Linux export preset lives alongside
the Godot project.

[Taskfile.yml](../../Taskfile.yml) owns the order of development and CI checks.
See the [test guide](../testing.md) for checks and diagnostics.
