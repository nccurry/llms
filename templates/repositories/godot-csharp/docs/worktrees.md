# Linked worktrees and worker limits

Run `git rev-parse --show-toplevel` before editing to confirm your checkout.
For example, from a committed copy:

```sh
git worktree add -b trial "../linked trial" HEAD
cd "../linked trial"
./bootstrap.sh
./.tools/bin/mise exec -- task doctor
```

Doctor identifies the current root and Git revision when Git metadata is
accessible. It also prints the checkout's `artifacts/` path and the worker
limits.

On a Linux Docker host, open a trusted local linked checkout in the
devcontainer by mounting the common Git directory at the same absolute path.
The Docker daemon must be able to access the worktree and common directory.

```sh
common_git_dir=$(git rev-parse --path-format=absolute --git-common-dir) &&
    devcontainer up --workspace-folder . \
        --mount "type=bind,source=$common_git_dir,target=$common_git_dir"
devcontainer exec --workspace-folder . ./.tools/bin/mise exec -- task doctor
```

If the linked pointer refers to a path the container cannot resolve, use the
owning Git environment or a compatible mount. Doctor warns when Git metadata
is inaccessible. With a source-only mount, ordinary build and test commands
still work. Commands that record the Git revision require accessible metadata.

## Build output and reports

Keep the NuGet global packages and HTTP caches available to sibling
checkouts. Run `dotnet nuget locals all --list` in the restore environment
to see the effective NuGet paths. Task sets `DOTNET_CLI_HOME` to
`.tools/dotnet-home/` for this checkout's .NET CLI state.

Godot imports assets and builds the game's C# code under `game/.godot/`.
Other .NET projects use their own `bin/` and `obj/` directories. The pinned
editor, local profile and Linux export template are installed under
`.tools/godot/`. The profile can contain settings and game data from
`task run`. Check it for files you need before removing the checkout.

Run one Godot build or export at a time in each checkout. Close the editor
and let the jobs finish before clearing generated output. Save any reports
you still need from `artifacts/test/`, `artifacts/e2e/` and `artifacts/bench/`,
and any Linux export you intend to keep from `artifacts/export/linux/`.

## Worker settings

Local defaults and CI use `BUILD_JOBS=2`, `TEST_HOSTS=1` and `TEST_THREADS=2`.
MSBuild uses the build limit, VSTest uses the host limit for test assemblies
and xUnit uses the thread limit for parallel test collections. The sample has
one test assembly. For example, run `task build BUILD_JOBS=1` or
`task test TEST_HOSTS=1 TEST_THREADS=1` to reduce concurrent work.

Set these variables in your environment to adjust defaults for a shell. Task
command-line values take precedence, then environment values, then repository
defaults. Use positive integers. Run `task doctor` with the same overrides to
see the effective limits.

## Local background work

On Windows and Linux, Task lowers the priority of builds, tests and lint
and uses two thirds of the inherited CPUs, rounded down with a minimum
of one. Task prefers lower Windows efficiency classes or lower Linux
`cpu_capacity` values. It uses ascending CPU IDs for ties or incomplete
data. Copies with the same CPU set and topology share those CPUs.

Windows affinity masks cover one processor group. If Windows reports
multiple groups or Task cannot confirm the group count, Task lowers
priority and leaves affinity unchanged.
Tool worker limits still apply.

Run `task doctor` to see the policy. For a one-off automated check, use
`task test:adhoc -- git status --short`. Pass the executable and arguments
after `--`. Run other tasks directly to avoid applying limits twice.

`task run` builds with the local CPU limits, then launches the application
without those limits. Benchmarks and CI (`CI=true` or `CI=1`) keep their existing
settings. Running `task ci` locally still applies the local policy.
