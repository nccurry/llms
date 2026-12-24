# Four sample projects

[Back to the proposal](repository-starters.md). These are candidate commands for implementation trials. No versions have been certified together. Resolve current stable releases when building each sample, record exact versions and test a clean restore. Make updates deliberate. Reject floating tool versions in required jobs.

## Go console

[Go CLI template](https://github.com/carvalhocaio/go-template) demonstrates a small formatter, vulnerability and race workflow. Use the [Go module layout guidance](https://go.dev/doc/modules/layout) to keep implementation private. Skip a CLI framework for one verb.

- Put main in `cmd/sample/main.go`, logic and table tests in `internal/greeting/`, external tests in `tests/e2e/`. Give the module an obvious replaceable path. Keep the supported minimum in go.mod and the exact CI compiler in mise. Check they agree. Set GOTOOLCHAIN=local during strict validation to expose unexpected downloads.
- Restore with `go mod download`. Check `go mod verify` and `go mod tidy -diff`. Commit go.sum when it exists. Build with `go build -mod=readonly -trimpath -o <binary> ./cmd/sample`.
- Configure golangci-lint v2 with [gofumpt and goimports](https://golangci-lint.run/docs/formatters/). Use `golangci-lint config verify`, `golangci-lint fmt --diff` and `golangci-lint run ./...`. Keep errcheck, govet, staticcheck, ineffassign and unused. Explain narrow exceptions. Run govulncheck in the audit lane.
- Run `go test -mod=readonly ./...`. Use an e2e build tag to avoid double runs. Use `go test -tags=e2e -count=1 ./tests/e2e` with an absolute binary path and context deadline via os/exec. Run race checks on a supported Linux toolchain with a C compiler. Keep required checks explicit if a platform lacks support.
- Benchmark greeting construction with [testing.B.Loop](https://go.dev/blog/testing-b-loop). Run `go test -run '^$' -bench . -benchmem -count 10 ./internal/...`. Compare repeated samples with [benchstat](https://pkg.go.dev/golang.org/x/perf/cmd/benchstat). Keep fixture setup outside the timed loop.

## Rust console

[Rust GitHub Template](https://rust-github.github.io/) shows how to start from a ready project. A single crate is sufficient. Postpone cargo-generate until substitutions warrant it.

- Keep Cargo.toml, Cargo.lock, rust-toolchain.toml with rustfmt and clippy, src/main.rs, src/lib.rs, tests/cli.rs and benches/greeting.rs. Use stable edition 2024 and an exact stable compiler. Let rustup read that pin. Let mise own auxiliary binaries. Declare a minimum compiler only if tested.
- Run `cargo fetch --locked`, `cargo fmt --all -- --check`, `cargo clippy --locked --all-targets -- -D warnings` and `cargo build --locked`. Use [Clippy](https://doc.rust-lang.org/clippy/usage.html) with targeted extra lints. Forbid unsafe code in this pure example. Add a feature matrix only when features appear. Audit with cargo-deny and a reviewed policy.
- Run `cargo test --locked --lib`, `cargo test --locked --doc` and separately `cargo test --locked --test cli`. Use [assert_cmd](https://github.com/assert-rs/assert_cmd) and predicates against the Cargo-built executable. Add [nextest](https://nexte.st/) when parallel scheduling or JUnit is useful. Retain explicit doctest coverage.
- Use [Criterion](https://docs.rs/criterion/latest/criterion/macro.criterion_main.html) as a dev dependency with harness disabled for the named bench. Run `cargo bench --locked --bench greeting`. Use std::hint::black_box where needed. Preserve the report directory and record the compiler and build profile.

## C# console

[Ardalis CleanArchitecture](https://github.com/ardalis/CleanArchitecture) offers template variants. Adopt the small-solution approach and explicit test boundaries. A greeting does not need service layers, a database or hosting abstractions.

- Use Sample.slnx, src/Sample, tests/Sample.Tests, tests/Sample.E2E and benchmarks/Sample.Benchmarks. Use global.json for a supported stable SDK with explicit roll-forward policy, Directory.Build.props for shared build settings and Directory.Packages.props for central package versions. Commit applicable packages.lock.json files and restore with `dotnet restore Sample.slnx --locked-mode`.
- Enable nullable, deterministic builds, code style during build, warnings as errors and [recommended analyzers](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/configuration-options). Pin the analysis baseline to the SDK line. Use .editorconfig for specific severities. Run [dotnet format](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format) with `Sample.slnx --verify-no-changes --no-restore`, then `dotnet build Sample.slnx -c Release --no-restore`. Avoid a second identical build for lint.
- Prefer xUnit v3 with a compatible [Microsoft.Testing.Platform configuration](https://learn.microsoft.com/dotnet/core/testing/unit-testing-platform-integration-dotnet-test). Verify the installed SDK and every adapter support that runner. Run each test project explicitly, for example `dotnet test --project tests/Sample.Tests/Sample.Tests.csproj -c Release --no-build` in native MTP mode. Fail on zero discovery.
- Publish the sample to a fresh directory. Launch the published DLL through dotnet with ProcessStartInfo.ArgumentList, UseShellExecute false and both streams redirected. Drain both asynchronously, await with a deadline and terminate the child tree on timeout. Verify the working directory contains no source files.
- Run [BenchmarkDotNet](https://benchmarkdotnet.org/GettingStarted.htm) in a separate Release console project with MemoryDiagnoser. Use BenchmarkSwitcher to forward filters. Save the environment summary, allocation table and raw reports. Keep it outside routine test discovery.

## Godot with C#

[Chickensoft GodotGame](https://github.com/chickensoft-games/GodotGame) demonstrates local and CI tests and debug configurations. Keep the game runnable without a specific IDE. Use C# because the local reference uses it. A GDScript variant would need its own lint and test choices.

- Place project.godot, the game csproj, scenes, assets and export_presets.cfg under game/. Keep src/Core, tests and benchmarks outside the import tree. Track source assets and required UID sidecars. Ignore .godot, .NET build output, export credentials and local editor data.
- Verify the [Godot .NET editor](https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/), Godot.NET.Sdk, export templates and .NET target as one tested combination. Use the matching .NET editor in the devcontainer. Cache downloaded archives by version and checksum. Keep a pure logic test runnable without an engine.
- Build C# and run `godot --headless --path game --import` on a clean tree. Check logs for missing resources and script errors. Run a focused scene test with [GdUnit4 .NET](https://godot-gdunit-labs.github.io/gdUnit4/latest/csharp_project_setup/csharp-setup/) when engine behavior is needed. Validate its adapter independently before sharing the console runner settings.
- For the black-box test, create an output directory and use the [headless export command](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) with a committed Linux preset and absolute destination. Launch the exported binary with `--headless -- --smoke` and an isolated user directory. Load the real main scene, apply one deterministic input, verify a visible state counter via a result record and quit explicitly. Reject invalid input. A timeout, missing record or wrong state fails even if exit status is zero.
- Use BenchmarkDotNet for pure simulation. For engine performance, replay fixed inputs after warmup and record frame counts and elapsed time with engine version and renderer. Headless timing cannot establish a GPU frame budget. Defer screenshot comparisons to a controlled graphical runner.

## Evidence shared by all four

Run process tests without package downloads, credentials or access to a developer's home configuration. Use a temporary working directory containing spaces. Check exact stdout, stderr and exit status, including a Unicode argument and invalid input. Keep raw diagnostics under ignored `artifacts/e2e/<run>/`. Verify failure detection by changing the expected response once.

Store timing data under `artifacts/bench/<run>/` with revision, tool versions, build flags, OS, CPU, sample size and command. Measure a fixed input. Compare runs on the same machine class. Start with informational reports. Introduce thresholds only after measuring variance and agreeing on a meaningful regression size.
