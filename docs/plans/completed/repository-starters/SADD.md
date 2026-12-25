# Repository starter architecture and design

## Design Goal

Optimize for the first successful edit and for the first change in a mature repository. Use one recognizable command for the same outcome across stacks. Let the language and product determine how that command works.

## Context And Boundaries

The strongest patterns observed in the source review solve different problems. These observations guide the pilots. Only the [acceptance cases](FIXTURES.md) demonstrate that they work in a new context.

| Observed practice | Carry into every relevant starter | Add only when needed |
| --- | --- | --- |
| Container builds separate registry diagnostics from image identity | Pin inputs, verify the selected image and test a cold build | Prebuild by digest when cold start costs justify it |
| Large workspaces test change selection against the full proposed change | Run all required checks by default | Test selectors against full diffs and run all checks on unknown inputs before enabling skips |
| Game packaging tests launch extracted products with disposable profiles | Exercise delivered files away from source and developer state | Graphical and platform package tests for supported targets |
| Cross-platform builds exercise CI policy against event and image cases | Keep provider policy small and explicit | Add table-driven cases before branching on events, caches or platforms |
| Tiered tests reject missing or malformed discovery records | Fail empty required suites and retain failures | Check that every discovered test has a tier when suites split |

## Decisions And Alternatives

| Decision or option | Status | Reason |
| --- | --- | --- |
| Four complete directories and a short manual rename checklist | Selected | A plain copy works offline before setup, across filesystems, and survives deletion of the catalog. |
| Shared scripts linked back to the catalog | Rejected | A symlink can break in a new checkout, archive or Windows environment. |
| One small optional copy helper | Deferred | Add only if the pilot shows repeated copy mistakes. It must refuse nonempty destinations and leave manual copy supported. |
| Shared task names and fixtures | Selected | Compare observable behavior while keeping native debugging and build tools available. |
| Shared runtime library or template generator | Deferred | Revisit only when demonstrated maintenance costs exceed the cost of another dependency. |

## Distribution and setup

1. Store each example as ordinary files. Preserve dotfiles, LF shell scripts and executable bits. Use working sample names with a short list of exact substitutions. Include module paths, project references, assembly names and export presets where applicable. Document any identity-only lockfile edits in the rename checklist, including the Rust package name in Cargo.lock. Complete those edits before recording the renamed baseline. Preserve third-party versions and checksums. Keep original license selection with the adopter.
2. Bootstrap resolves its own root, obtains a pinned, checksum-verified mise if needed and installs the pinned Task only. Document configuration review before trust. Avoid automatic trust of unrelated parent files. Supply a process-local PATH and a fresh-shell invocation.
3. Invoke `mise exec -- task setup` using the resolved executable. Setup installs the remaining tools, runs doctor and restores dependencies. Keep Taskfile parsing free of SDK probes. Disable implicit installation during verification. Use ordered Task calls for steps that consume prior output. Reserve parallel dependencies for independent work.
4. Commit mise.toml and mise.lock with supported platform resolutions. Keep native SDK pins authoritative. Verify a clean locked restore per platform and document the explicit update command. Pin tested stable versions during implementation. Avoid a parallel mise task catalog.
5. Keep one small Taskfile until a coherent section needs separation. Simple commands stay visible. Move branching, process capture and cleanup into named helpers. Put shared functions in a small local library only when two callers need them.

## Language choices and scripts

| Copy | Layout and checks | Product proof and measurement |
| --- | --- | --- |
| Go | `cmd/sample`, `internal/greeting`, `tests/e2e`. Align go.mod with the mise compiler. Verify modules and tidy diff. Use golangci-lint v2, gofumpt, goimports, staticcheck and govulncheck. | Native tests and os/exec. Add race checks on supported Linux. Measure greeting construction with testing.B.Loop and compare repeated samples with benchstat. |
| Rust | One edition 2024 crate with src/lib.rs and src/main.rs. Use rust-toolchain.toml, Cargo.lock, rustfmt, Clippy with warnings denied and cargo-deny. | Cargo unit tests and doctests, separate assert_cmd integration tests, Criterion bench. Add nextest when scheduling or reports warrant it. |
| C# | One .slnx with src, tests and benchmarks. global.json owns the SDK. Centralize package versions, lock restores, enable nullable checks, recommended analyzers and warnings as errors. Run dotnet format in verify mode. | Use xUnit v3 with a compatible runner. Launch the published application with ProcessStartInfo.ArgumentList. Run BenchmarkDotNet in Release. |
| Godot C# | Keep game/project.godot, scenes and export presets separate from src/Core, pure tests and benchmarks. Match the .NET editor, SDK and export templates. Track required asset metadata and ignore editor caches and credentials. | Run pure tests, a headless scene check and an exported Linux smoke test. Trial GdUnit4 only if needed. Measure a deterministic simulation step with BenchmarkDotNet. |

Use bounded child processes, separate streams, unique ignored output directories and retained diagnostics. Keep benchmark samples separate from routine CI. Establish variance before adding thresholds. Headless timing cannot prove graphical performance.

Supply Bash and PowerShell examples and scope their rules to scripts. Bash uses strict mode, quoted arrays, help, two spaces, ShellCheck and shfmt. Keep POSIX bootstrap portable with `set -eu` if used. Sourced libraries leave caller options alone. PowerShell uses approved verbs, typed parameters, four spaces, native argument arrays, immediate exit checks, try/finally cleanup, PSScriptAnalyzer and Pester. Test the promised bootstrap shell before depending on installed pwsh. Keep one implementation per operation after setup.

## Concurrent worktrees

