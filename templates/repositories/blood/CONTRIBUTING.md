# Contributing

Follow the [first edit](README.md#make-your-first-edit) to run the project.
Use `task format` to format the scripts and `task check` to verify a change.
Blood has no formatter, so match the style of the code around your change.
Run `task test:e2e` to debug product behavior and `task ci` for the full suite
before review. Keep generated files and local configuration out of commits.

For intentional tool or dependency changes, follow the [setup guide](docs/setup.md).
When changing the command's behavior, edit the source and update its unit and
end-to-end tests. Run the focused check against the old behavior to confirm it
catches the change, then verify the intended behavior.
