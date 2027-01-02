### Blood

- Blood is young and changes often, so do not answer from memory. Use
  `blood guide` and `blood show <name>`, which match the pinned release and
  work offline.
- Pin the release in the tool manager and as `toolchain` in `workspace.blood`.
  Change both together, and commit `package.lock`.
- Write `caps`, the list of system access a package may use, in every
  `package.blood`. Without it, a local package may use all of it. Keep logic in
  packages with `caps: []`.
- Keep `std.perf` timers out of logic that has to give the same result every
  time. Blood allows them even with `caps: []`.
- List every package under `members` in `workspace.blood`. Blood silently skips
  a package that is not listed.
- Return errors with `fails` and handle them. An out-of-range index or an
  integer overflow ends the program, so check input first.
- Keep C code in one package of its own.
- Search Blood's standard library and its own packages (`blood pkg search`)
  before writing a helper or adding another dependency.
- Blood has no formatter or vulnerability check. Match the style of the
  surrounding code and review new packages by hand.
- Baseline checks: `blood check`, `blood lint --dead`, `blood test` and
  `blood build`, run through the task runner. Some code passes `check` and
  fails to build.
