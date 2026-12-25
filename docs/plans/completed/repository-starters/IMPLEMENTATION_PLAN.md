# Repository starter implementation plan

## Selected Delivery

Deliver all five phases in this repository. [Requirements](SRD.md) define the command surface and [fixtures](FIXTURES.md) supply repeatable checks. The first pilot settles copy and environment issues before four implementations depend on them.

## Phase Details

### P1: Prove the copy and development loop with Go

Requires the clean host prerequisites in the SRD. Covers REQ-001 through REQ-006, REQ-008, REQ-009 and native REQ-011 through REQ-013.

1. Extend the existing template catalog and create the Go sample with dotfiles, rename instructions and inert agent files. Record the host's current discovery behavior.
2. Implement the two bootstraps and ordered Task operations. Pin compatible tools and run a second setup before adding further helpers.
3. Add the native checks, documentation, script examples, real process tests and benchmark. Add worktree guidance, doctor diagnostics and worker controls. Run the native parts of FIX-012 through FIX-014. Use the missing SDK case to verify recovery instructions and the sample defect to prove the regression check. Keep sample commands runnable after renaming.

Run FIX-001 through FIX-005, FIX-007, FIX-008 and FIX-010. Verify a broken lock and empty suite each fail under `task check` before accepting the clean run. If copy steps are fragile, simplify filenames and instructions before considering automation.

### P2: Run the Go checks in the devcontainer and CI

Requires the P1 working copy and provider capabilities in the SRD. Covers REQ-007, REQ-009 and the container and CI portions of REQ-011 and REQ-013.

1. Build the devcontainer from an empty cache. Verify setup and artifact ownership as a non-root user.
2. Add the minimal GitHub validation workflow, native Windows checks and optional GitLab include. Review privileges and validate syntax before running provider checks in an authorized disposable project.
3. Run FIX-009, the linked devcontainer case in FIX-012 and the CI settings check in FIX-014. Compare command lists, failing test identity and retained reports. Verify a cache miss cannot skip a required operation.

If hosted checks are unavailable, retain local results and name the missing provider evidence. Remove any cache optimization that changes correctness.

### P3: Apply the contract to Rust and C#

Requires P1 and the P2 environment design. The two copies can proceed independently. Covers REQ-001 through REQ-009 and REQ-011 through REQ-013.

1. Build a single Rust crate and a small C# solution using the [stack choices](SADD.md). Match the Go console contract.
2. Exercise Rust doctests separately and verify C# test discovery under the selected SDK and runner. Launch the published C# output without project files.
3. Run FIX-001 through FIX-005, FIX-007 through FIX-010 and FIX-012 through FIX-014 for each copy. Compare the common task lists. Keep tool-specific options local.

If a test runner fails discovery, return to the supported native runner and rerun the same positive and negative checks.

### P4: Exercise a packaged Godot C# game

Requires the C# project and runner choices from P3. Covers REQ-001 through REQ-009 and REQ-011 through REQ-013.

1. Prove a clean import, C# compilation and Linux export before adding game logic. Record the matching editor, SDK and templates.
2. Add one scene, one deterministic action and pure simulation tests. Keep a user-visible counter and a machine-readable smoke result. Run the simulation benchmark without launching the editor.
3. Run FIX-001 through FIX-004, FIX-006 through FIX-010 and FIX-012 through FIX-014. Check that concurrent game instances use separate settings and saves. Verify the Linux export runs away from the source tree and the Windows headless project runs with an isolated profile.

If export fails, preserve the diagnostic and revisit version compatibility. An editor-only result leaves the Linux export check open.

### P5: Qualify all copies and pilot incremental adoption

Requires all four copies. Covers REQ-001 through REQ-013 on the combined result.

1. Check out the integrated revision and repeat the applicable fixtures per copy. Verify the catalog includes hidden files and executable modes. Inspect agent discovery, host checks, tracked outputs and public identifiers.
2. Publish the capability checklist with examples of justified differences. Run FIX-011 on a disposable legacy project and record before and after commands, output and scope. Leave external repositories unchanged.
3. Follow the copy and first-edit instructions without relying on the source catalog. Compare the README and activated agent instructions with the actual Task commands, including the E2E boundary in FIX-010. Confirm a common change can be checked against all copies without requiring a shared installation.

