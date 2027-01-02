# Sample agent instructions

- Use the commands in [Taskfile.yml](Taskfile.yml). Run `task check` for routine
  validation and `task ci` for the full suite, including the end-to-end tests.
  Use `task format` for intentional formatting changes.
- Change unit and end-to-end expectations together when changing the command's
  output. Keep stdout, stderr and exit status checks in the end-to-end tests.
- Follow the [setup guide](docs/setup.md) for the pinned tools. Keep dependency
  updates explicit and generated output under ignored directories.
- Use named tasks for automation. For a one-off check, run
  `task test:adhoc -- executable arguments` so it gets the same local CPU
  limits. Keep interactive runs and benchmarks on their own tasks.
- Confirm the active checkout before editing. See [worktrees](docs/worktrees.md)
  for output ownership, reports and worker settings.
- See the [docs index](docs/README.md) for script conventions and test guidance.

## Blood

- Blood is young and changes often. Look a call up before you use it: run
  `task blood -- guide` for the language and `task blood -- show <name>` for a
  symbol. Both describe the pinned release and work offline.
- After an edit, run `task blood -- check` and then `task test`. Run
  `task build` too, because some code passes the check and fails to build.
- Blood has no formatter, so match the style of the code around your change.
  `task format` covers the shell and PowerShell scripts.
- Write `caps`, the list of system access a package may use, in every
  `package.blood`. Without it, a local package may use all of it. Keep
  `greeting` at `caps: []`.
- Add a new package to `members` in `workspace.blood`. Blood neither checks nor
  tests a package that is missing there, and does not say so.
- An out-of-range index or an integer overflow ends the program. Check input
  before you index or calculate with it.
- Keep C code, if you ever need it, in one package of its own.
