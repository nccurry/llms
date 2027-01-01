# Tidy the repository and preserve client setup

Make skills, agent setup, repository starters and benchmarks easy to find
and maintain. Retire the unused Docker sandbox wrapper (`piw`). Keep Pi
as a supported client alongside Codex, Claude Code and OpenCode.

## Current Work

Historical record as of 8b666a2. The code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2027-01-01, main at 8b666a2
- Selected work: P1–P5 (REQ-001 through REQ-008)
- Next action: None
- Blocker: None
- Depends on: None
- Current state: All five phases landed. Linux checks passed for all four clients. Native setup checks are deferred to the next setup change for each platform.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Retire piw and remove unused code (REQ-001–002) | @nccurry | Verified — Linux upgrade comparison @ f1a3123 |
| P2 | Simplify Task, bootstrap and tool pins (REQ-001, REQ-003) | @nccurry | Verified — both setup commands and locks @ f1a3123 |
| P3 | Simplify installer scripts and helpers (REQ-001, REQ-004) | @nccurry | Verified — client diagnostics and timeout regression @ f1a3123 |
| P4 | Run checks in CI and fix benchmark discovery (REQ-005–006) | @nccurry | Verified — local CI and both checkpoint controls @ f1a3123 |
| P5 | Refresh the README, repository layout and contributor guidance (REQ-001, REQ-007–008) | @nccurry | Verified — README previews and local links @ f1a3123 |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Delivery

1. **Retire piw.** Move its Python 3.14 selection to the root before
   deleting the package. Remove its Task include, sync, build, test and CI
   calls, lint exclusions and setup instructions. Keep the four client
   targets. Check callers before removing other helpers. A documented
   entry point stays usable even if the repository has no internal caller.
2. **Simplify setup.** Compare the [starter conventions](../../../../templates/repositories/README.md)
   with the root [Taskfile](../../../../Taskfile.yml). Make `setup` the
   documented entry point, retain `deps:install`, add `lint` and share
   checks between `check` and `ci`. Drop the package-only build task.
   Refresh compatible tool pins, checksums and locks together. Preserve
   shared-worktree shim protection and separate development tools.
3. **Improve scripts.** Keep simple commands in Task. Follow the
   [script conventions](../../../../templates/repositories/go/docs/scripts.md)
   for paths, arguments, exits and cleanup. Start with one responsibility
   in [manage_agent_tools.py](../../../../scripts/manage_agent_tools.py),
   such as host diagnostics. Extract code only where it makes a change
   easier to test. Apply that test to skill validation too. Keep the
   existing host adapters and launcher paths. Avoid a new framework.
4. **Check the repository.** Fix the built-in benchmark interpreter and
   test discovery first. Add one Linux workflow that runs the same Task
   commands as a contributor. Keep live model trials optional. Reuse
   starter checks for changes to those examples.
5. **Introduce the project.** Lead with an original SVG mark, a short
   description, links to the four areas and one usable prompt. Show a
   skills-only preview before full setup. Keep the existing diagrams.
   Organize older proposals by disposition and fix incoming links.
   Repeat the compatibility comparison after all five phases.

Keep the skill directories flat and the starters independently copyable.
Leave working configuration and lock files in place unless moving one
solves a demonstrated problem. Preserve the safeguards documented in
[setup hardening](../../completed/setup-tooling-hardening/README.md).

## Evidence

On 2027-01-01, compared the implementation in f1a3123 with c91002c on Linux.

- P1 and P3. Compared fresh installs and upgrades in disposable homes for
  each target and all together. The managed files matched for Codex (56),
  Claude Code (55), Pi (49) and OpenCode (49). A local edit survived in
  backup, unrelated content survived in place and another install made no
  changes. The configuration fixtures matched for previews, permissions,
  repeated configuration and doctor findings. The fixtures use simulated
  client commands. A skills-only install correctly reported missing client
  configuration.
- P2. Both setup commands passed, including a repeat install. Lock entries
  cover six platform combinations. A path containing spaces worked for
  setup, JSON preview and benchmark discovery. An invalid target failed.
  The [Windows checks](../../../setup.md#windows-setup-what-linux-checks-cannot-prove)
  and native macOS setup and upgrade checks did not run. At the next
  setup change for either platform, repeat the installation comparison
  on that platform (REQ-001 and REQ-003).
- P4. A clean checkout exposed a missing Serena interpreter. Preparing
  the existing tool set fixed the failure. The final local
  `./bootstrap.sh --exit-code ci` passed 301 Python setup and skill tests,
  six launcher tests, 23 PowerShell tests and seven benchmark tests.
  [Linux CI](https://github.com/nccurry/llms/actions/runs/53185327125)
  also passed on main at 8b666a2.
  The good control passed, pilot-miss failed as expected and an intentional
  test failure returned a nonzero exit code in a disposable checkout.
- P5. Checked local links and viewed the header in light and dark themes.
  The final design uses a small two-color prompt. Reviewed the diff for
  private references. The audit was a local review without independent
  reviewers.

## Log

- 2027-01-01 Created the plan after reviewing the repository, its starters and the current setup and benchmark commands.
- 2027-01-01 Recorded the implementation and local checks at f1a3123.
- 2027-01-01 Confirmed Linux CI. @nccurry approved deferring native Windows and macOS checks until the next setup change for each platform because native runners were unavailable.