If a variant regresses, isolate its change and repeat its checks and the shared contract comparison. Preserve prior working commands during adoption.

## Shared Acceptance Ownership

@nccurry accepts each copy independently. For each phase record the tested commit, stack, platform, commands, fixture IDs, outcome and short evidence location here. Keep failures and their successful reruns together. Store raw logs outside the packet.

| Environment | Required proof |
| --- | --- |
| Native Linux x64 and Windows x64 | Copy, setup, checks, relevant product case, failure controls, measurement, first edit and native FIX-012 through FIX-014 for each stack |
| Linux x64 devcontainer and GitHub | Linked devcontainer check, explicit CI limits, cold setup, required CI checks, injected failure and retained diagnostics for each stack |
| GitLab example | Expanded configuration and task mapping per stack. No live runner claim. |
| Integrated catalog | Host checks, isolation, cross-copy command comparison and one incremental adoption exercise |

## Go pilot review and qualification

The combined template tree was reviewed against `13524d3` on 2026-12-24. The implementation is `3739a91` and the guide is `d30d68e`. The tested stack uses Go 1.27.5, mise 2026.11.12, Task 3.54.0 and PowerShell 7.6.7.

### Review

The initial staged review covered `761b2fb`. The final review covered the repairs through tree `a26dd35`. The combined source audit passed. The template subtree at integration commit `4fa5cae` exactly matches the reviewed tree. The initial standalone copies passed `task ci` on Windows (`11784d0`) and Linux (renamed, `269cc72`).

- Correctness and test reviews found false passes when Go inherited filters or a Pester cleanup block failed. The required suites now run independently of those filters and use the full Pester result. A hanging product also exposed a surviving descendant. Linux process groups and Windows Job Objects now bound cleanup.
- Tooling, dependency and code quality reviews led to verified module repair, explicit exit checks, the patched SDK, helper discovery and rejection of empty measurements. The dependency checks distinguish a clean database from an outage.
- Documentation, alignment and language reviews led to clearer copy and upgrade instructions, checks for the activated map and fenced commands, and explicit rename and launch probes. The checkout guide uses an ordinary worktree and an explicit Git metadata mount.
- Performance review removed duplicate PR runs. Concurrent lint runs use separate checkout caches. Security, visual structure, dead code and file hygiene reviews found no remaining changes. Host discovery still lists the same 66 tasks. Host PowerShell analysis passed on 19 files.

### Native evidence

| Fixtures | Results |
| --- | --- |
| FIX-001, FIX-002 | Linux x64 and Windows x64 ran independent original and Orchard copies with spaces and Unicode. Bootstrap succeeded from outside the checkout and on repeat. Invalid hashes failed before execution. Truncated installs recovered. A damaged analyzer DLL was restored. |
| FIX-003, FIX-004 | Compared the 16 named operations and default task with the contract. A missing Go SDK failed doctor and recovered with setup. A stale shfmt pin, formatting, unused code, wrong unit result, zero tests, broken docs and a throwing Pester cleanup failed validation. The helper tests preserved arguments, stderr and exit 7. The offline database fixture passed and an unreachable source failed separately. |
| FIX-005, FIX-007 | The built program passed ASCII, Unicode and missing-name cases. The Linux harness passed with networking disabled. Wrong output with exit zero failed. Deadline and interrupt controls stopped the Linux child tree while a sibling finished. The Windows timeout stopped both recorded processes in 5.08 seconds. |
| FIX-008, FIX-010 | Both platforms recorded ten measured samples with revision, CPU, mode and tool versions. Removing the benchmark failed. A greeting edit with stale process expectations passed check, failed CI and passed after correction. Bad map links and a missing fenced command failed docs validation. |
| FIX-012 through FIX-014 | Linked checkouts ran overlapping builds and process tests with different greetings. Only the deliberately broken sibling failed. Concurrent Windows lint passed. Environment and Task overrides were checked against doctor. Invalid worker values failed before creating the binary. No scheduling changes were required. |

