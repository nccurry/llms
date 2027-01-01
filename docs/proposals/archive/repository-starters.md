# Repository starters · research for the PLC

Proposed scope for [templates](../../../templates/README.md). The [stack notes](repository-starters-stacks.md) link to public examples and describe the sample each starter should prove. The [script guide](repository-starters-scripts.md) covers both bootstrap and everyday helpers.

**Start with four independently copyable directories** under `templates/repositories/{go,rust,csharp,godot-csharp}/`. Give each one a running example, an offline process test and a measurement. Start with Go to prove the contract, then Rust, C# and the Godot extension of C#. No generator, shared remote includes, sibling repository paths or package publication in the first cut.

Use the same tiny example for the three consoles. Running `sample greet Ada` prints one greeting and exits zero. Missing the name writes usage to stderr and exits 2. This gives the first contributor something meaningful to change and two behaviors to preserve. Godot starts a single playable scene with a deterministic action.

## What the local review changed

Reviewed ten local project directories and seven GitLab projects. Used fetched main for checkouts with local commits, conflicting edits or detached HEAD, the default development branch for the proposal, and staged files for one project without a first commit. This is a source review. No timing or reliability claims follow from workflow YAML. GitLab examples are described by pattern only.

| Evidence to revisit | Keep | Leave out of a new project |
| --- | --- | --- |
| Go automation CLI, `Taskfile.yml` and `scripts/check-cli.ps1` | Real processes with separate stdout, stderr and status. Isolate credential-free fixtures. Separate race and performance work. | Runner provisioning, platform matrices and host changes |
| C# application, `Directory.Build.props` and workflow | Enforce nullable checks, analyzer warnings and build style centrally. Keep Release benchmarks separate. | Preview language mode and a CI planner for one job |
| Two cross-platform games, root Taskfiles | Bound test workers, record timeouts, split desktop and browser checks when there are two outputs | Local sibling solutions, assumed sibling paths |
| Graphics framework, devcontainer and solution list | Separate graphics requirements from routine checks. Keep browser and native proof distinct. | Specialized solutions and graphics images until needed |
| Game prototype, foundation tasks | Verify generated assets separately from exporting them. Check setup and docs. | Editor-specific automation in console starters |
| Godot C# game, bootstrap pair and `scripts/ci/Get-CiPlan.ps1` | Process-only setup in CI, separate policy, headless, graphical and export checks. Validate event inputs. | Change selection until savings justify tests for every skip rule |
| Rust review tool, `scripts/common.ps1`, bootstrap fixtures and image workflow | Unique run directories, negative bootstrap cases, image smoke test, native benchmark target | Whole-tree hashing on each command and global location changes on import |
| Website and runner toolkit | Lock dependencies and keep machine profiles separate | Additional language stacks or a requirement for a particular runner |
| Two Go exporter builds and a Go diagnostic tool | Preserve failed test reports, validate tool versions, distinguish portable smoke from host integration. Reuse a builder across jobs. | Secondary build systems, device tests, private dependencies and packaging |
| Rust exporter and larger Rust workspace | Canonical Rust pin, explicit tool lock refresh, lint shell entry points, size expensive jobs separately | Copying workspace scale, release gates or CI include trees |
| Schema and proposal pipelines | A small root include, jobs named after their local tasks, validate generated output without rewriting it | Production review bots or organization rules |

## What to keep from agent and worktree research

