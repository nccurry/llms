# Close task-owned output

Use this procedure for generated output that belongs to a task, including paths
outside its checkout. Start with the [cleanup check](cleanup-check.md) and the
existing [output record](../../plc-feature-start/references/worktree-layout.md#record-output-outside-the-checkout).
Run the build tool from the workspace it requires. Run `git worktree remove`
from outside the checkout being removed. Keep the workspace available until
the build-tool cleanup is verified or the retained output no longer needs it. Apply the skill's Git delivery checks separately.

## Confirm each path

- Match the output to the recorded workspace, registration, revision, owner
  and original tool settings. Check current configuration, any other consumers
  and whether the data is disposable. A name, old marker or recorded path can
  be a lead. Preserve unique source, notes, and inputs needed offline.
- Compare the exact path, canonical target, mount and directory identity with
  the record. Inspect path components and nested mounts. Inspect links without
  following them into other trees. If an alias, replaced path, unknown content
  or nested repository makes the boundary unclear, keep the path and record
  what would settle it. Inspect the contents with tools that surface access
  errors.
- Coordinate with the owner to stop new jobs or acquire the existing build
  coordination lock. Check active writers, servers, open files, and tool or
  worktree locks. A known idle server dedicated to this workspace may be
  stopped by the tool's normal cleanup with the owner's release. Keep paths
  with active or unknown users and honor holds until their conditions are met.
- Recheck these facts immediately before removal. If checkout, path, mount,
  settings, contents, or consumers changed, make a fresh assessment. Keep the
  coordination in place through cleanup and verification.

A confirmed absent path on the expected filesystem requires no cleanup. If an
expected mount or parent is inaccessible, keep the record pending. If the
workspace is missing or the checkout path was reused, preserve any remaining
Bazel base. Use [host cache maintenance](cache-maintenance.md) to report it.

## Clean and verify

1. With cleanup authorized and ownership proven, use the tool's documented
   cleanup for that exact private output. For a private Bazel base, run from
   the original workspace with the same Bazel binary, effective startup
   options and path settings recorded during the build. Verify the effective
   command still selects the recorded base and cleans synchronously. Review
   rc files, aliases and invocation policy. Use a verified binary or reviewed
   wrapper. Treat commands in old logs as evidence. Run
   `clean --expunge --noasync` when the installed version supports `--noasync`.
   If you cannot establish the base or synchronous behavior, leave the output
   pending. Preserve shared parents, caches and offline inputs.
2. Check the exit status and whether the exact recorded output path is absent.
   Check on the intended filesystem without following the final symlink. A
   broken symlink is still present. Verify the workspace source and known
   sibling outputs remain intact. If a command fails, output remains, or the
   result cannot be checked, record what actually happened and stop cleanup
   for that candidate. Keep the workspace and branch if needed to inspect or
   recover the failure. Resolve access or ownership issues before retrying.
3. Record successful removal, confirmed absence, or the retained path, owner,
   workspace and revision, reason and next check in the existing work record.
   Never recreate already-absent output to clean it again. A repeat run checks
   current state and skips confirmed absences.

An output base and shared install, dependency, or action caches have separate
lifetimes. See the [Bazel output directory layout](https://bazel.build/remote/output-directories)
and [clean options](https://bazel.build/reference/command-line-reference#clean-options).
