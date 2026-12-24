# Testing

| Command | Runs |
| --- | --- |
| `task test` | Cargo library, binary and integration tests, followed by a separate doctest run |
| `task test:e2e` | Builds the executable and tests it from a separate working directory |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The process tests check `greet Ada`, `greet "Zoë Lee"`, `greet "   "` and `greet`.
Valid names print one greeting to stdout and exit zero with empty stderr.
A missing or whitespace-only name
prints usage to stderr, leaves stdout empty and exits 2. Each run uses an
isolated working directory and can run without network access once built.
Each executable invocation has a five-second deadline and up to one
additional second for cleanup. The test writes each stream directly to a
report file. At the deadline, a process group on Linux or a Job Object on
Windows stops the child tree.

Each required suite must run at least one test. Inspect the Cargo reports
under `artifacts/test/` for unit and doctest failures.
The `e2e` Cargo feature selects the external process suite.
Ordinary `cargo test` runs the routine tests and doctests.

For a product failure, inspect the separate streams and status in
`artifacts/e2e/`, then rerun `task test:e2e`. To prove the test detects a
regression, change the greeting without changing the expected process output
and run the same check before and after restoring it. See the
[README](../README.md#make-your-first-edit) for the first-edit workflow.
