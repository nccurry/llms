<div align="center">

# <img src="assets/prompt.svg" alt="" width="34" /> llms

**Skills, setup tools and repository starters for coding agents.**

[Get started](#set-up-a-computer) · [Choose a workflow](docs/skill-workflows.md) · [Start a project](templates/repositories/README.md) · [Test a skill](bench/README.md)

[![Check](https://github.com/nccurry/llms/actions/workflows/check.yml/badge.svg)](https://github.com/nccurry/llms/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-238477)](LICENSE)

</div>

Use the same engineering workflows in **Codex, Claude Code, Pi and OpenCode**.
Install just the skills, or set up the tools and client integrations too.

## Use the skills

For a small fix, give the agent a failure it can reproduce.

```text
$debug-and-reproduce Reproduce the reload bug. A bad configuration should
leave the last good one in use. Show the failing test, then fix the bug.
```

For a larger change, a **Plan-Led Change (PLC)** keeps the goal, checks
and next step together. Send these prompts separately in Codex. In Claude
Code, use `/skill-name` and a [Claude preset](docs/skill-workflows.md#choose-an-execution-model).

```text
$plc-planning Plan config reload. Keep the old config if validation fails.
```

Review the plan, then choose where to stop.

```text
$astra-managed-sol-plc-execution Finish P1 on local main, then open a draft PR
for P2 and stop. Verify each change and fix review findings as you go.
```

![Each phase goes through implementation and review. Pause or deliver as agreed.](docs/images/skill-workflow.svg)

Ask **“Are we done here?”** for a read-only answer. A draft PR can be the
requested stopping point while verification on main is still pending.
When you’re ready, ask `$plc-wrapup` to merge the approved PR, verify main
and close the plan. It includes cleanup of finished work for that change.

## Set up a computer

Install [Git](https://git-scm.com/downloads). Linux and macOS need `curl`
or `wget` and `sha256sum` or `shasum`. On Windows, install PowerShell 7
for the agent tools with `winget install --id Microsoft.PowerShell -e`.

Install the [clients you use](docs/setup.md#client-setup) first. Check that
their commands work in the shell where you’ll run setup. The installer
manages skills and tools and leaves client installation and sign-in to you.

```sh
git clone https://github.com/nccurry/llms.git
cd llms
```

Bootstrap installs the pinned tools in [per-user folders](docs/setup.md#how-setup-works)
that your other repositories can share. Choose `codex`, `claude`, `pi`, `opencode` or
`all` as the target.

### Preview and install skills

On Linux or macOS, run the first two commands. Review the preview before
running the third.

```sh
./bootstrap.sh setup
./bootstrap.sh skills:dry-run TARGET=codex
./bootstrap.sh skills:install TARGET=codex
```

On Windows, run these commands in PowerShell.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1
.\.tools\bin\task.cmd skills:dry-run TARGET=codex
.\.tools\bin\task.cmd skills:install TARGET=codex
```

### Set up tools and skills together

After setup, use these commands to preview and apply the full installation.
On Windows, replace `./bootstrap.sh` with `.\.tools\bin\task.cmd`.

```sh
./bootstrap.sh install:dry-run TARGET=all
./bootstrap.sh install TARGET=all
```

After a full install, read doctor’s warnings. In Codex, use `/hooks` to
review the new commands. Codex skips them until you trust them.

Restart the client and ask which copy of `coordinate-workstreams` it found.
Compare the path with the install directory. See [setup and repairs](docs/setup.md#maintain-installed-skills)
if the file is missing or another copy loads.

## Update skills

From a clean `main` checkout, read the preview before installing. If the pull
fails or you see unexpected local changes, reconcile them first.

**Linux or macOS**

```sh
git pull --ff-only
./bootstrap.sh skills:dry-run TARGET=all
./bootstrap.sh skills:install TARGET=all
./bootstrap.sh doctor TARGET=all
```

**Windows** after the first bootstrap

```powershell
git pull --ff-only
.\.tools\bin\task.cmd skills:dry-run TARGET=all
.\.tools\bin\task.cmd skills:install TARGET=all
.\.tools\bin\task.cmd doctor TARGET=all
```

Restart affected clients. Normal installs keep the external versions pinned in
[agent-dependencies.json](agent-dependencies.json). Only use `skills:update`
when you intend to change those pins. [Read the doctor report](docs/setup.md#read-the-report)
to check for conflicts or distinguish tool configuration from skill health.

## Agent tools

The [agent tools guide](docs/agent-tools.md) covers Serena, ast-grep,
GitNexus, cq and the Ponytail skills. Check the GitNexus license before
commercial use. For a new project, start with the [repository templates](templates/README.md)
and keep project rules alongside the code.

## Development

See [Contributing](CONTRIBUTING.md) for the development tools and checks.
The [setup reference](docs/setup.md) covers individual commands and recovery.

## Run an agent benchmark on demand

Try `task --exit-code bench:checkpoint:run CONTROL=good` for an offline
check. Read the final JSON line for the result. The [benchmark guide](bench/README.md)
explains how to replay a request, check skill selection and run external
benchmarks. Live model calls stay out of `task check` and `task ci`.