Add a short `docs/worktrees.md` and link it from the agent instructions. Confirm the active checkout before edits, use focused tests during feature work and run full validation on the integrated revision. Leave worktree creation, cleanup and agent scheduling to the developer's tools.

- Bootstrap uses its own script directory. Source-only builds and tests work without Git metadata. Run `git rev-parse --is-inside-work-tree --show-prefix` from the checkout. Require success, a true worktree flag and an empty prefix. Reading the flag first keeps it separate from multiline prefixes and avoids decoding a Unicode absolute path through the console. Use Git to locate its administrative files. Doctor reports the checkout root, branch or detached revision, output paths and worker settings. If Windows, WSL or container paths disagree, explain how to use the owning Git environment or a compatible mount. Doctor reports unavailable metadata as a warning. Commands that require Git fail with a remedy. Never rewrite another checkout's metadata.
- Reuse tool-managed caches and verified versioned SDKs. Keep build output, indexes, imports and development saves inside the checkout. Give each automated run its own profile and evidence directory. If a service is needed, request an available port and scope container names and mutable volumes to the workspace.
- Start with two build jobs, one test host and two test threads where applicable. Adjust after the two-worktree trial. Map jobs to Go `-p`, Cargo `--jobs` or MSBuild `-maxcpucount`. Set test parallelism separately through Go `-parallel`, Rust `--test-threads` or the selected .NET runner. Limit heavy engine tests to one process per invocation. Document the CI values and use the same Task controls locally.

### Optional background CPU scheduling

For sustained builds or solver studies that disrupt interactive work, document the option to lower priority and restrict the automated process tree to a shared subset of eligible CPUs. Keep machine choices local. Apply once, respect tighter inherited limits and preserve arguments, exit status and cancellation. Exclude CI, interactive launches and benchmarks. Record worker limits and competing load with benchmark results and repeat performance claims on a quiet host.

Ship guidance only. If a project adopts a launcher later, compare simultaneous runs with scheduling off and on, inspect descendant settings and confirm desktop responsiveness. Avoid a daemon or cross-worktree locks.

## Provider boundaries

Use one .devcontainer definition and Dockerfile with a pinned base, non-root user, minimal build context and writable artifact directory. Run setup once per fresh workspace, wait for completion and execute `task ci`. Exclude credentials, caches and host binaries. Test with cold caches before adding acceleration.

GitHub checks out with read-only access and no persisted credentials, then runs the devcontainer action with publishing disabled. Pin actions to reviewed commits. Bound runtime and upload scoped diagnostics on failure. Use a native Windows job for checks the Linux image cannot prove.

GitLab's opt-in .gitlab-ci.yml contains one local include of .gitlab/ci/pipeline.yml. Place shared executor setup in a hidden job only when reused. Show CLI up and exec on an isolated, disposable Docker-capable worker. Document workspace mounting and cleanup. Avoid privileged shared workers, organization-specific tags and exposing credentials to untrusted code. A prebuilt job image requires separate lifecycle verification. GitLab lint demonstrates configuration validity only.

## Documentation and isolation

Follow the [existing template convention](../../../../templates/README.md). Keep AGENTS.template.md, scoped instruction templates, CLAUDE.template.md and llms.template.txt inert until copied. Activate the names in the rename checklist. AGENTS owns commands and constraints, CLAUDE imports AGENTS, and llms.txt maps the project. Keep host automation from discovering nested example projects as active workloads.

Keep `AGENTS.md` short. Include the commands a contributor needs, non-obvious constraints and links to the authoritative guides. Let the Taskfile define what runs. In each starter, describe `task check` as routine validation and `task ci` as the full required suite including E2E.

When a mistake recurs, first simplify the design or enforce the rule with an existing compiler, linter, test or Task check. Reserve prose for judgment calls and exceptions. For reproducible bugs, run the same focused check against the original and repaired behavior where practical. Confirm it failed for the intended reason. If replay is unsafe or unavailable, state what could be verified.

Use native diagnostics when they already explain the problem. For custom checks, show the relevant path and expected versus observed values when useful. Keep application output contracts intact. No separate agent commands, log format or documentation parser are needed.

README gives prerequisites, first output and edit loop. Link to docs/README.md, setup, architecture and decisions, testing, benchmarks, script conventions and docs/llms/plcs/README.md. Explain planned, active and completed work without empty packets. Include contribution and security reporting guidance and identify adopter-owned contact and license decisions. Avoid broken placeholder links.

## Adoption by capability

Publish a checklist alongside the catalog. For each dimension record observed behavior, the smallest improvement, its proving command and any justified exception. Use **unverified**, **gap**, **proven** or **inapplicable with reason**. Avoid aggregate scores and repository rankings.

| Dimension | Signal to investigate | Smallest useful improvement |
| --- | --- | --- |
| Setup | Second bootstrap changes tracked files | Make installation repeatable and test a second run |
| Concurrent work | One checkout overwrites another’s results or exhausts the host | Run two copies together, isolate outputs and tune worker limits |
| Commands | CI contains a build recipe unavailable locally | Wrap the existing recipe in one Task command |
| Environment | Warm caches hide a missing dependency | Restore once with an empty cache |
| Quality | Formatting silently rewrites during checks | Separate format and format:check |
| Test confidence | A green run executed zero tests | Require discovery and exercise a negative case |
| Product | Tests import the implementation only | Launch a packaged artifact in isolation |
| Performance | Results omit workload or environment | Record one repeatable measurement |
| Guidance | Setup instructions reference removed commands | Verify the documented first edit |

Preserve existing commands as adapters where useful. Keep project-specific packaging, platform checks and stricter existing rules. Introduce opt-in complexity when the associated failure is real. Run the old and new paths on identical inputs before retiring anything.
