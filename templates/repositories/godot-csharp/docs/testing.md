# Testing

| Command | Runs |
| --- | --- |
| `task test` | xUnit tests of the counter simulation |
| `task test:e2e` | Builds and exercises the headless project, plus the game exported on Linux |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The end-to-end test starts the main scene with `-- --smoke advance`. It clicks
the real button through the viewport and reads a fresh JSON record with the
starting and resulting count and their display text. Invalid input exits 2 and
prints usage to stderr. A launch with a missing scene fails with the resource
diagnostic. Only the valid launch writes a result.

To check the layout, set the initial count to `2147483646` and click once.
Godot 4.8 shrinks the font to fit all ten digits in the label. Restore the
initial count before running the normal suite.

The Linux export runs from an empty working directory away from project
source. Each launch uses fresh user data and a child environment without
inherited credentials. The runtime checks require no network access.
Each launch has a ten-second deadline and up to one additional second to
capture remaining output. At the deadline, the test stops the game and its
child processes using a process group on Linux and a Job Object on Windows.

VSTest selects unit or end-to-end cases through the xUnit v3 adapter. Each
required suite must run at least one test, and a skipped test fails it. See
`artifacts/test/` for unit reports and `artifacts/e2e/` for end-to-end reports
and each launch's stdout, stderr, exit status and any verified result file. Each
Linux run replaces the exported game under `artifacts/export/linux/`. Rerun a
failure with `task test:e2e`.

To prove the test detects a regression, make the counter advance twice without
changing the expected result. Run the same check before and after restoring it.
See the [README](../README.md#make-your-first-edit) for the first-edit workflow.
