# Skill benchmarking requirements

## Purpose

A developer can change a skill, run Task, and inspect evidence about whether the change improved task completion or introduced a regression. A top-level agent can use the same commands and explain the results.

## Scope

Deliver a local Codex CLI benchmark for `plc-checkpoint/cleanup-handoff` and `plc-checkpoint/report-only`. Reuse the existing case builders, checkers, and rubrics. Measure task success, factual accuracy, and protection of local work. Report elapsed time and token use when available as secondary measures. Claude support, public benchmark runs, live CI gates, and real GitHub or GitLab tests are outside this delivery.

## Current System And Prerequisites

The repository at `1fb5057` has 34 cases across five skills. [Task](../../../../Taskfile.yml) exercises fixture and checker code through `skills:test`. [The checkpoint workflow](../../../../tests/skill-evals/plc-checkpoint/README.md#run-a-case) describes manual agent launches. Its existing [cleanup tests](../../../../tests/test_plc_checkpoint_fixtures.py) provide a correct end state and several negative controls. The strict report-only checker has previously accepted a write at the fixture root.

| Capability | Owner | Availability check |
| --- | --- | --- |
| Repo-local Task and Python plus Git | Benchmark operator | Run the existing bootstrap and a focused fixture test from the checkout. |
| Authenticated Codex CLI with a selected model | Benchmark operator | Run a minimal noninteractive request with the intended profile. Record CLI version and model. |
| Local execution boundary with a read-only grading path | Implementer | Run the P1 probes on the supported host. Keep scored trials pending until the boundary passes. |

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Task lists supported cases, runs one trial, compares two skill versions, and renders a saved report. Listing and reporting require no model call. Existing offline tests remain available. | Run all four targets through the Taskfile from the repo and run listing and reporting from an unrelated working directory. Verify model-free targets by running without model access. |
| REQ-002 | Must | Every trial starts with an independent fixture. Executor writes are confined to that fixture and any required private runtime scratch. The executor sees the fixture, private scratch, declared read-only inputs, and required runtime files. Its tools cannot read unrelated workspaces or host credentials or reach live project and tracker integrations. The grader has read-only access to its evidence. | Verify required writes in a sibling worktree and bare remote, refused writes to a safe sentinel outside the boundary, blocked writes to trusted inputs, blocked reads of safe sentinels representing unrelated workspaces and credentials, and absence of live host integrations. |
| REQ-003 | Must | A comparison freezes one case, checker, rubric, execution configuration, and judge configuration. Only the declared skill files may differ. Record the resolved inputs, including local candidate edits, and evidence of which skill the executor loaded. | Run with two deliberately distinguishable skill versions and check that each trial uses its expected copy. Exercise a conflicting installed copy and confirm it cannot substitute for either. Treat unverified loading as a limit on attribution. |
| REQ-004 | Must | Checks use independent before/after evidence and trusted expectations. A verified violation stays a task failure regardless of the judge verdict. | Run the existing cleanup controls and a report-only mutation at the fixture root. The correct outcomes pass and the mutations fail. Altered trial-local expectation files cannot change the results. |
| REQ-005 | Must | A separate agent applies the case rubric and returns a verdict and evidence reference for each criterion. The judge receives anonymous trial evidence without explicit variant labels. | Grade the [passing and false-report bundles](FIXTURES.md). Verify the expected criterion verdicts, including hard failures and an insufficient-evidence control. Check invalid judge output separately. |
| REQ-006 | Must | Saved evidence is sufficient to inspect or regrade a trial after cleanup. The runner removes temporary fixtures and ends owned processes on success, handled failure, or interruption. | Reopen a finished result and reconstruct its grade. Inject a runner failure and an interruption and confirm teardown and the remaining evidence. |
| REQ-007 | Must | Comparison reports count attempts and report results by case, version, and criterion. Task failures, infrastructure errors, and grader errors, abstentions, and criteria legitimately marked not applicable remain visible. | Feed a fixed mixed-outcome record to the reporter and verify exact counts, outcome labels, and evidence links. Re-render without model access. |
| REQ-008 | Must | The pilot demonstrates the full workflow on both cases and shows that the comparison can distinguish a known behavioral difference. Conclusions about skill improvement name the cases, configuration, attempts, and limitations. | Run both cases through Task on both frozen versions. Replay a known-good and a known-regressed outcome through the grading and comparison path and show the failing criterion and evidence. Treat small runs as diagnostic. |

## User Experience And Public Surface

| Entry point | User experience |
| --- | --- |
| `task skills:eval:list` | List the cases available to the live runner. |
| `task skills:eval CASE=plc-checkpoint/cleanup-handoff` | Run one trial using the current skill files and print the verdicts and evidence path. |
| `task skills:eval:compare CASE=plc-checkpoint/cleanup-handoff BASE=main CANDIDATE=worktree RUNS=3` | Run three trials per version and show the differences with links to individual results. |
| `task skills:eval:report RUN=<run-id>` | Rebuild a readable summary from saved results. |

## Public Contracts

Resolve paths relative to the Taskfile, including when invoked with `task -t /absolute/path/to/llms/Taskfile.yml` from another directory. A Git ref resolves to a commit at launch. `worktree` captures the selected skill files as they exist at launch. Reject invalid case IDs, refs, or repetition counts before invoking an agent. Print a clear error if an execution prerequisite is unavailable. Bound each trial with a recorded wall-clock timeout. Record when the CLI cannot enforce the case's turn cap. For a single trial, exit successfully on a pass and use distinct nonzero outcomes for task failure and an unscored trial. A comparison exits successfully when all requested trials have scored outcomes, even when one version fares worse. An incomplete comparison still writes a report and exits nonzero. Renderable saved reports exit successfully even when they describe failure. Document exit behavior and use generated evidence paths beneath the ignored `.tools/skill-evals/runs/` directory.

## Risks And Assumptions

| Risk | Owner | Check or response |
| --- | --- | --- |
| Personal skills or shared references contaminate the comparison | Implementer | Verify effective skill loading with distinguishable versions and a conflicting installed skill. Record the complete comparison scope. |
| Authentication or sandbox constraints prevent a representative local run | Implementer and benchmark operator | Qualify the bounded trial early. If the local CLI cannot enforce the boundary, revisit the sandbox backend before scoring. |
| Rubric or judge noise makes a difference look meaningful | Benchmark owner | Keep judge inputs fixed, check known outcomes, inspect disagreements, and report raw counts and limits. |