### Provider evidence

The standalone pilot commits use activated agent files. They belong to an isolated test repository and contain no host project history.

- FIX-009 and FIX-014. Cold setup ran as the development user. Debian 12 lacked the runtime required by the link checker. The pinned Debian 13 replacement passed. Local Linux, Windows and the devcontainer passed `d2a944c` and rejected `3e9e2ee` at `TestGreeting/ada`.
- The first hosted run exposed a preinstalled Pester assembly conflict and an exhausted artifact quota. Script checks now isolate pinned modules. Upload is optional on failure. Required checks remain blocking. Linux, the devcontainer and both GitHub jobs passed `a7dd660` and rejected `bcf9bfd` at the same assertion. Runs `51622141312` and `51622140533` retained job logs. The quota prevented separate artifact downloads. The linked mount example was corrected after the hosted runs.
- FIX-012. A valid linked container checkout passed setup and check. A source-only checkout warned, built and tested, and declined benchmarking without changing its Git pointer. A second mount test confirmed Git could resolve the branch only with the common directory mounted at its original path.
- FIX-009 passed on GitLab.com on 2026-12-24 after CLI authentication restored access. In a private disposable project, commit `b35d77ea6c16473a759113cd241a4e52a100df21` contains only the two CI files from `5a3e84b`. Both matched the starter byte for byte after renaming the root to `.gitlab-ci.yml`.
- GitLab CI Lint with `dry_run=true` and `include_jobs=true` resolved `.gitlab/ci/pipeline.yml` and returned one required `check` job with no errors or warnings. It starts the devcontainer with CLI 0.93.0 and runs `task ci` with both worker limits set to 2. The expanded job retains unit and E2E reports on failure.
- A lint-only request pointing to a missing include failed with the expected file path. Linting the original commit again passed. The pipeline was skipped and zero runner jobs were created. This completes the planned GitLab configuration check.

### Final review

The review at `2b629e2` retained one Taskfile and independent copies. Keep the common command names and acceptance cases when adding languages. The Windows Job Object and Linux process group protect against a hanging product leaving descendants behind. Each later stack should use its own process controls and prove the same timeout and cancellation behavior.

- One Taskfile variable now holds the pinned PowerShell invocation. The before and after dry runs for setup, CI, formatting, benchmarking and dependency audit produced identical commands. The provider definitions did not change.
- The copy guide initializes `main` to match the GitHub push trigger. The docs check previously missed a typo containing digits. It now rejects `task test:e2e2` and incorrect case, then passes after restoration.
- A renamed Linux copy passed setup, launch, doctor, CI, ten benchmark samples, a controlled dependency audit and formatting without a tracked change.
- The unrenamed Windows copy passed bootstrap, launch, doctor and CI. On Linux the mistyped command also failed the aggregate check, then the restored copy passed CI. The final pass reused the earlier hosted results for the unchanged provider definitions.

## Rust and C# qualification

The starters pin Rust 1.101.0 and .NET SDK 10.0.405. P3 started from `870de95` on 2026-12-24. Rust `1185d81` and C# `cc269a3` were integrated in `7dc1330`. The templates subtree `815e464` matches the combined review. The Go starter is unchanged. Each copy owns its Taskfile and scripts and needs no catalog checkout after copying.

### Native and worktree checks

