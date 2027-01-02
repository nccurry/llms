# Testing

| Command | Runs |
| --- | --- |
| `task test` | Blood unit tests in every package |
| `task test:e2e` | Builds the executable and tests it from a separate working directory |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The end-to-end tests check `greet Ada`, `greet "Zoë Lee"`, `greet "   "`,
`greet`, an unknown command and an extra argument. Valid names print one
greeting to stdout and exit zero with empty stderr. The other cases print usage
to stderr, leave stdout empty and exit 2. A name made only of other Unicode
spaces, such as U+3000, counts as blank too. Each run uses an isolated working
directory and can run without network access once built. Each executable
invocation has a five-second deadline and up to one additional second to capture
remaining output. At the deadline, the test stops the program and its child
processes using a process group on Linux and a Job Object on Windows.

Each required suite must run at least one test, and a skipped test fails it. A
test marked `@target` for another system is the exception. `task test` prints
why a test or the compiler failed and saves Blood's JSON report under
`artifacts/test/`. Put unit tests beside the code, in a file such as
`greeting/greeting_tests.blood`.

Blood skips a test whose code is unchanged since it last passed, and the report
counts it as cached. Set `BLOOD_NO_VERDICT_CACHE=1` to run every test again. To
run only some tests, use `task blood -- test -k Unicode`.

`task build` compiles one program, and some errors only appear in a build. When
you add another program, add a build line for it to that task.

For an end-to-end failure, inspect the separate streams and status in
`artifacts/e2e/`, then rerun `task test:e2e`. To prove the test detects a
regression, change the greeting without changing the expected end-to-end output
and run the same check before and after restoring it. See the
[README](../README.md#make-your-first-edit) for the first-edit workflow.
