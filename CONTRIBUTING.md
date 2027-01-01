# Contributing

## Prepare a checkout

Start with [setup](README.md#set-up-a-computer). You can run the checks
without signing in to an agent. Use `./bootstrap.sh` in place of `task`
on Linux or macOS and `.\.tools\bin\task.cmd` after bootstrap on Windows.

```sh
task setup
task deps:dev-tools
task tools:install
task check
```

The development tools include linters and PowerShell. The launcher and
configuration tests use the pinned Serena interpreter and GitNexus files. These commands prepare the checkout without
configuring your clients. The first run needs network access. If worktrees
share tools, see [shared worktrees](docs/setup.md#shared-worktrees).

## Choose a check

| Change | Start with |
| --- | --- |
| Skill instructions or links | `task skills:check` and a [matched replay](bench/README.md) |
| Setup or client configuration | `task test:tooling` with the existing temporary profiles |
| Launcher commands | `task test:agent-launchers` |
| Benchmark runner | `task bench:test` |
| Repository starter | Copy it and follow its [own checks](templates/repositories/README.md) |

Run `task lint` for source checks and `task test` for the test suites.
`task check` requires the pinned tools and verifies external skill payloads.
`task --exit-code ci` adds an offline checkpoint replay. Live model calls
are optional. Use the [Windows checklist](docs/setup.md#windows-setup-what-linux-checks-cannot-prove)
for changes to Windows behavior.

## Keep changes reproducible

For a new skill, include a short description explaining when to use it.
Register its install targets in [the installer](scripts/install_skills.py)
and record required dependencies in [the manifest](agent-dependencies.json).
Try a matching prompt and a nearby request that should use a different skill.

When updating [tool versions](docs/setup.md#update-tool-versions), review
the corresponding locks and checksums. Include the commands you ran and
any platform you could not verify in your change summary.