| Fixtures | Observations |
| --- | --- |
| FIX-001, FIX-002 | Activated sample and Orchard copies passed bootstrap and CI on Linux and Windows, including paths with spaces and Ω. Repeating setup left tracked files clean. Corrupt downloads failed before the sentinel ran and interrupted installs recovered. The Windows C# corruption probe substituted a fixture download client. |
| FIX-003, FIX-004 | Both expose the same 17 public tasks as Go. Missing SDK diagnostics led to successful repair with `task setup`. Controlled advisory sources passed and cold outages failed separately. Stale dependencies failed without rewriting locks. Formatting, lint, test and docs faults failed the required checks. Pester checked argument boundaries, an invalid executable and exit 7. |
| FIX-005, FIX-007 | Offline Linux processes produced exact ASCII, Unicode and usage results from an empty directory. The copied .NET publish directory contained no project files. A changed product, incorrect output with exit zero and BOM-only C# stderr all failed. Linux timeouts stopped each child tree in about five seconds, even with the C# parent gone. Interrupts stopped both products while siblings passed. Windows timeout checks also found no surviving child. |
| FIX-008 | Linux recorded 10 Criterion samples and 15 BenchmarkDotNet measurements for Ada. Windows also produced native measurements. Each report includes units, revision, mode, command, OS, CPU and tool versions. Counts vary by run. |
| FIX-010, FIX-012, FIX-013 | Edited greetings and tests agreed in concurrent worktrees. Only the checkout with a stale expectation failed. A typo in a documented command and a broken link failed validation. Native and container linked checkouts passed. With Git metadata inaccessible, doctor warned, build and test passed, and benchmarking refused to run. The pointer stayed unchanged. |
| FIX-014 | Environment and Task overrides reached doctor. Invalid limits stopped before builds. Both CI examples use two build workers and two test threads. C# also limits test hosts to one. No background scheduling was needed. |

