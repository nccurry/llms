# Setup reference

[First install](../README.md#set-up-a-computer) · [Update skills](../README.md#update-skills) · [Read the report](#read-the-report) · [Recovery](#recover-from-a-failed-install)

## How setup works

| Part | What it does |
|---|---|
| `bootstrap.sh` / `bootstrap.ps1` | Downloads a checksum-verified, pinned mise and Task into `.tools/`, then passes its arguments to Task |
| `mise.toml` / `mise.lock` | Pin Task, uv, and Node, with their download checksums |
| `Taskfile.yml` | Defines the install, check, development, and update commands |
| `scripts/` | Install skills and tools, and merge agent configuration |

Downloaded tools and setup files stay in the ignored `.tools/` folder. Bootstrap
leaves your shell profile, PATH, and global mise setup unchanged.
uv manages Python and reads the version from
[`.python-version`](../.python-version).

With no arguments, bootstrap runs `setup`. This prepares the pinned tools and Python
runtime. It does not install skills or configure agents.

Run tasks from this checkout. Where a guide says `task`, use `./bootstrap.sh`
on Linux or macOS and `.\.tools\bin\task.cmd` on Windows after the first
bootstrap. This avoids conflicts with a global mise. For `tools:run`,
bootstrap remembers the caller’s project in `LLMS_CALLER_CWD`.

Add `OUTPUT=json` to a skill command or doctor for a machine-readable
report. Read stdout separately from setup diagnostics and check the exit code.

## Client setup

Install only the clients you plan to use. Open a new terminal and check
each command with `--version`. Run doctor from that same terminal.

| Client | First run |
| --- | --- |
| [Codex](https://developers.openai.com/codex/cli/) | Sign in and review the local commands in `/hooks` after setup. |
| [Claude Code](https://code.claude.com/docs/en/setup) | Run `claude` in the checkout to sign in and review folder trust. On Windows, if `claude.exe` is in `%USERPROFILE%\.local\bin`, add that folder to your user PATH. |
| [Pi](https://pi.dev/) | Configure a provider or use `/login` in Pi. |
| [OpenCode](https://opencode.ai/docs/) | Match the CLI to the desktop app’s major version. A v1 CLI can report a missing session table against a v2 database. Check the version before changing any data. |

For SSH, check `ssh HOST 'command -v pi; command -v opencode'` from your
local machine. If only interactive shells find the commands, make the
client directories available before the noninteractive return in the
remote shell profile. Check `~/.local/bin` and `$(npm prefix -g)/bin` on
Linux, or the prefix you chose when installing with npm.

## Setup commands

| Task | What it does |
|---|---|
| `install TARGET=...` | Runs `setup`, `tools:install`, `skills:install`, `agents:configure`, and `doctor` in order |
| `install:dry-run TARGET=...` | Shows the tool, skill, and configuration changes without making them |
| `setup`, alias `deps:install` | Prepares pinned Task, uv, Node and the Python runtime |
| `deps:dev-tools` | Install the pinned lint tools, PowerShell, Pester and PSScriptAnalyzer for development. Run this and `task tools:install` before `task check`. |
| `deps:dev-tools:lock` | Regenerates `lint/requirements.txt` and `lint/mise.lock` after you edit `lint/requirements.in` or `lint/mise.toml` |
| `lint:python` | Runs Ruff lint, Ruff format check, and Pyright on Python source; `scripts/manage_agent_tools.py` also gets Ruff's complexity limit (C901, 10) and Pyright strict mode |
| `lint:shell` | Runs shellcheck on `bootstrap.sh` and `scripts/ensure_mise_tools.sh` |
| `lint:powershell` | Runs PSScriptAnalyzer on repository scripts outside the starter templates, including its Windows PowerShell 5.1 syntax and command checks |
| `test:powershell` | Runs the Pester tests for `bootstrap.ps1` in `tests/powershell/` |
| `tools:install` | Installs the pinned Serena, ast-grep, GitNexus, and local cq |
| `tools:run TOOL=... -- ...` | Runs a local tool with its arguments in the caller's project or worktree; `TOOL` is any tool in `agent-dependencies.json`, and an unknown name fails with the list of valid names |
| `skills:install TARGET=...` | Installs the managed skills and the external skills they need |
| `agents:configure TARGET=...` | Adds the tools to each agent's configuration and keeps existing settings |
| `doctor TARGET=...` | Checks installed files, launcher settings and the selected clients. See [runtime checks](#read-the-report). |
| `deps:versions` | Reports the selected tool versions |
| `deps:check` | Reports available updates without changing pins |

## Maintain installed skills

For a routine update, follow the [platform commands](../README.md#update-skills).
The default is `TARGET=all`. Use `TARGET=codex` for just Codex or substitute
`claude`, `pi` or `opencode`. For example, `task skills:update TARGET=codex`
installs only for Codex but changes the shared pins for future installs.

| Task | When to use it |
| --- | --- |
| `skills:list` | Find the selected skills, install folders and backup locations. |
| `skills:dry-run` | Preview creates, changes and retirements. Installed files stay untouched. |
| `skills:install` | Apply the checkout’s skills and pinned external versions. |
| `doctor` | Check files, alternate copies and tool configuration after installation. |
| `skills:fetch` | Restore the pinned external cache without changing installed skills. |
| `skills:validate` | Check cached sources, packaging and dependencies offline. |
| `skills:test`, `skills:check` | Run script tests, or fetch, validate and test together. |
| `skills:update` | Install upstream external revisions and rewrite [the pins](../agent-dependencies.json). Review and commit that change separately. |

### Read the report

**Check the source first.** On `main`, run `git fetch origin`, then
`git status --short --branch`. Check for edits or divergence. Compare
`git rev-parse HEAD origin/main` with the short hash in the first line,
such as `Preview from ./skills (abc123456)`. In JSON use `checkout` for the
installer and `skills.checkout` for doctor. If the checkout is only behind,
`git pull --ff-only` brings it forward. Without Git metadata the revision
is unknown.

If you see local changes, review `git diff`, `git diff --cached` and
untracked files. Save your work on a branch before updating main. If the
branches diverged, inspect `git log --oneline --left-right HEAD...origin/main`
and reconcile the commits before installing.

| What you see | What to do |
| --- | --- |
| Missing or changed files | Inspect local edits, preview that target, install and run doctor again. |
| Conflicting copies, even with zero updates | Compare the two paths. Preserve local changes and move the stale alternate outside skill search paths. Reinstalling leaves it in place. |
| Codex hooks pending review | Open `/hooks` in Codex. Review each changed command before trusting it. |
| Serena cannot find `pwsh` | Run `tools:install` and `agents:configure`. On Windows, install PowerShell 7 first. |
| Missing external source | Run `skills:fetch` and retry validation. |
| Matching skill files and a tool warning | Check the named tool separately in the [agent tools guide](agent-tools.md). |

A configuration error makes doctor exit nonzero. Client warnings can appear
even when `healthy` is true. Doctor checks Codex hook trust, Claude sign-in
and Serena status, Pi’s offline model list and OpenCode’s managed MCP
connections. These checks can start clients and servers. They send no
model prompts and grant no trust.

If OpenCode reports a Serena handshake error, run `agents:configure TARGET=opencode`
and reload OpenCode. Setup defaults Serena to the legacy handshake on v2
and keeps any explicit protocol you chose. Check `opencode mcp list` again.

Restart the affected client. In a new session ask “Which path did you load
for `coordinate-workstreams`?” Check its file read against the target
directory. File checks alone cannot tell you what the client loaded.

### Recover from a failed install

The installer backs up changed skills before replacement and attempts to
restore them if a write fails. Compare the reported backup folder with the
actual files. A preview shows prospective paths. The install report gives
the paths used. Preserve backups until you’ve checked the restored files.

Fix the reported error, preview, then retry. To roll back a version, run
`skills:install` from a checkout of the known good revision. If you moved
the tools checkout, rerun `agents:configure` there.

Each target has an ownership record beside its skills folder, for example
`~/.claude/.skills-installed.json`. Previously managed skills removed from
this repo and known retired names move to backups on install. Legacy
backup folders also move outside the search path. Unrelated skills stay put.

### For maintainers

Use `task test:tooling` for setup changes and the [benchmark guide](../bench/README.md)
for behavior. The [Python installer](../scripts/install_skills.py) accepts
custom paths. [The PowerShell wrapper](../scripts/run_install_skills.ps1)
requires an existing Python runtime.

## Update tool versions

For native tool updates, edit `mise.toml`, then refresh `mise.lock` with this checkout's
mise binary. `vars.mise_version` selects the bootstrap release. Change the six
`mise_sha256_*` values with it, from the release's `SHASUMS256.txt`. Keep exact version pins
and review lockfile changes. `deps:check` reports updates without applying them.

### Development tools

| To change | Edit |
| --- | --- |
| Python lint tools | `lint/requirements.in` |
| tomlkit | `agent-runtime.txt` and `lint/requirements.in` together |
| ShellCheck or PowerShell | `lint/mise.toml` |
| Pester or PSScriptAnalyzer | Version and package SHA-256 in `lint/powershell-modules.json` |

For Python and mise changes, run `task deps:dev-tools:lock`. Review
`lint/requirements.txt` and `lint/mise.lock`, then rerun
`task deps:dev-tools` and the relevant checks. Development pins are separate
from `deps:check`. PowerShell checks import the pinned modules by exact path.

### Shared worktrees

On Unix, bootstrap and `deps:tools` check whether another checkout owns
`.tools/mise/data`. A linked worktree can use existing shims. If a tool
is missing, run `./bootstrap.sh deps:tools` in the checkout named in the
error. Installing from a temporary worktree could leave shims pointing
at a binary that disappears when you remove the worktree.

Lint tools use `.tools/lint-mise/data`. If you linked the entire `.tools`
folder, run `tools:install` and `deps:dev-tools` in its owning checkout.

## Windows setup: what Linux checks cannot prove

On Linux, `lint:shell`, `lint:powershell`, `test:powershell`, `test:tooling` and
`test:agent-launchers` check the Windows path as far as a Linux host can: shell and PowerShell
syntax (including Windows PowerShell 5.1 compatibility), the logic of the functions in
`bootstrap.ps1`, and the exact commands the Python and Node code build for Windows. Nothing runs
Windows itself. These behaviors need a Windows host:

- `cmd.exe` parsing of `.tools/bin/task.cmd` (its quoting, `%~dp0`, `%SystemRoot%` and `%*`).
- Windows PowerShell 5.1 at runtime. The Linux checks run PowerShell 7 and only read the 5.1
  command list; they cannot catch a difference in behavior.
- The ACLs that `scripts/set_private_permissions.ps1` writes.
- `deps:tools` when `.tools/mise/data` is a junction to another checkout's data. On Linux, a
  script refuses to install into a shared directory; on Windows that step is skipped, and nothing has run it.
- Codex running the Windows hook commands through `cmd`: the Serena hook command line and the
  GitNexus `commandWindows` value that starts Windows PowerShell with `-EncodedCommand`.

### Check these on a Windows host

Use a Windows 10 or 11 machine with Windows PowerShell 5.1 and a user account that is not an
administrator. Use a checkout path with a space and an apostrophe, such as
`C:\Users\Test User\My 'Repos'\llms`. To check the typographic apostrophe case too, use
`O’Brien` (with U+2019) in the user folder name. Run the PowerShell commands in a Windows
PowerShell 5.1 window in the checkout, and the `cmd` commands in a `cmd.exe` window.

1. Run `powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1 deps:install`. It
   should end without an error and create `.tools\bin\mise.exe`, `.tools\bin\mise-shim.exe` and
   `.tools\bin\task.cmd`.
2. Check the line endings of a new `task.cmd` (delete `.tools\bin\task.cmd` and run step 1 once
   more to get one). This should print `True`:
   `$b = [IO.File]::ReadAllBytes('.tools\bin\task.cmd'); ($b | Where-Object { $_ -eq 10 }).Count -eq ($b | Where-Object { $_ -eq 13 }).Count`
   Run step 1 again and check that the file's last write time did not change. A `task.cmd` that
   differs only in line endings (for example one with LF endings) is deliberately left as it is: it
   runs the same, and rewriting a batch file while `cmd` runs it breaks the run. To check that,
   convert the file to LF
   (`(Get-Content .tools\bin\task.cmd -Raw).Replace([string][char]13, '') | Set-Content -NoNewline .tools\bin\task.cmd`),
   run step 1, and confirm the file is still LF and `task --version` (step 3) still works.
3. In a `cmd.exe` window in a different folder, run
   `set "PATH=<checkout>\.tools\bin;%PATH%"`, then `task --version`, then `task` with no
   arguments. Both should run through the bootstrap and print Task output, not a parse error from
   `cmd`. Use `task` for the next steps in this window.
4. Run `task deps:tools` twice. The second run should finish without an error. Then check a
   junction: make a second checkout (for example `git worktree add ..\llms-second`), and in it
   run `cmd /c mklink /J .tools\mise\data <first checkout>\.tools\mise\data` (create `.tools\mise`
   first), then `powershell -NoProfile -ExecutionPolicy Bypass -File .\bootstrap.ps1 deps:tools`.
   It should end without an error. Back in the first checkout, run
   `.tools\mise\data\shims\node.exe --version`; it should still print Node's version. Remove the
   junction (`rmdir .tools\mise\data` removes only the link) and the second checkout afterwards.
5. Run `task tools:install`, `task agents:configure TARGET=codex` and `task doctor TARGET=codex`.
   `doctor` should report no problems.
6. Read the Codex hook commands with PowerShell and run each one by hand in a `cmd.exe` window.
   List them with:
   `(Get-Content "$env:USERPROFILE\.codex\hooks.json" -Raw | ConvertFrom-Json).hooks.PSObject.Properties | ForEach-Object { $n = $_.Name; $_.Value.hooks | ForEach-Object { "[$n]"; $_.command; $_.commandWindows } }`
   It prints each event's name, then each hook's `command` and (when it has one) `commandWindows`.
   Paste each `commandWindows` value, or the `command` value for a hook without one, into `cmd`
   with `echo {} |` in front, for example `echo {} | "C:\...\serena-hooks.exe" remind --client=codex`.
   Each should start without a quoting or parsing error. (A hook may print a message or an error
   about the empty event it received; that is fine.)
7. Check the ACLs on something setup always restricts. When setup updates a config file that
   already exists, it keeps that file's own ACL, so `config.toml` is not a good check on a profile
   that already had one. Backups are always restricted: run
   `icacls .tools\agent-tools\config-backups` and then `icacls` on the newest folder inside it.
   Only your account and `SYSTEM` should appear, and inheritance should be off. If there is no
   `config-backups` folder, setup updated no existing file (a fresh profile): then
   `icacls "%USERPROFILE%\.codex\config.toml"` shows the ACL of a file setup created, with the same
   expected result.
8. Start Codex, open a project, and confirm that the session-start hook runs without an error in
   its log.

Record anything that differs in the PR or issue that asked for the check.

See the [agent tools guide](agent-tools.md#versions-and-dependency-updates) for npm
lockfiles and Serena overrides.
