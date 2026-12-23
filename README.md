# LLM Tools and Skills

Reusable agent skills, tools, and personal setup. Keep project-specific facts,
design notes, build commands, and rules in the project they describe.

- [`skills`](skills/) contains managed Agent Skills; [`scripts`](scripts/) holds their installer and the setup scripts.
- [`templates`](templates/README.md) has starting `AGENTS.md`, `CLAUDE.md`, and `llms.txt` files for new repositories.
- [`piw`](piw/README.md) runs persistent or disposable Pi sessions in Docker Sandboxes.
- [`agent-dependencies.json`](agent-dependencies.json) pins external skills and agent tools.
- [`agent-runtime.txt`](agent-runtime.txt) pins the Python libraries used by setup commands.

## Use the skills

A **PLC** (Plan-Led Change) keeps the requirements, delivery phases, and checks
together. In Codex, use `$skill-name`. In Claude Code, use `/skill-name`.

![A PLC phase goes through planning, implementation, and audit before review or delivery.](docs/images/skill-workflow.svg)

Plan → run one phase → audit and fix → stop for review or deliver → repeat.

### From plan to review

Send one prompt at a time.

```text
$plc-planning Plan config reload. Cover what happens when the new config is invalid.

$monitored-sol-plc-execution Implement P1 in a dedicated worktree.
Run the checks, fix audit findings, and stop there for my review.

$plc-checkpoint What’s left?
```

Ask “What’s left?” for a read-only status report. Send `$plc-checkpoint` on its
own to update the plan.

### Choose where to stop

| Where | What to type |
| --- | --- |
| Draft PR | `$monitored-sol-plc-execution Implement P1 and open a draft PR for my review.` |
| Direct delivery | `$plc-wrapup $clean-stale-worktrees Merge to main, verify it there, and remove this PLC’s finished worktrees.` |

