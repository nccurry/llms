# Repository starters

Choose one directory to copy. Go, Rust, C# and Blood build the same greeting
CLI. Godot C# builds a counter game. All five include local checks, a
devcontainer and CI examples.

| Starter | Directory | Build and test tools |
| --- | --- | --- |
| [Go](go/README.md) | `go` | Go modules, golangci-lint and go test |
| [Rust](rust/README.md) | `rust` | Cargo, rustfmt and Clippy |
| [C#](csharp/README.md) | `csharp` | .NET SDK and xUnit |
| [Blood](blood/README.md) | `blood` | Blood packages, compiler checks and tests |
| [Godot C#](godot-csharp/README.md) | `godot-csharp` | Godot .NET, xUnit and Linux export |

For an existing repository, start with the [adoption checklist](ADOPTION.md).

## Development loop

Bootstrap installs the pinned tools through mise and runs `task setup`. Use
`task doctor` to diagnose the checkout, `task check` during development and
`task ci` to include the product tests that run in CI. Benchmarks and live
dependency audits run separately. Blood has no source formatter or dependency
audit. Its `task format` covers only the scripts, and it has no `task
deps:audit`.

When extending a copy, put commands in its Taskfile. Move branching and
cleanup into a local script when needed. Keep provider configuration focused
on the runner, environment and reports. Each copy works independently.

## Make a copy

Choose a destination outside this checkout that does not exist yet. Copy the
starter contents, including dotfiles, so its README sits at the new root.
Start from a clean source tree to avoid copying generated files. The examples
use Go. For another starter, replace the final directory name in the source
path with the directory from the table.

On Linux, from the catalog repository root:

```sh
mkdir "../A sample Ω" &&
    cp -a templates/repositories/go/. "../A sample Ω/" &&
    cd "../A sample Ω"
```

On Windows, from the catalog repository root in PowerShell:

```powershell
& {
    $destination = New-Item -ItemType Directory -Path '..\A sample Ω' -ErrorAction Stop
    Get-ChildItem -LiteralPath .\templates\repositories\go -Force -ErrorAction Stop | ForEach-Object {
        Copy-Item -LiteralPath $_.FullName -Destination $destination.FullName -Recurse -Force -ErrorAction Stop
    }
    Set-Location -LiteralPath $destination.FullName
}
```

Continue with the copy's README for the optional project rename, agent file
activation and setup. The copy can be used after the catalog is removed.
