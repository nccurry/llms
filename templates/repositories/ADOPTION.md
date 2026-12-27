# Adopt one practice in an existing repository

Use the [starter catalog](README.md) for examples you can borrow while keeping
your build system. Start with a specific problem from your own repository.

1. Record the current behavior. Run the existing command on a known good input
   and on a small example of the mistake. Save the exit status, output and any
   artifact that callers rely on.
2. Pick one row below. Use an existing check or tool where you can. When CI
   owns the only way to run a check, expose that check as a local command and
   have CI call it too. Make the new runner available locally and in CI before
   switching the entry point. Keep the old build or test command available.
3. Run the old and new paths on the same inputs. Verify the old behavior you
   rely on, make sure the new check fails for the expected reason, and rerun it
   after restoring the input. Compare the actual CI command with the local one.
4. Record what you proved and why any difference fits your project. Repeat the
   process when another problem warrants it.

## Capability checklist

For each row, record the observed behavior, status, smallest change, proving
command and any exception with its reason. Use **unverified** until you have
evidence, **gap** when you can show a problem, **proven** for the behavior you
tested, or **inapplicable with reason**. Start unreviewed rows at **unverified**.

| Capability | What to look for | Small change and how to prove it |
| --- | --- | --- |
| Setup | Repeating setup changes tracked files. | Make the existing setup repeatable. Run it twice and check Git for changes. |
| Concurrent work | One checkout overwrites another's output or uses too many workers. | Give each checkout its own output and set worker limits. Run the same command in two checkouts at once and inspect both results. |
| Commands | A CI check has no documented local entry point. | Wrap the existing check in one command used locally and in CI. Replay good and bad inputs through both paths. |
| Environment | Cached dependencies hide a missing setup step. | Add the missing prerequisite to setup. Run the existing restore with an empty cache and compare the result. |
| Quality | A format check silently rewrites files. | Separate formatting from verification. Check a badly formatted file and verify that its contents stay intact. |
| Test confidence | A required suite can pass with zero tests. | Require test discovery. Run the suite with no tests and with one failing test, then restore both. |
| Product | Tests exercise source while users run a built artifact. | Launch the delivered artifact in isolation. Verify the expected output and show the check rejects a known bad result. |
| Performance | Measurements omit the workload or environment. | Record one repeatable measurement with its command, inputs and environment. Repeat it under the same conditions. |
| Guidance | The first-edit instructions reference a retired command. | Fix the guide and follow it from a fresh checkout through the first successful check. |

Keep your native commands where contributors or other tools already use them.
For example, a Rust project can keep `cargo build` and use Task for a shared
validation entry point. Keep native Windows or macOS packaging checks when the
delivered build depends on those platforms. Keep a stricter existing formatting
rule when it already protects the code. A docs-only repository can mark the
packaged-product check **inapplicable with reason** when it ships no executable
or package.

## Worked example

A disposable repository built `out/release.txt` with
`pwsh -NoProfile -File ./build.ps1`. Its CI entry script, `ci.ps1`, ran an
existing check of `release-channel.txt`. A typo, `porview`, passed the local
build and failed when the CI script ran.

The change added `task check` as a local entry point to the existing validator
and made `ci.ps1` call that task. The build and validator scripts stayed the same.
The pilot ran on Windows x64 with Task 3.55.0 and exercised the CI script
locally.

| Input after the change | Existing build command | Local `task check` | CI entry `pwsh -NoProfile -File ./ci.ps1` |
| --- | --- | --- | --- |
| `stable` | Passed | Passed | Passed |
| `porview` | Passed | Rejected the typo | Rejected the typo |
| `stable` restored | Passed | Passed | Passed |

The validator reported that it expected `stable` or `preview` and got `porview`.
The build's exit status, output streams and artifact bytes matched the
pre-change runs. Record **Commands** as **proven** for this check. Leave the
other capabilities at **unverified** until you evaluate them.

## Example of output ownership

Suppose two Rust checkouts build into the same absolute Cargo target
directory. Remove that override to use Cargo's workspace-relative output
defaults. Keep using the same Cargo home for dependency downloads. Save any
test or benchmark reports needed for review outside the disposable build
directory. The [Rust starter guide](rust/docs/worktrees.md) shows how its
Task commands lay out these files.

Run the usual build and tests concurrently in two linked checkouts. Record
the resolved output and cache paths and verify that each checkout has its
own build output and reports. After the jobs finish, clear the generated
build output in one checkout and rebuild it. Check that the sibling's output,
local user files, and shared dependencies are still usable. If a task owns
output outside its checkout, record the resolved path and owner before
building so it can be accounted for at cleanup.
