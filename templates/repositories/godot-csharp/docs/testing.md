# Testing

| Command | Runs |
| --- | --- |
| `task test` | xUnit tests of the counter simulation |
| `task test:e2e` | Builds and exercises the headless project, plus the game exported on Linux |
| `task check` | Dependency, format, lint, build, unit and docs checks in order |
| `task ci` | Routine checks followed by the end-to-end suite |

The product test starts the main scene with `-- --smoke advance`. It clicks
the real button through the viewport and reads a fresh JSON record with the
starting and resulting count and their display text. Invalid input returns 2
with usage. A launch with a missing scene fails with the resource diagnostic.
Only the valid launch writes a result.

To check the layout, set the initial count to `2147483646` and click once.
Godot 4.8 shrinks the font to fit all ten digits in the label. Restore the
initial count before running the normal suite.

The Linux export runs from an empty working directory away from project
source. Each launch uses fresh user data and a child environment without
inherited credentials. The runtime checks require no network access.
Each launch has a ten-second deadline. The harness stops the process tree on
timeout or cancellation through a Linux process group or Windows Job Object,
with up to one second to drain output.

VSTest selects unit or product cases through the xUnit v3 adapter. Empty and
skipped suites fail. See `artifacts/test/` for unit reports and
`artifacts/e2e/` for product reports and each launch's stdout, stderr, exit
status and any verified result file. Each Linux run replaces the package under `artifacts/export/linux/`.
Rerun a product failure with `task test:e2e`.

To prove the smoke assertion can fail, make the counter advance twice and
run the test. Restore the increment and rerun it. The
[README](../README.md#make-your-first-edit) walks through an intentional
behavior change.
