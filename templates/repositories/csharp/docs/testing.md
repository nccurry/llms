# Testing

| Command | Runs |
| --- | --- |
| `task test` | xUnit unit tests, including the greeting expectations |
| `task test:e2e` | Publishes the application and checks it from an empty working directory |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The end-to-end tests check `greet Ada`, `greet "Zoë Lee"`, `greet "   "`, `greet`,
an unknown command and an extra argument. Valid names print one greeting to
stdout and exit zero with empty stderr. The other cases print usage to stderr,
leave stdout empty and exit 2. Each invocation runs the published DLL using the
pinned .NET host, with a fresh profile and no inherited credentials. It can run
without network access after setup and build. Each executable invocation has a
five-second deadline and up to one additional second to capture remaining
output. At the deadline, the test stops the program and its child processes
using a process group on Linux and a Job Object on Windows.

The required suites run through VSTest with the xUnit v3 adapter. Unit tests
exclude the `Suite=E2E` trait and the end-to-end suite selects it. Each required
suite must run at least one test, and a skipped test fails it. See
`artifacts/test/` for unit reports and `artifacts/e2e/` for end-to-end reports,
including each child's stdout, stderr and status. Rerun a failure with
`task test:e2e`.

To prove the test detects a regression, change the greeting without changing
the expected end-to-end output and run the same check before and after restoring
it. See the [README](../README.md#make-your-first-edit) for the edit workflow.
