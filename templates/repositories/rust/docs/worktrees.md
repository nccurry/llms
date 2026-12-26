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

Checkouts can reuse downloaded crates in `CARGO_HOME` and toolchains in
`RUSTUP_HOME`. Doctor prints both paths. See [setup](setup.md#native-setup)
for the starter's cache overrides. Leave the shared caches and toolchains
available when cleaning one checkout.

Mise sets the Cargo target and intermediate build directories to
`artifacts/cargo/` and `artifacts/cargo/build/` in this checkout. Task copies
the executable to `artifacts/bin/`. Native Cargo outside the mise
environment defaults to the workspace's `target/` unless configured
otherwise. Save any reports you still need from `artifacts/test/`,
`artifacts/e2e/` and `artifacts/bench/` before clearing generated output.

## Worker settings

Local defaults and CI use `BUILD_JOBS=2` and `TEST_THREADS=2`. Cargo uses
`--jobs` for builds and passes `--test-threads` to the test runner for parallel
tests. For example, run `task build BUILD_JOBS=1` or
`task test TEST_THREADS=1` to reduce concurrent work.

Set these variables in your environment to adjust defaults for a shell. Task
command-line values take precedence, then environment values, then repository
defaults. Use positive integers. Run `task doctor` with the same overrides to
see the effective limits.

For sustained background work, try smaller worker limits first. If you need to
adjust process priority or CPU affinity further, apply it locally to the process
tree. Keep those settings out of CI, interactive launches and benchmark runs.
