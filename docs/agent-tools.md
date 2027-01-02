# Agent tools

[Back to the README](../README.md#agent-tools).

For installation commands, see [Set up a computer](../README.md#set-up-a-computer).

- [Versions and dependency updates](#versions-and-dependency-updates)
- [Tool entries in agent-dependencies.json](#tool-entries-in-agent-dependenciesjson)
- [Agent configuration](#agent-configuration)
- [Check tools in a project](#check-tools-in-a-project)
- [Serena sessions and dashboards](#serena-sessions-and-dashboards)
- [Run a tool from any project](#run-a-tool-from-any-project)
- [GitNexus indexing and licensing](#gitnexus-indexing-and-licensing)
- [Project boundaries](#project-boundaries)

## Versions and dependency updates

Keep native tool versions in mise and agent package and external skill versions in
`agent-dependencies.json`. Host configurations should use those versions.
`agent-tools/package-lock.json` records the full npm dependency tree. After changing npm
tool versions or any override, run `task tools:lock` and review the changes before
installing. It keeps the indirect npm packages already in the lockfile. To update those too,
delete `agent-tools/package-lock.json` first. Serena's indirect packages in
`agent-tools/serena-constraints.txt` move to their latest allowed versions on every run.

The npm overrides under `gitnexus` replace two packages whose allowed versions all have
security advisories. GitNexus 1.6.12 asks for `glob` 13, and every release from 9.2.0 to
15.0.13 is affected. Its database package builds with `cmake-js`, which asks for `tar` 7.
Recheck both when updating GitNexus, and index a small project to check the result.

The npm tools install together in a temporary directory. A failed npm run leaves the
existing tools in place.

Reviewed Serena security overrides also live in `agent-dependencies.json`. uv applies
these with `--overrides` because Serena 2.1.0 pins older filelock and Werkzeug versions.
`uv pip check` still reports those two version conflicts. Check the reviewed versions
and language-server behavior; record the conflicts when reporting the result.

## Tool entries in agent-dependencies.json

Each `tools.<name>` entry says how its tool is installed, so install, the command that
runs the tool, version checks, `task deps:check`, `tools:lock`, `doctor` and `tools:run`
all read the entry; the install, command, version and lock code in
`scripts/manage_agent_tools.py` names no tool. Every entry has `version`, `installer` and
`bin`, plus these fields for its installer:

| Field | Meaning |
| --- | --- |
| `installer` | `uv` (a Python package in its own environment), `npm` (a package in the shared npm folder, installed from `agent-tools/package-lock.json`) or `github-release` (an archive checked against `checksums`) |
| `bin` | The main program the tool installs |
| `extra_bins` | Optional list of other programs it installs, such as `serena-hooks`. Informational: nothing reads it, and host hooks name the programs they call |
| `package` | `uv` and `npm`: the package name (`@scope/name` is allowed for npm) |
| `python`, `dependency_overrides` | `uv`: the Python version of its environment, and optional reviewed `package: version` overrides |
| `runs_with` | `npm` only, required. `native` runs the file directly; `node` runs it with the pinned Node |
| `entry` | Required when `runs_with` is `node`; not allowed for other installers. The script path inside the package, used when the package is not installed yet |
| `source`, `release`, `checksums` | `github-release`: the GitHub repository URL; the download folder of the pinned tag (`.../download/<tag>`, the tag ending in `version`); SHA-256 per asset named `<bin>_<system>_<machine>.<ext>` |

Setup checks every entry when it reads the file and stops with a message such as
`tools:install: agent-dependencies.json tools.gitnexus.installer must be one of uv, npm, github-release`
before it downloads or writes anything. It also refuses names and paths that could leave
the `agent-tools` folder: the tool name, `bin` and `extra_bins` must be plain names (letters, digits, `.`,
`_`, `-`, starting with a letter or digit); `package` must be a package name; `entry`
must stay inside the package; and `version`, `python` and override versions must look like
versions.

To add another tool that installs one of these ways, add its entry and, for `uv` or `npm`,
run `task tools:lock`. Install, `tools:run`, `doctor` and `deps:check` then work with no
code change, and `configure` requires every pinned tool to install cleanly. Connecting a
tool to each agent host is separate code in `scripts/manage_agent_tools.py`: `servers()`
for the MCP server entries, the per-host native setup steps (`register_serena`,
`set_up_gitnexus`, the cq install) and the hook helpers. A new way of installing needs a
new installer record in `INSTALLERS` in the same file.

## Agent configuration

The tools and their launch scripts live in `~/.local/share/agent-tools`
(`%LOCALAPPDATA%\agent-tools` on Windows), so agents keep working when this checkout moves.
Agent configuration names paths there that stay the same when a version changes. Rerun
`agents:configure` after changing what setup writes, not after every version update.
Managed Codex tools use `~/.codex`. Setup rejects a custom `CODEX_HOME` before making
changes; skills-only installation still supports custom destinations.

Setup uses local connections for managed MCP servers, backs up their previous
settings, and keeps unrelated servers and preferences.

GitNexus's installer manages its bundled skills and hooks. Setup keeps its post-commit
stale-index reminder and removes its search hook, which reopened the graph database on
every Grep, Glob, and Bash call (about 0.9 s each); query the GitNexus MCP server instead.
Local launchers use the pinned Node version and separate storage for each project or
worktree, and give `analyze` a 4 GiB database buffer. Exclude large generated folders
from an index with the repository's `.git/info/exclude`.

Setup also adds Serena's hooks (`serena-hooks activate`, `remind`, and `cleanup`) to
Claude and Codex, so agents load Serena's tools and are reminded to use them during long
grep or file-read runs. Codex asks you to approve new hooks once with `/hooks`.

Doctor asks the local Codex CLI which of these hooks still need review.
If the CLI is missing or cannot report trust, check `/hooks` in the app.
An enabled hook can still be waiting for approval.

OpenCode setup keeps existing `opencode.jsonc` or legacy `config.json` files and
preserves JSONC comments with the locked upstream parser. Before tool installation,
a dry run reports that source validation is pending. Check project and runtime
configuration overrides in OpenCode itself.

## Check tools in a project

Select the checkout by its canonical absolute path. See the Serena and
GitNexus sections below for what to verify before relying on a query.
cq stores its data locally.

Use the app's documented integrations where available, or run the CLI. Pi does not
need an extra MCP bridge. After installation, run `doctor` and try real queries in
the selected project to check language servers, indexes, and agent connections.

## Serena sessions and dashboards

On Linux and macOS, `tools:install` prepares the locked PowerShell runtime
for Serena. Setup uses it when `pwsh` is missing from the launcher’s PATH.
Windows uses the PowerShell 7 prerequisite.

A new checkout gets Python and PowerShell symbol support through the tools
interface. Setup keeps existing Serena project files. If auto-detection
selected only PowerShell, add `language_servers: [python, powershell]` to
`.serena/project.local.yml` in this checkout. In a new session, ask
Serena to find `checkout_label` in `scripts/install_skills.py` and
`Get-PinnedMiseVersion` in `bootstrap.ps1`.

Use a dedicated Serena stdio process on demand for a checkout that needs symbol
tools. The managed configuration uses `--project-from-cwd` to select the nearest
Serena or Git root. Open the client in the intended checkout. When configuring a
dedicated connection manually, run the pinned CLI from this repository with the
worktree's canonical absolute path.

```sh
task tools:run TOOL=serena -- start-mcp-server --project "<absolute checkout path>" --context codex --transport stdio --open-web-dashboard false
```

Use the appropriate context for your client. Check that the startup log or
activation response names the exact checkout and that a read-only lookup of a
known tracked file agrees. If the process you own starts without a project,
try activating the exact path once. If activation or path verification fails,
or the client cannot guarantee a dedicated connection, stop Serena writes and
continue with text searches and explicit file paths. A session ID or a project
name alone cannot establish isolation.

For C#, the launcher puts a direct .NET host with the Roslyn runtime on
PATH, ahead of mise shims. This applies to the MCP server and to
`tools:run` for `serena project health-check` and `serena project index`.
When the selected checkout has a
`global.json` in its root or an ancestor, .NET must accept its SDK selection
from that checkout before Serena starts. If startup reports a missing SDK,
check the checkout's SDK and make an installation with the required runtime
available on PATH. For another checkout, open a fresh connection so the
launcher can select that checkout's SDK.

Without a `global.json`, the launcher skips SDK selection. If it finds no
compatible direct host, it preserves PATH and lets Serena start with its
usual language support. Check the startup log for Roslyn and verify a
known C# symbol before relying on C# results. If Roslyn fails, use the
local file fallback.

`task agents:configure` adds these user preferences while keeping other settings,
registered projects, and comments:

```yaml
gui_log_window: false
web_dashboard: true
web_dashboard_open_on_launch: false
web_dashboard_interface: browser
```

Preferences live in `~/.serena/serena_config.yml`, or under `SERENA_HOME` when set.
Setup records that home in the Serena launcher so desktop and CLI sessions use the
same settings. If an agent's existing override points elsewhere, setup stops before
making changes. Select that home explicitly to keep using it.

Setup backs up the configuration and replaces it atomically. Dry runs show changes
without writing files. `doctor` checks preferences and launcher arguments.

New sessions keep a local dashboard available without opening windows, tray icons,
or browser tabs. Open it with Serena's `open_dashboard` tool or its logs. Apply
changed startup settings when starting new sessions.

In Serena 2.1.0, switching away from a checkout with a stopped language server
can try to restart that server during shutdown. If the old checkout was
retired, use a fresh stdio process for the surviving checkout. Leave sessions
owned by other agents running.
See Serena's [multiple-project guidance](https://oraios.github.io/serena/02-usage/040_workflow.html)
and [dashboard settings](https://oraios.github.io/serena/02-usage/060_dashboard.html).

## Run a tool from any project

Use Task to run installed CLIs without adding package caches to your global PATH:

```bash
task tools:run TOOL=ast-grep -- --version
```

From another project, call this checkout's bootstrap by its absolute path with the
same arguments. Bootstrap records your current folder in `LLMS_CALLER_CWD`.
`tools:run` runs there and returns the tool's exit code. It does not install or
configure anything. `TOOL` is any tool name in `agent-dependencies.json`; an unknown
name fails with the list of valid names.

## GitNexus indexing and licensing

GitNexus is enabled for a personal noncommercial trial. Its PolyForm Noncommercial
license restricts commercial use, including work on private source code. Resolve
commercial licensing with its maintainers before using it for commercial work.

Build an index explicitly with `--index-only` and a unique `--name` for the
canonical checkout path. Setup stores separate indexes under
`gitnexus-indexes` in that `agent-tools` folder, outside the project being inspected.
Use a current primary checkout's index for background context and label its
revision. For branch-specific callers, flows, or impact, verify the index path,
indexed revision, and source content against the target checkout. If the
index is missing or stale, inspect current source or run an authorized
analysis. Starting a worktree, reading docs, and reviewing source need no
index build. After relevant changes reach the primary branch, coordinate one
refresh with its index owner when the index is idle.

## Retire a checkout

Use the [checkout cleanup check](../skills/clean-stale-worktrees/references/cleanup-check.md)
to account for the worktree and its outputs. Follow the
[Serena and GitNexus retirement steps](../skills/clean-stale-worktrees/references/code-intelligence.md)
for registrations and indexes before removing the checkout directory.

## Project boundaries

Keep agent tool installation and configuration here. Project builds, tests, CI,
and contributor setup should work without these tools. Keep optional checks of
project agent guidance here too.
