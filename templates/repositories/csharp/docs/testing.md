# Testing

| Command | Runs |
| --- | --- |
| `task test` | xUnit unit tests, including the greeting expectations |
| `task test:e2e` | Publishes the application and checks it from an empty working directory |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The process tests check `greet Ada`, `greet "Zoë Lee"`, `greet "   "` and `greet`.
Valid names print one greeting to stdout and exit zero with empty stderr.
A missing or whitespace-only name
prints usage to stderr, leaves stdout empty and exits 2. Each invocation runs
the published DLL using the pinned .NET host, with a fresh profile and no
inherited credentials. It can run without network access after setup and
build. The test gives each invocation five seconds and stops the process
tree on timeout or cancellation. It uses a process group on Linux and a Job
Object on Windows. It allows up to one second to drain output.

The required suites run through VSTest with the xUnit v3 adapter. Unit tests
exclude the `Suite=E2E` trait and the end-to-end suite selects it. An empty test
run or a report with skipped cases fails the Task. See `artifacts/test/` for
unit reports and `artifacts/e2e/` for product reports, including each child's
stdout, stderr and status. Rerun a product failure with `task test:e2e`.

To prove the test detects a regression, change the greeting without changing
the expected process output and run the same check before and after restoring
it. See the [README](../README.md#make-your-first-edit) for the edit workflow.
