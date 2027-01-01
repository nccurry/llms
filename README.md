# LLM tools and skills

> “Reproduce the reload bug. Fix it so a bad config leaves the last good one
> in use. Show me the test that failed before the fix and passes now.”

For a change that small, try [debug-and-reproduce](skills/debug-and-reproduce/SKILL.md).
If several people own the fix or it needs more than one release, write down
what each phase must prove and where the agent should stop.

[Install](#set-up-a-computer) · [Update skills](#update-skills) · [Choose a workflow](docs/skill-workflows.md) · [Test a skill](bench/README.md)

## Use the skills

A **Plan-Led Change (PLC)** keeps the goal, checks and next step together.
Send these as separate prompts in Codex. In Claude Code, use `/skill-name`
and a [Claude preset](docs/skill-workflows.md#choose-an-execution-model).

```text
$plc-planning Plan config reload. Keep the old config if validation fails.
```

Review the plan, then name the phases and the stopping point.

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

Keep the checkout here. The agent tools use its path. Bootstrap downloads
the pinned setup tools into `.tools/`.

| What you need | Task |
| --- | --- |
| Only the skills for one client | `skills:install TARGET=codex` |
| Tools, skills, configuration and a check for all four clients | `install TARGET=all` |

Choose your platform below. For skills alone, substitute
`skills:install TARGET=codex`. Targets are `codex`, `claude`, `pi`,
`opencode` or `all`.

For a preview, run the first two lines for your platform. Read the report
before running the third. For a full install without a preview, run only
the third line.

**Linux or macOS**

```sh
./bootstrap.sh
./bootstrap.sh install:dry-run TARGET=all
./bootstrap.sh install TARGET=all
```

**Windows** uses built-in Windows PowerShell for setup.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1 install:dry-run TARGET=all
powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1 install TARGET=all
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

In the examples, replace `task` with `./bootstrap.sh` on Linux or macOS,
or `.\.tools\bin\task.cmd` on Windows after bootstrap.

Run `task deps:dev-tools` once, then `task check` for local checks or
`task ci` to include the package build and smoke test. Use the
[setup reference](docs/setup.md#setup-commands) for individual commands.
[piw](piw/README.md) runs Pi sessions in Docker Sandboxes.

## Run an agent benchmark on demand

Try `task --exit-code bench:checkpoint:run CONTROL=good` for an offline
check. Read the final JSON line for the result. The [benchmark guide](bench/README.md)
explains how to replay a request, check skill selection and run external
benchmarks. Live model calls stay out of `task check` and `task ci`.