The final activated Windows copies passed `task ci` at `0436341` (Rust, local GNU toolchain) and `e4b8b9b` (C#). Linux reruns passed at `937fb8b` and `fc7dce6`. Rust ran two unit cases, a separate doctest and the process contract. C# ran two unit and three published process cases. Both stacks also ran two helper tests.

### CI comparison

FIX-009 used identical standalone commits for native Linux, a cold non-root devcontainer and GitHub Actions. Both GitHub jobs passed each baseline. Changing only the expected Ada greeting passed `task check` and failed `task ci` at the same product test locally and in CI. Job logs retained the assertions. GitHub storage quota prevented separate artifact uploads.

| Stack | Passing commit and run | Failing commit and run | GitLab CI Lint |
| --- | --- | --- | --- |
| Rust | `b170ae6` / `51630676760` | `7657f28` / `51631073028` | `b35d77e` |
| C# | `e258dff` / `51630694969` | `7a4722d` / `51631077294` | `b55690d` |

GitLab matched the activated root and include byte for byte. Each dry run returned one required job invoking `task ci`, no warnings and no runner jobs. Later repairs left both provider definitions unchanged. Native and container CI passed again after those repairs. The hosted runs above cover the earlier revisions.

### Review findings and repairs

The combined audit passed after one specialist review of staged tree `84283b3` and focused checks of the repairs through tree `3b57ddf`. No rendered UI is involved. Host discovery remained at 66 tasks and PowerShell analysis passed on 44 files.

- Rust reads the executable path from Cargo's UTF-8 output. An explicit target triple and an OEM-encoded Windows background job both found the new product. A failing binary test and empty unit and doctest suites were caught. The deadline now includes launch. Benchmark checks reject empty reports and zero measurements. Keep Criterion's `sample.json` filename when renaming the crate.
- C# checks SDK agreement and preserves locked packages during restore. Process cleanup covers inherited pipes. Raw byte comparisons catch output that a text reader could hide. Empty discovery and a failing assertion were both rejected.
- The remaining reviews covered boundaries, simplicity, documentation, conventions, security, dependencies, performance, test quality and PLC alignment. No open P3 finding remains.

### P3 final review

The final changes in `23b0395` reached main in `0423fad`. The merged templates match the tested subtree `85fb23f`. Go stayed unchanged. All three copies expose the same 17 public tasks and run the same sequence for `check`, `ci` and `test:e2e`. The provider commands differ only in the C# test host limit.

- Rust and C# now check the SDK once during `task ci`. Instrumented Windows runs recorded one check per starter. An invalid .NET pin still stopped a standalone build. A missing Rust toolchain exposed a working rustup launcher with no usable Cargo. Checking Cargo's version now stops the build with the setup command.
- The C# harness closes standard input like the other starters. A Linux fixture required redirected input and immediate EOF. It passed, and the timeout, interrupted process and inherited pipe checks still stopped the child trees.
- Both final copies passed native Windows and Linux `task ci`. On Linux a stale process expectation failed each starter and the restored tests passed. The provider definitions are unchanged from the earlier hosted checks. The catalog still lists 66 host tasks.
- The merged host passed `task check` and the strict PLC format check. PowerShell analysis covered 44 files.

## Godot C# qualification

P4 started from `84db0a3`. The starter in `cf835ac` and repairs in `ba38734` were integrated locally in `7e56f3a`. The combined review tree was `0df931a`. Its templates subtree is `4c48967`. The other three starters stayed unchanged.

A minimal scene proved import, managed compilation and Linux export with Godot .NET 4.8-stable, matching templates, Godot.NET.Sdk 4.8.0 and .NET SDK 10.0.405. The editor could exit successfully after a failed publish with a missing solution. The project points at the root solution, declares its target framework to prevent import edits and locks the Linux release graph separately. The check inspects the export log and runs the new executable.

### Native and product checks

- FIX-001 through FIX-003. Standalone and renamed copies ran in paths with spaces and Unicode. Repeat bootstrap left tracked files clean. Renaming to Orchard preserved third-party locks. Bad downloads, an interrupted install, a partial editor bundle, missing SDK and stale locks all failed with recovery checks. Editor repair preserved profile data. Clean and unavailable audit feeds gave distinct results. The audit now uses separate output so an outage cannot poison the next build or benchmark.
- FIX-004 and FIX-010. Formatting, ShellCheck, a broken link, an unknown Task name, a failing assertion and empty discovery failed individually and in the aggregate. The child helper tests cover spaces and exit 7. A wrong product expectation passed `task check` and failed `task ci`. Restoring the cases returned the suite to green.
- FIX-006 and FIX-007. Four xUnit cases exercise the counter. Three process cases use the real scene with a fresh profile per launch. Linux ran the project and standalone release offline without an SDK on the launch path. Windows ran the project headlessly with an isolated profile. Network isolation was tested on Linux only. A click changed both state and label from 0 to 1. Invalid input exited 2 and a missing resource exited 1. A graphical Linux run confirmed both frames. A blank initial label, wrong increment and zero exit without a new result all failed. A hanging Linux child and its descendant stopped within the ten-second deadline plus cleanup grace.
- FIX-008. BenchmarkDotNet measured `AdvanceCounter` without starting the editor. Linux recorded 84 workload samples and Windows recorded 100 in ns/op with revision, command, build mode, OS, CPU and tool metadata.

### CI and linked worktrees

- FIX-009. Standalone `699a9ed` passed native Linux, a cold non-root devcontainer and GitHub Actions run `51640132387` on Linux and Windows. With only the expected count changed in `9d05569`, all three environments reported expected 9 and actual 1. Both jobs in run `51640556936` retained the failure in their logs. The artifact storage quota blocked uploads. GitLab CI Lint resolved the local include and one required devcontainer job running `task ci`. No GitLab runner was used.
- FIX-012 and FIX-013. Linked native and container checks passed. With inaccessible Git metadata, doctor warned, build and test worked and the benchmark explained why it needed Git. Concurrent Linux worktrees reported 0 to 1 and 2 to 3 in both project and export. Breaking one expectation affected only its checkout. Both passed again after repair. Windows siblings independently reported 4 to 5 and 8 to 9. Each Linux checkout kept one current export and separate reports.
- FIX-014. Build jobs, test hosts and test threads respected defaults, environment and Task overrides. Zero, negative and nonnumeric limits failed before starting work. Linux cancellation stopped the process tree. Windows Ctrl+C stopped both fixture processes, though the direct PowerShell launcher returned zero on interruption. Ordinary child failures propagated nonzero. No scheduling policy was required.

### Review

The combined audit covered the code, dependencies, process isolation, tests, rendered scene, documentation and PLC requirements. Repairs included checking the initial display, limiting export accumulation, preserving the editor profile during repair and removing a single-use helper. All four copies expose the same 17 tasks. Host discovery stayed at 66 tasks and PowerShell analysis covered 60 files.

The host passed `task check` with the main checkout's installed npm tools temporarily available through a local junction. The installed lock matched the catalog lock. The junction was removed after the check. The standalone starter used its own tools. The Windows first edit passed routine checks, failed CI on the stale expected 0 and passed all three product cases after the expectation changed to 2 and 3.

## Stable dependency refresh

On 2026-12-24, `1f83c37` updated all four starters. The templates subtree is `92aecc1`. Earlier hosted and container results apply to the previous pins.

- The shared pins moved to mise 2026.12.16, Task 3.55.0, PowerShell 7.7.1, Pester 6.3.0 and ShellCheck 0.12.0. The existing devcontainer base digest, CLI, workflow actions, shfmt, actionlint, Lychee and PSScriptAnalyzer matched the stable releases checked.
- Go 1.27.5 uses golangci-lint 2.16.0 and updated moremath and telemetry modules. The process test uses `errors.AsType`. Rust 1.101.0 and its Cargo dependencies were already current. Each CLI now checks whitespace-only input in a separate process.
- Both managed samples use .NET SDK 11.0.101, target net11.0 and use xUnit 4.0.4 with the 4.0.2 Visual Studio runner. The C# 15 greeting union returns a string or a typed missing-name error. A temporary third case failed compilation with CS8509 at the CLI switch.
- Godot 4.8-stable and its matching SDK and export templates remained current. The new label setting reduced the rendered font size from 84 to 50 for a ten-digit count within the same 286-pixel width. The headless Linux project and exported game passed offline with fresh profiles. The standalone launch had no SDK on its path.
- Each starter passed native Linux and Windows `task ci`. Windows Rust used the GNU toolchain with LLVM-MinGW because the MSVC linker was unavailable. Windows Godot setup hit a file access error promoting the extracted editor and succeeded on retry. Recheck a cold install at final review.
- Linux benchmark reports contained 100 C# samples, 96 Godot simulation samples and 10 each for Go and Rust. These runs checked report production under concurrent load. They do not establish a performance baseline. All four guides passed validation. The host exposed 66 tasks, each starter exposed 17, and PowerShell analysis passed on 60 files.
- The [final review](#p4-and-dependency-refresh-final-review) repeated the provider and container checks on the refreshed pins. P5 still owns the full fixture matrix and the incremental adoption pilot.

### P4 and dependency refresh final review

The reviewed candidate `9d5d954` contains templates tree `e44d8da`. Each pilot used the committed files and modes with the four agent guidance files activated. Each failure branch changed one product expectation. Run IDs refer to the private GitHub pilot.

| Starter | Passing commit | GitHub run | Deliberate failure | GitHub run |
| --- | --- | --- | --- | --- |
| Go | `5cb2007` | `51645787069` | `8eb00e9` | `51646065483` |
| Rust | `4a8469b` | `51645795424` | `ef3353f` | `51646069405` |
| C# | `29fcc50` | `51645803520` | `a7662b5` | `51646073451` |
| Godot C# | `c9c2709` | `51645811659` | `fdc820a` | `51646077328` |

- Both hosted jobs per starter passed on the candidate. Both rejected the wrong greeting or expected count of 9 on the failure branch. The job logs retained each assertion. GitHub storage quota blocked separate report uploads.
- Each cold local devcontainer ran as UID 1000 with a fresh volume. Each passed `task ci`, rejected the same changed assertion and kept separate reports. GitLab CI Lint expanded the matching root and include for all four copies to one required `task ci` job without starting a runner.
- C# now isolates audit restore output just like Godot. A controlled clean feed passed. An unavailable feed failed and the subsequent build passed without restoring or changing the application's assets file.
- Godot setup retries the editor move up to three times on Windows if a newly extracted file is busy. A cold Windows bootstrap and all three headless cases passed. Only the editor receives `DOTNET_ROOT` in the Linux process tests. The exported game runs without it.
- The review kept one scene, one simulation and the existing Task surface. No additional framework, package or setup command was needed. The host passed `task check` and the strict packet check.

The merge in `f892395` preserved the tested templates subtree `e44d8da`. P5 began from that baseline.

## P5 qualification and adoption

### Adoption pilot

The [adoption guide](../../../../templates/repositories/ADOPTION.md) adds a capability checklist and one worked example. In a disposable Windows repository, the build accepted both `stable` and the typo `porview`. Only the CI script checked the release channel. The pilot added `task check` and changed `ci.ps1` to call it. The build and validator stayed unchanged.

| Command | Before, valid then invalid | After, valid then invalid then restored |
| --- | --- | --- |
| `pwsh -NoProfile -File ./build.ps1` | 0, 0 | 0, 0, 0 |
| `task check` | Unavailable | 0, 201, 0 |
| `pwsh -NoProfile -File ./ci.ps1` | 0, 7 | 0, 201, 0 |

The build always printed `built out/release.txt` with CRLF, left stderr empty and wrote `release built` with LF. Task wrapped the validator's exit 7 as 201. Both entry points preserved the diagnostic naming the typo and both allowed values. Only **Commands** moved from gap to proven. The CI entry ran locally. The pilot did not change any existing project. FIX-011 used `a9a58bc`, `26c938d`, `b2fdf5d`, `990c2d5` and `b75656b` in the disposable history. The restored tree matched the adopted one.

### Copy and worktree checks

P5 started from `87b6889`. The guide is in `c3591a2`. The only starter changes are the Git root checks in doctor and the benchmark scripts. Check the reviewed templates tree `ac38be2` before reusing these results. The qualification used disposable copies and logs outside the repository.

- **FIX-001 to FIX-004 and FIX-010.** On Ubuntu x64 under WSL, each stack had its own home. The original `A sample Ω` and renamed `Orchard` copies kept hidden files, both executable shell scripts and matching tool locks. Bootstrap ran twice from outside the checkout. Corrupt and interrupted setup, missing SDKs, stale locks, unavailable audit data, bad formatting, lint, links, command typos, failing assertions and empty suites all failed their checks. Repairs passed. The helper tests covered spaces, stderr, exit 7 and a missing command. The first typo probe looked in the wrong file in the console copies. Rerunning against `docs/testing.md` proved the intended failure.
- **FIX-005 to FIX-007.** With a fresh profile and no external network, both sets of binaries produced the expected greetings, Unicode and usage streams and exit codes. The headless game and Linux export advanced once and rejected invalid actions and missing resources. Each README edit changed the product, passed `task check` with matching unit tests, failed `task ci` on the stale E2E expectation and passed after correcting it. The harness rejected wrong output with exit 0. Timeout and interrupt probes left no live child or grandchild. The Godot process monitor retried after a child exited during its status read.
- **FIX-008.** The final renamed copies passed `task ci` and `task bench`. The Go, Rust, C# and Godot reports contained 10, 10, 100 and 80 samples respectively. Each matched the checkout revision and recorded mode, invocation, input, units, platform, CPU and tools. Missing results failed. These runs check the measurement path only.
- **FIX-012 to FIX-014.** Each linked pair built and ran different behavior concurrently. One stale expectation failed in its own checkout. Both passed after restoration with separate outputs. Doctor showed environment and command-line precedence. Zero, negative and nonnumeric values stopped before the build sentinel. A valid limit reached it and reported exit 7. The sibling completed during cancellation. No background scheduling policy was needed.

On Windows with code page 437, the original scripts decoded Git's UTF-8 checkout path incorrectly. All four failed on `Ω` and passed the doctor check under UTF-8. `6922284` checked the Git prefix instead. A Linux directory beginning with a newline showed why the worktree flag must come first. `354dda3` reads that flag before the prefix. The final predicate accepted roots and rejected ordinary and multiline nested paths. No new dependency or public task was needed.

On Windows x64, all four native CI runs passed. Each first edit reproduced the expected failure and recovery. Final linked copies on Windows and Linux passed bootstrap, doctor and `task check` without changing tracked inputs. Warm setup used copied caches. Windows cancellation and corrupt-download controls reuse earlier evidence for unchanged scripts. Linux repeated those controls. Rust used GNU with LLVM-MinGW and the selected toolchain's own linker after a mismatched linker failed. Restoring the fresh .NET worktrees resolved missing assets before the benchmark and source-only checks. The final code page 437 reports matched HEAD and recorded 10, 10, 65 and 15 samples in the same stack order. On a saturated host both Go worktrees exceeded the five-second product deadline. Both passed on recovery and in a paired replay after other qualification jobs stopped without extending the deadline. These results do not establish the cause of the timeout.

A separate Windows offline run used a fresh AppContainer with no network capabilities per invocation. All nine console cases matched. The real headless scene recorded count and display from 0 to 1. The invalid action exited 2 and the missing scene exited 1, both without a result.

### CI and container checks

FIX-009 used standalone commits from `6922284` with the four agent files activated. The negative commits changed only the expected greeting or count. Each pair ran locally, in a Linux devcontainer and in the private GitHub pilot.

| Starter | Passing commit | GitHub run | Deliberate failure | GitHub run |
| --- | --- | --- | --- | --- |
| Go | `a767293` | `51649136268` | `405c5a0` | `51649833112` |
| Rust | `9c760ed` | `51649164745` | `9d1d3f4` | `51649879232` |
| C# | `4c334bf` | `51649189210` | `1aa6022` | `51649917019` |
| Godot C# | `f0007b8` | `51649216419` | `2b7cc72` | `51649958229` |

Both GitHub jobs passed for each positive commit. Both failed at the expected assertion for each negative commit. Quota prevented separate artifact uploads. The job logs retained the assertions. GitLab CI Lint verified matching file hashes and expanded each include to one `task ci` job. No GitLab runner was used.

The final argument reorder affects only doctor and measurement. The hosted workflow and product checks stayed unchanged. The separate Linux devcontainer runs bootstrapped the final linked source with a fresh home, reported `trial` and passed `task check`. With the linked metadata inaccessible, doctor warned, build and test passed, bench refused and the pointer checksum stayed unchanged.

### Integrated review

Against `3f61c59`, the guide and Git checks passed source review and focused regression checks. The adoption replay now refuses optimized Python so assertions cannot silently disappear. The design records the new Git query. The catalog still exposes 66 host tasks. Each activated copy exposes the default and 16 named commands. The README and agent files agree with those commands. No active nested agent files, private identifiers, links to shared tooling or extra host workflows were added.

Host `task check` passed with the existing matching npm installation temporarily linked for the host only. After integration, PowerShell analysis reported no findings on 60 files. The link was removed. The strict packet check passed.

### Final review and delivery

The independent review of `c4abaee` covered all four starters and the adoption guide. No repair was needed. The small Git check stays in each starter so copying a directory requires no external helper. The combined tree with `877b25b` passed the host's `task check`. The merge preserved templates tree `ac38be259e25b52ec953dcda1eec854d91996053`.

Each private pilot commit used the exact Git tree of one starter, including file modes and inactive agent templates. The Linux devcontainer and native Windows jobs ran `task ci` and reported passing product tests in each run.

| Starter | Tree | Pilot commit | GitHub run |
| --- | --- | --- | --- |
| Go | `e634c6a` | `3c9a68d` | [51693339710](https://github.com/nccurry/repository-starters-pilot/actions/runs/51693339710) |
| Rust | `b0a8d01` | `8608e5a` | [51693346268](https://github.com/nccurry/repository-starters-pilot/actions/runs/51693346268) |
| C# | `653ee83` | `f560bb1` | [51693352341](https://github.com/nccurry/repository-starters-pilot/actions/runs/51693352341) |
| Godot C# | `7a42636` | `78e2f6d` | [51693358636](https://github.com/nccurry/repository-starters-pilot/actions/runs/51693358636) |

GitLab CI Lint matched the root and included YAML by blob ID and expanded each configuration to one required `task ci` job. No GitLab runner was used. The earlier negative runs still cover the unchanged assertions and failure handling.