Keep the first edit easy to verify. [One study of agent instructions](https://arxiv.org/abs/2602.11988) found higher inference costs without a general success improvement. [Another study](https://arxiv.org/abs/2601.20404) found shorter median runs on its sample. Neither establishes a universal file length. Keep project-specific commands and constraints short, link to deeper material and test the instructions during copy-out. A [study of stale instructions](https://arxiv.org/abs/2611.09802) found that agents sometimes recovered from a bad command while leaving the bad guidance in place.

[Practitioner discussions](https://news.ycombinator.com/item?id=47034087) and [an engineering field report](https://petrjanda.substack.com/p/lessons-learned-from-building-agent) emphasize useful feedback and maintainability. [OpenAI's engineering report](https://openai.com/index/harness-engineering/) describes including corrective guidance in lint failures. Apply this to checks we own. Keep native diagnostics when they already explain the fix.

[METR's maintainer review](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/) found gaps between automated success and merge readiness in the evaluated patches. [Google's mutation testing research](https://research.google/pubs/long-term-effects-of-mutation-testing/) supports checking whether tests catch defects. For these small examples, introduce one deliberate defect and run the same check before and after repair. No agent platform or mutation testing dependency is needed.

Use [Git's worktree commands](https://git-scm.com/docs/git-worktree) to diagnose the active checkout. A Windows-created linked checkout failed Git discovery under WSL during this review. Test both a compatible mount and a source-only copy. Share verified tools and native package caches. Isolate build outputs, application state and reports. [Godot's user data directory](https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html) can be common to copies with the same application name.

Tune build jobs and test workers separately. For example, [Cargo's jobs setting](https://doc.rust-lang.org/cargo/commands/cargo-test.html) controls compilation while the test harness controls its threads. One desktop pilot reported acceptable responsiveness with lower priority and shared CPU affinity. Treat that as a local option for heavy workloads. It gives no portable throughput guarantee.

## A fresh checkout

1. Read the prerequisites and inspect bootstrap and mise configuration. Bootstrap from any working directory via a script path. Install a verified, pinned mise locally if missing. Install only the pinned Task needed to enter `task setup`. Use an explicit trust decision for the reviewed configuration. Avoid permanent PATH edits. Print the next command, including a process-local fallback if shims are absent.
2. Task owns the command names and order. The first invocation can be `mise exec -- task setup`. Setup installs the remaining tools from the lock, runs doctor and restores dependencies. Keep the Taskfile parseable without the SDK. No eager version probes, recursive bootstrap or second task catalog in mise.
3. Run tools under `mise exec --` where their selection matters. Use one source per SDK version. Commit mise.toml and mise.lock, generate locks for supported OS/architecture pairs, and verify each backend on those hosts. Disable implicit installs during validation. Keep package resolution in the language lockfiles. Check a second setup leaves the tree clean. See [mise lockfiles](https://mise.jdx.dev/dev-tools/mise-lock.html).
4. A contributor runs `task check` before pushing. CI runs the same checks from a clean checkout. Use ordered task calls for restore, build and consumers. [Task runs dependencies concurrently](https://taskfile.dev/docs/guide/dependencies), so reserve deps for independent work with separate outputs.

| Task | Contract |
| --- | --- |
| default, doctor | List useful commands. Report selected paths, versions and actionable missing prerequisites without installing. |
| setup, deps:restore, deps:check | Repeated setup is safe. Restore consumes committed locks. Check rejects drift. Document intentional updates separately. |
| format, format:check | Write owned source explicitly or fail read-only on drift. Exclude generated output. |
| lint, build, test | Include scripts and workflow checks. Keep individual commands runnable after setup. |
| check | Run deps:check, format:check, lint, build, test and docs:check in order. Avoid rebuilding inside a test when the exact configuration already exists. |
| test:e2e | Build or locate the correct executable, then run the external contract with a deadline. |
| ci | Run check and test:e2e. Retain logs and identify the failing task. No publishing. |
| bench, deps:audit | Separate measurements and live advisory queries from deterministic checks. Schedule audits and record database failures separately. |

## Devcontainer and CI

Use one `.devcontainer/devcontainer.json` and Dockerfile with a non-root user, pinned base and verified bootstrap prerequisites. Keep the build context small. Exclude credentials, .git, local tools, caches and artifacts. Use the same setup script in a fresh workspace. If postCreateCommand runs setup, let the provider wait for it and avoid a second restore. Test with an empty cache and a writable bind mount.

- **GitHub**. Start with checkout and [devcontainers/ci](https://github.com/devcontainers/ci) running `task ci` with push disabled. Pin actions to reviewed full commits. Grant read-only contents, disable persisted checkout credentials, set a timeout and upload scoped reports on failure. Cancel superseded PR runs. Keep publishing in a separate trusted workflow.
- **GitLab**. Provide an opt-in root include and a local hidden job for common timeout, executor setup and artifacts. On a disposable runner with Docker and the pinned [Dev Container CLI](https://github.com/devcontainers/cli), run `devcontainer up --workspace-folder .` then `devcontainer exec --workspace-folder . task ci`. Verify mount paths from the daemon. Avoid privileged shared runners. If only ordinary job containers are available, use a trusted prebuilt image by digest and explicitly run setup. Test lifecycle parity before declaring that option equivalent.
- **Both**. One job first. Use [GitLab extends](https://docs.gitlab.com/ci/yaml/yaml_optimization/) or a reusable workflow once two jobs share policy. Keep event rules, cancellation, permissions and artifact upload in CI. Keep command logic in Task. Never expose write tokens or host sockets to untrusted code. Key optional caches by platform, toolchain and locks. Confirm cache misses still pass.
- Prebuild only after measuring cold setup. Smoke-test a new image before updating its digest. Rebuild on base, bootstrap or tool changes. Keep a native Windows bootstrap test outside the Linux container. Separate real graphics tests from headless proof.

Before enabling either provider, review [GitHub's action pinning guidance](https://docs.github.com/en/actions/reference/security/secure-use) and [GitLab's Docker executor tradeoffs](https://docs.gitlab.com/ci/docker/using_docker_build/). Include the runner trust boundary in the setup guide.

## Copy and documentation contract

A starter contains README, AGENTS.template.md, CLAUDE.template.md, llms.template.txt, .editorconfig, .gitattributes, .gitignore, bootstrap.sh, bootstrap.ps1, Taskfile.yml, mise files, .devcontainer, .github/workflows, optional GitLab files, scripts, docs, tests and the stack-specific files. Keep nested agent files inert following the existing templates convention. Include dotfiles when copying. Activate root and scoped instructions only in the destination. Supply a short exact rename list for module, namespace, executable and image references. Leave license choice to the owner.

| Destination | Contents |
| --- | --- |
| README.md | What runs, prerequisites, first successful output, edit loop, test and troubleshooting links |
| AGENTS.md and scripts/AGENTS.md | Short rules, applicable commands, generated files, escalation points and link to script conventions |
| llms.txt | Linked map of entry points, architecture, tasks, tests and current plans. No duplicated rules or dated status. |
| docs/README.md, setup.md | Navigation, supported platforms, trust, offline limits, clean recovery |
| docs/architecture/README.md, decisions/README.md | One execution path and ownership boundary. Record a decision when alternatives matter. |
| docs/testing.md, benchmarks.md | Test layers, fixture inputs, output paths, reproduction, baseline environment and limits |
| docs/llms/plcs/README.md | Index planned, in-progress and completed work. Link requirements, design, implementation plan and evidence when work starts. Avoid empty packet files. |
| CONTRIBUTING.md, SECURITY.md | Local gates, dependency updates and a reporting route to fill before publication |

## PLC slices and evidence

1. Copy Go to a fresh path containing spaces outside this repository. Track dotfiles, executable bits and LF shell files. Confirm no source-repository paths, private identifiers, unresolved instructions or accidental parent tool settings. Repeat from Windows and Linux. Verify the host repository's own lint and automation ignore nested fixtures where appropriate.
2. Prove setup twice, clean locked restore, stale lock failure, doctor without tools, formatting drift, a failing assertion and a hung subprocess. Compare local and container exit codes. Check failure artifacts survive. A skipped or empty suite must never look like successful evidence.
3. Add Rust and C# with the same acceptance cases. Add Godot after the C# runner works. Require one actual benchmark and one positive and negative external case per starter. Label unimplemented optional lanes explicitly and exclude them from passing totals.
4. Validate workflow syntax, run the GitHub path and lint the optional GitLab configuration on an appropriate instance. Record actual platform results separately from design review. Verify no credentials are needed for the sample. Test copy instructions from the published tree.
5. Revisit a generator only after repeated copy drift. Until then compare the public task lists in a small smoke check and keep each destination self-contained.
