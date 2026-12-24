# Repository starter implementation plan

## Selected Delivery

Deliver all five phases in this repository. [Requirements](SRD.md) define the command surface and [fixtures](FIXTURES.md) supply repeatable checks. The first pilot settles copy and environment issues before four implementations depend on them.

## Phase Details

### P1: Prove the copy and development loop with Go

Requires the clean host prerequisites in the SRD. Covers REQ-001 through REQ-006, REQ-008, REQ-009 and native REQ-011 through REQ-013.

1. Extend the existing template catalog and create the Go sample with dotfiles, rename instructions and inert agent files. Record the host's current discovery behavior.
2. Implement the two bootstraps and ordered Task operations. Pin compatible tools and run a second setup before adding further helpers.
3. Add the native checks, documentation, script examples, real process tests and benchmark. Add worktree guidance, doctor diagnostics and worker controls. Run the native parts of FIX-012 through FIX-014. Use the missing SDK case to verify recovery instructions and the sample defect to prove the regression check. Keep sample commands runnable after renaming.

Run FIX-001 through FIX-005, FIX-007, FIX-008 and FIX-010. Verify a broken lock and empty suite each fail under `task check` before accepting the clean run. If copy steps are fragile, simplify filenames and instructions before considering automation.

### P2: Run the Go checks in the devcontainer and CI

Requires the P1 working copy and provider capabilities in the SRD. Covers REQ-007, REQ-009 and the container and CI portions of REQ-011 and REQ-013.

1. Build the devcontainer from an empty cache. Verify setup and artifact ownership as a non-root user.
2. Add the minimal GitHub validation workflow, native Windows checks and optional GitLab include. Review privileges and validate syntax before running provider checks in an authorized disposable project.
3. Run FIX-009, the linked devcontainer case in FIX-012 and the CI settings check in FIX-014. Compare command lists, failing test identity and retained reports. Verify a cache miss cannot skip a required operation.

If hosted checks are unavailable, retain local results and name the missing provider evidence. Remove any cache optimization that changes correctness.

### P3: Apply the contract to Rust and C#

Requires P1 and the P2 environment design. The two copies can proceed independently. Covers REQ-001 through REQ-009 and REQ-011 through REQ-013.

1. Build a single Rust crate and a small C# solution using the [stack choices](SADD.md). Match the Go console contract.
2. Exercise Rust doctests separately and verify C# test discovery under the selected SDK and runner. Launch the published C# output without project files.
3. Run FIX-001 through FIX-005, FIX-007 through FIX-010 and FIX-012 through FIX-014 for each copy. Compare the common task lists. Keep tool-specific options local.

If a test runner fails discovery, return to the supported native runner and rerun the same positive and negative checks.

### P4: Exercise a packaged Godot C# game

Requires the C# project and runner choices from P3. Covers REQ-001 through REQ-009 and REQ-011 through REQ-013.

1. Prove a clean import, C# compilation and Linux export before adding game logic. Record the matching editor, SDK and templates.
2. Add one scene, one deterministic action and pure simulation tests. Keep a user-visible counter and a machine-readable smoke result. Run the simulation benchmark without launching the editor.
3. Run FIX-001 through FIX-004, FIX-006 through FIX-010 and FIX-012 through FIX-014. Check that concurrent game instances use separate settings and saves. Verify the Linux export runs away from the source tree and the Windows headless project runs with an isolated profile.

If export fails, preserve the diagnostic and revisit version compatibility. An editor-only result leaves the Linux export check open.

### P5: Qualify all copies and pilot incremental adoption

Requires all four copies. Covers REQ-001 through REQ-013 on the combined result.

1. Check out the integrated revision and repeat the applicable fixtures per copy. Verify the catalog includes hidden files and executable modes. Inspect agent discovery, host checks, tracked outputs and public identifiers.
2. Publish the capability checklist with examples of justified differences. Run FIX-011 on a disposable legacy project and record before and after commands, output and scope. Leave external repositories unchanged.
3. Follow the copy and first-edit instructions without relying on the source catalog. Compare the README and activated agent instructions with the actual Task commands, including the E2E boundary in FIX-010. Confirm a common change can be checked against all copies without requiring a shared installation.

If a variant regresses, isolate its change and repeat its checks and the shared contract comparison. Preserve prior working commands during adoption.

## Shared Acceptance Ownership

@nccurry accepts each copy independently. For each phase record the tested commit, stack, platform, commands, fixture IDs, outcome and short evidence location here. Keep failures and their successful reruns together. Store raw logs outside the packet.

| Environment | Required proof |
| --- | --- |
| Native Linux x64 and Windows x64 | Copy, setup, checks, relevant product case, failure controls, measurement, first edit and native FIX-012 through FIX-014 for each stack |
| Linux x64 devcontainer and GitHub | Linked devcontainer check, explicit CI limits, cold setup, required CI checks, injected failure and retained diagnostics for each stack |
| GitLab example | Expanded configuration and task mapping per stack. No live runner claim. |
| Integrated catalog | Host checks, isolation, cross-copy command comparison and one incremental adoption exercise |