[Workflow guide](docs/skill-workflows.md) · [Model presets](docs/skill-workflows.md#choose-an-execution-model) · [Benchmarks](#run-an-agent-benchmark-on-demand)

## Set up a computer

### 1. Install the prerequisites

| Platform | Install |
|---|---|
| All | [Git](https://git-scm.com/downloads) |
| Windows | PowerShell 7: `winget install --id Microsoft.PowerShell -e` |
| Linux/macOS | `curl` or `wget`, and `sha256sum` or `shasum` (most systems already have these) |

You don't need mise, Task, Python, Node, or uv. Bootstrap downloads pinned copies into this
checkout.

On Windows, setup uses the built-in Windows PowerShell 5.1. Agent apps use
PowerShell 7 (`pwsh`); install it with winget. See troubleshooting below if a global
mise installation has taken over `pwsh`.

### 2. Clone this repository

```bash
git clone https://github.com/nccurry/llms.git
cd llms
```

Keep the checkout in a stable place. Agent configuration points to it, so if you move it,
run `agents:configure` again.

### 3. Install everything

Linux/macOS:

```bash
./bootstrap.sh install TARGET=all
```

Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1 install TARGET=all
```

This installs pinned tools and skills, configures the agents, and runs `doctor`.
`TARGET=all` covers Codex, Claude, Pi, and OpenCode. Use `TARGET=codex`, `claude`, `pi`, or `opencode` for one agent only.

To preview changes, first run bootstrap with no arguments to download the setup
tools, then run `install:dry-run TARGET=all` through the same script.

### 4. Check it works

`install` ends by running `doctor`. Read its report for anything missing. `doctor` checks
installed files and configuration only. Restart your agent apps and try a real query in a
project before relying on a tool.

### Update later

```bash
git pull
./bootstrap.sh install TARGET=all
```

On Windows, run `git pull`, then the same `bootstrap.ps1 install TARGET=all` command as step 3.

Use `skills:install TARGET=all` instead of `install` to update only the skills. Installs are
safe to repeat: unchanged skills are skipped, and changed ones are backed up first.
Installs use the external skill commits recorded in `agent-dependencies.json`. Run
`skills:update TARGET=all` to move them to upstream's latest commit; it rewrites that
tracked file, so commit or discard the change before your next `git pull`.

### Troubleshooting

| Problem | Fix |
|---|---|
| `mise ERROR No version is set for shim: pwsh` | A global mise owns `pwsh` without a version. Run `mise uninstall powershell --all`, then install PowerShell 7 with winget. |
| Agent tools point to an old folder | Run `agents:configure TARGET=all` through bootstrap from the current checkout. |
| `mise ERROR mise version ... is required` | A global mise is running this checkout's shims. Run commands through `./bootstrap.sh` or `.tools/bin/task` instead of a global `task`. |
| A skill install failed | Use `OUTPUT=json` for the failure message. A dry run lists planned backup paths. |

## How setup works

Bootstrap downloads the pinned setup tools into `.tools/` and runs commands from
`Taskfile.yml`. It leaves your shell profile, PATH, and global mise setup unchanged.
Run commands through bootstrap, such as `./bootstrap.sh doctor`, or through
`.tools/bin/task`, which bootstrap writes. A `task` from a global mise may not match
this checkout's pins.

With no arguments, bootstrap prepares the tools and piw development environment.
Use `install TARGET=all` to install skills and configure agents.

See the [setup reference](docs/setup.md) for all commands, version updates,
skill maintenance, and recovery steps.

## Agent tools

| Tool | Main use |
|---|---|
| Serena | Find symbols and references through standard language servers |
| ast-grep | Search structural code patterns through the CLI |
| GitNexus | Query code maps, execution flows, and change impact |
| cq | Store and find lessons from previous debugging locally |
| Ponytail skills | Review code and look for bugs or unnecessary complexity |

The setup above installs and configures these tools.

Run a tool directly with `task tools:run TOOL=ast-grep -- --version`; `TOOL` is any tool listed in
`agent-dependencies.json`.
GitNexus is enabled for a personal noncommercial trial; resolve licensing before commercial use.

See the [agent tools guide](docs/agent-tools.md) for configuration, Serena sessions and
dashboards, GitNexus indexing and licensing, and dependency updates.

## Development

| Command | Checks |
|---|---|
| `task test` | piw application tests, setup-script tests, and agent launchers; no network or live Docker Sandboxes |
| `task lint:python` | Ruff lint, Ruff format check, and Pyright (basic mode, Python 3.11) on the Python outside `piw/`; `scripts/manage_agent_tools.py` also gets Ruff's complexity limit (C901, at most 10) and Pyright strict mode. The files checked are `scripts/`, `skills/` and `tests/`. Pyright also skips `scripts/render_serena_config.py`, which runs in Serena's own environment. Only `task deps:dev-tools` installs the lint tools (`task install` does not); run it first. It installs the hash-pinned tools from `lint/requirements.txt` into `.tools/lint/`. |
| `task lint:shell`, `task lint:powershell`, `task test:powershell` | shellcheck on `bootstrap.sh`; PSScriptAnalyzer (with Windows PowerShell 5.1 syntax and command checks) on every tracked `.ps1` file; Pester tests for `bootstrap.ps1`. `task deps:dev-tools` installs their pinned tools. See [Windows setup](docs/setup.md#windows-setup-what-linux-checks-cannot-prove) for what they cannot prove. |
| `task check` | piw formatting, lint, types, and coverage; `lint:python`, `lint:shell`, `lint:powershell` and `test:powershell` (run `task deps:dev-tools` once first); skill validation and tests; launcher checks. Fetches external skills. |
| `task ci` | `check`, plus a piw build and a smoke test of the installed package; needs `task deps:dev-tools` once first |

`piw/` keeps its own Ruff and strict Pyright settings in `piw/pyproject.toml`. The settings for the
rest are `ruff.toml` and `lint/pyrightconfig.json`. `.git-blame-ignore-revs` lists the
formatting-only commit; run `git config blame.ignoreRevsFile .git-blame-ignore-revs` to skip it in
`git blame`.

Run `task test:agent-launchers` to check only the launchers. If the pinned GitNexus
is installed, these checks also run its real hook. Project commands are available
under `piw:` and `skills:`.

See [skill maintenance](docs/setup.md#maintain-installed-skills)
for installer and validation commands.

## Run an agent benchmark on demand

Run `task --list` to see the `bench:` commands. They call upstream runners
with the arguments after `--`. With no arguments, they show the runner's help.
Install the runner and prepare its sandbox and model credentials according to
its own instructions. These tasks are separate from `check` and `ci`.

| Task | Runner and setup |
| --- | --- |
| `bench:terminal-bench:run`, `bench:swe-bench:run` | [Harbor](https://github.com/harbor-framework/harbor), with Terminal-Bench 2.1 or SWE-bench Verified selected |
| `bench:harbor:run` | [Harbor](https://github.com/harbor-framework/harbor), for any supported dataset or local task |
| `bench:skillsbench:run` | [BenchFlow](https://github.com/benchflow-ai/skillsbench#quick-start), from the SkillsBench checkout |
| `bench:swe-skills:run` | [SWE-Skills-Bench](https://github.com/ControllableModel/SWE-Skills-Bench#quick-start), from its checkout and prepared Python environment |
| `bench:swe-cowork:cli` | [SWE-CoWork](https://github.com/TokenWave-AI/swe-cowork-bench#quick-start), from its `release` directory |
| `bench:distdebug:run`, `bench:distdebug:score` | [DistDebug-Bench](https://github.com/OrderLab/distdebug-bench#quick-start), with its Python package installed |
| `bench:skill-evaluator:run` | SkillEvaluator, for live evals of a local skill |

For example, run one Terminal-Bench oracle case to check the environment,
or ask for help with the SWE-Skills-Bench run options:

```sh
task bench:terminal-bench:run -- --n-tasks 1 --agent oracle
BENCH_DIR=/path/to/SWE-Skills-Bench task bench:swe-skills:run -- --help
```

Set the `BENCH_DIR` environment variable to an absolute path when the runner
needs a different working directory. In PowerShell, use
`$env:BENCH_DIR = 'C:/path/to/SWE-Skills-Bench'` before running Task. Set
`BENCH_PYTHON` to the full path of the runner environment's
interpreter if `python` on your PATH is a different one. Run Linux-only
benchmarks from a Linux environment with Task available. Results, model
selection, task limits, and costs follow the upstream runner's options.

## piw

Install the current piw checkout as a uv tool:

```bash
task piw:install
```

Or install directly from Git using an available uv:

```bash
uv tool install 'git+https://github.com/nccurry/llms#subdirectory=piw'
```

See the [piw README](piw/README.md) for requirements, configuration, commands, and development.
