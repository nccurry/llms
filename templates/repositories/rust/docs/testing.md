# Testing

| Command | Runs |
| --- | --- |
| `task test` | Cargo library, binary and integration tests, followed by a separate doctest run |
| `task test:e2e` | Builds the executable and tests it from a separate working directory |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The end-to-end tests check `greet Ada`, `greet "Zoë Lee"`, `greet "   "`,
`greet`, an unknown command and an extra argument. Valid names print one
greeting to stdout and exit zero with empty stderr. The other cases print usage
to stderr, leave stdout empty and exit 2. Each run uses an isolated working
directory and can run without network access once built. Each executable
invocation has a five-second deadline and up to one additional second for
cleanup. At the deadline, the test stops the program and its child processes
using a process group on Linux and a Job Object on Windows.

Each required suite must run at least one test, and an ignored test fails it.
Inspect the Cargo reports under `artifacts/test/` for unit and doctest failures.
The `e2e` Cargo feature selects the end-to-end suite. Ordinary `cargo test` runs
the routine tests and doctests.

For an end-to-end failure, inspect the separate streams and status in
`artifacts/e2e/`, then rerun `task test:e2e`. To prove the test detects a
regression, change the greeting without changing the expected end-to-end output
and run the same check before and after restoring it. See the
[README](../README.md#make-your-first-edit) for the first-edit workflow.
