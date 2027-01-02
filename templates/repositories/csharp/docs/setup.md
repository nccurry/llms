# Setup and CI

## Native setup

- On Linux x64, use glibc 2.39 or newer for the pinned Lychee binary. The
  devcontainer uses Debian trixie. Install Bash, Git, curl, GNU core utilities,
  util-linux, and PowerShell's runtime libraries, including ICU and OpenSSL.
- On Windows x64, use Git, `curl.exe` and either Windows PowerShell 5.1 or
  PowerShell 7 to start bootstrap. The pins include a native Windows Lychee
  binary.

First setup needs network access for tool installation and dependency restore.

Review the platform bootstrap, `mise.toml`, `mise.lock`, `Taskfile.yml` and
`scripts/` before running bootstrap. The script downloads and verifies the
pinned mise executable and installs the Task version needed to enter
`task setup`. Setup installs the remaining pinned tools, runs doctor and
restores dependencies. Rerunning bootstrap is supported. Shell profile changes
are unnecessary.

Use the [README invocations](../README.md#set-up-a-copy) in a fresh shell to
run any Task command. For example, pass `doctor` in place of
`run -- greet Ada`. Doctor reports selected tools and limits without
installing anything. Follow the recovery command in its diagnostic if a tool
is missing. If bootstrap was interrupted, resolve the reported error and
rerun the same script.

The tasks ignore your global mise configuration, because a tool listed there is
missing from this project's lock and would stop setup.

## Updating tools and dependencies

When changing a pin under `[tools]` in `mise.toml`, run `mise lock` using the
local mise executable and review the resulting `mise.lock` before committing
both files. Keep the exact .NET SDK patch version identical in
global.json and the mise pin.

When updating mise itself, update the bootstrap `mise_version` under
`[vars]` along with `mise_sha256_linux_x64` for the Linux executable and
`mise_sha256_windows_x64` for the Windows archive. Refresh
`mise_sha256_windows_exe` and `mise_sha256_windows_shim` for the verified
archive's extracted executable and shim. Test both bootstrap entry points.
For a PowerShell module update, refresh its version and package checksum in
`scripts/ScriptTools.psd1`.

For NuGet dependency changes, update the central versions in
`Directory.Packages.props` and run the following command with the pinned tools
on PATH. Replace the solution name if you renamed the project.

```sh
dotnet restore Sample.slnx --configfile NuGet.Config --force-evaluate "-p:RestoreLockedMode=false"
```

Review each changed `packages.lock.json`. Run `task deps:restore` to fetch
the recorded dependencies and `task deps:check` to verify them. Both use
locked mode and share the same checks.

Run `task deps:audit` separately. It reads the audit sources in `NuGet.Config`.
Unavailable advisory data and known vulnerabilities each fail the audit.
Run the end-to-end tests
offline after setup and build to verify the executable without downloads.

## Devcontainer and GitHub

Open the copy in a devcontainer using its `.devcontainer/devcontainer.json`.
The Docker host needs to be able to mount the workspace. Use a Linux x64 Docker
host and the Dev Container CLI for command-line use:

```sh
devcontainer up --workspace-folder .
devcontainer exec --workspace-folder . ./.tools/bin/mise exec -- task ci
```

Setup runs during container creation under the workspace user. The GitHub
workflow at `.github/workflows/check.yml` uses the same devcontainer for Linux
and a native Windows job. Both run `task ci`. On failure, the workflow
attempts to upload the test reports with three-day retention. If the upload
fails, including when the storage quota is reached, the test diagnostics
remain in the job log. The workflow uses read-only repository access. Keep
publishing and secrets out of these checks.

## Optional GitLab CI

In the copy, rename `.gitlab-ci.template.yml` to `.gitlab-ci.yml`. Its local
include loads `.gitlab/ci/pipeline.yml`. Confirm the expanded configuration
with the project's CI Lint before enabling the job.

Use an isolated, disposable Linux worker with Docker, Node.js and npm. The
pipeline runs the pinned Dev Container CLI through `npx`, so the worker needs
access to the npm registry to fetch it. The worker's Docker daemon must be able
to bind-mount the checkout at the path seen by the CLI. Remove the job's
container and disposable worker when the job ends. Keep untrusted code off
shared workers with Docker access.
