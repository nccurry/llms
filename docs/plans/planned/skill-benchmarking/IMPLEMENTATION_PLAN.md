# Skill benchmarking implementation plan

## Selected Delivery

Deliver the Task commands, controlled Codex runner, two live cases, grader, and saved comparison report to `llms` main through the repository's normal review route. Keep the live benchmark opt-in and record acceptance separately from code delivery.

## Phase Details

### P1: Prove isolation and case checks

1. Confirm the selected CLI, authenticated model session, and write boundary. Prove the executor can perform the required fixture operations and cannot access live integration tools, read unrelated workspaces or host credentials, or write outside its allowed roots. Verify a read-only judge can access the intended evidence.
2. Freeze the pilot case bundle and prove two distinct skill copies can be selected and observed despite an installed copy. Keep the shared skill dependencies explicit.
3. Update the pilot checker to take trusted baseline and expectation paths. Add a report-only fixture-wide state check and the previously missed fixture-root write as a negative control.

Exit with the P1 probes and focused deterministic fixture checks passing. Keep scored trials pending if qualification fails. Covers REQ-002, REQ-003, and REQ-004.

### P2: Run and grade one trial

1. Add Task listing and single-trial entry points. Keep the existing cases in place, make the pilot checkers explicit, and use one small runner behind Task.
2. Build the fixture, launch the CLI, capture evidence, and grade with the checker and read-only judge. Calibrate the judge on a complete, human-labeled passing cleanup bundle and its false-report counterpart. Check the unsupported-evidence and hard-failure cases. Record the verdicts and verify evidence survives teardown, including a deliberate run error and interruption.

Exit with an inspectable live result for each pilot case. Covers REQ-001, REQ-005, and REQ-006.

### P3: Compare skill versions

1. Add comparison and rendering from saved results. Check frozen input parity, exact counts, and separate reporting of run errors in the summary.
2. Replay the [passing and false-report bundles](FIXTURES.md) to prove the grading and comparison path can surface the expected difference. Then run both pilot cases live against the chosen versions. Review the raw artifacts for disagreements, classifier errors, unsupported claims, and regressions in protected behavior.
3. Document the Task commands, prerequisites, report fields, and limits. Verify the selected acceptance checks on the delivered revision and record what the comparison supports.

Exit with an independently inspectable comparison. Report the direction of any observed change and its limits. Broader improvement is a conclusion to establish with representative evidence. Covers REQ-001, REQ-007, and REQ-008.
