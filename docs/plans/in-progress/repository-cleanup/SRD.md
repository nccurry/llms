# Repository cleanup requirements

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Preserve installation, configuration and recovery for all four clients. | Run the comparison below before changes and on the integrated revision. Repeat affected cases during P1–P3. |
| REQ-002 | Must | Remove piw without changing Pi support or requiring Docker for setup. | On a clean checkout without Docker, bootstrap, run setup and install Pi skills. Check active scripts, docs and lint settings for stale paths. |
| REQ-003 | Must | Keep bootstrap reproducible on supported platforms and make Task commands consistent. | Run both setup names, doctor, lint, test, check and ci. Repeat setup, check locked downloads and run the existing shared-worktree tests. |
| REQ-004 | Must | Keep script entry points predictable and easy to maintain. | Run changed commands from a checkout with spaces. Verify arguments, output streams and exit codes for success and failure. Run the existing installer and launcher tests. |
| REQ-005 | Must | Run built-in benchmark checks without a global Python command or a model account. | Verify discovery includes the checkpoint comparison tests. Run both checkpoint controls and check the explicit interpreter override. |
| REQ-006 | Must | Run the local checks in a small, repeatable CI job. | Compare local and Linux CI results. Verify that a failing test fails the job and a clean run requires no client credentials. |
| REQ-007 | Must | Make setup, skills, starters and benchmarks easy to find from the README. | Follow each link and try the first example from a clean checkout. Review the rendered header in light and dark themes. |
| REQ-008 | Must | Keep public guidance current and free of private project details. | Review the full diff, including links, images, fixtures and examples. Check moved links and keep active instructions in one place. |

## Installation comparison

Use the last unchanged revision as the baseline. Record its SHA and any
differences from e3f35a0. Reuse the [configuration fixtures](../../../../tests/fixtures/configure/)
and [host adapter tests](../../../../tests/test_host_adapters.py). Use
disposable homes and fake external services. Never use a contributor's
live settings, credentials or session history as fixtures.

For each of `codex`, `claude`, `pi` and `opencode`, compare a fresh install
and an upgrade from the baseline. Exercise `TARGET=all` together too.

- Preview both skills-only and full setup. Verify that client files stay
  untouched and that the reported changes match installation.
- Compare managed skill names and contents, external pins, ownership
  records, effective configuration, hooks, launchers and doctor results.
  Allow only expected differences such as temporary paths, timestamps,
  checkout revision and intentional development-tool updates.
- Seed user settings, a locally edited managed skill and an unrelated
  skill. Check preservation, backup contents and permissions. A single
  target must leave other clients alone. Repeat the install and expect
  no further client changes.
- Exercise a failed replacement with the existing failure tests. Check
  restoration and actionable errors before retrying. A mismatch blocks
  the affected change. Keep the previous implementation until it passes.

## Public commands

Keep `skills:dry-run TARGET=codex` and `skills:install TARGET=codex` as
the primary examples. Preserve existing client shortcuts and the Windows
installer entry point. Simplify their implementation only if callers keep
the same arguments, text and JSON behavior, and exit status. A normal
install honors pinned dependencies. Only an explicit update moves them.

Use the managed Python interpreter for built-in checks. Preserve
`BENCH_PYTHON` and external benchmark environments. Run
`task --exit-code bench:checkpoint:run CONTROL=good` and repeat with
`CONTROL=pilot-miss`. Expect success for the first and a scored failure
for the second. A missing interpreter fails both checks.

## CI and documentation

Use one read-only GitHub Actions workflow for pull requests, pushes to
main and manual runs. Pin actions, set a timeout and cancel superseded
runs. Keep live installs and paid benchmarks out of CI. Check root
scripts with root rules and starter scripts with their own rules.

Follow the [repository templates](../../../../templates/README.md) for
a short AGENTS.md, a CLAUDE.md pointer, llms.txt and script guidance.
Put contributor commands in CONTRIBUTING.md. Link to existing setup
and workflow guides. Use only meaningful badges, such as the actual
workflow status and MIT license. Use public or generic examples throughout.
Exclude internal project names, private URLs, host identifiers and logs.
Preserve completed plans and unresolved proposals when archiving old work.

## Risks and assumptions

| Risk | Owner | Check |
| --- | --- | --- |
| A platform-specific regression escapes Linux checks. | @nccurry | Run changed platform paths on their native systems, including Windows permissions and PowerShell compatibility. Record unavailable checks as pending. |
| A path change breaks an installed integration. | @nccurry | Exercise launchers from a baseline configuration after switching the checkout to the candidate, before reconfiguration. |
