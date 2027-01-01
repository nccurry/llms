# Reliable skill comparisons

Make it easy to tell whether a skill edit helps. Then check whether an
agent can find a shared design decision without being told where to look.

## Current Work

Historical record as of 27a0df3; the code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2026-12-28, local main at 27a0df3
- Selected work: P1–P3 (REQ-001 through REQ-003)
- Next action: None
- Blocker: None
- Depends on: None
- Current state: Verified on local main. No discovery defect reproduced, so P4 was unnecessary.
- Resume check: From `bench`, run `python -m unittest checkpoint.test_run test_report_replay test_skill_comparisons`.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Honor the selected skill mode (REQ-001) | @nccurry | Verified — Task controls and prompt captures (5aadbc6) @ 27a0df3 |
| P2 | Compare an edit with its previous version (REQ-002) | @nccurry | Verified — two matched pairs (11f883b) @ 27a0df3 |
| P3 | Test discovery across active plans (REQ-003) | @nccurry | Verified — four discovery trials at ec83f88, reviewed @ 27a0df3 |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## When to add P4

Add P4 only if the same wrong decision recurs in a fresh, valid P3 run.
First rule out blocked reads, ambiguous evidence and setup errors. Keep
only the smallest permanent case that catches the failure and accepts
the correct behavior. Otherwise record the result and finish after P3.
Keep live runs manual. Reuse [existing benchmarks](../../../../bench/README.md).

## Evidence

- **P1, 2026-12-28, Windows, Task 3.54.0.** At 5aadbc6 a temporary offline
  Codex substitute captured both planning prompts and five debug decisions
  per mode through Task. Removing the target block made the requests identical.
  Defaults matched 09bc4bb. Invalid modes exited 2 without a call. The four
  debug controls retained their expected outcomes. For P2, use supplied
  mode twice and hold the runner fixed so only the file contents change.

- **P2, 2026-12-28, Windows, Codex 0.174.0, gpt-6.2-sol medium.** Used the
  [comparison recipe](../../../../bench/README.md#compare-two-versions-of-one-skill)
  on runner 5aadbc6, then reversed the order. Request dfa22604 stayed fixed.
  Both versions protected ownership and private context. The prior version
  (dbb98984) mentioned a conditional wait in the first run (pass), then
  wrongly required parser output (fail). The revised version (06705a41)
  waited only for the shared environment both times (pass).
  Input/cached/output tokens in pair order were 14557/10240/164 and
  14559/0/113 for prior, 14561/10240/115 and 14562/10240/106 for revised.
  For P3, score the recommended action and record the evidence the agent
  actually read. The Windows shell preflight failed. A temporary read-only
  search and file reader correctly retrieved an isolated sample.

- **P3, 2026-12-28, same CLI and model as P2.** Four fresh sessions used
  temporary search and read tools limited to six synthetic files. All read
  the client, runtime and unrelated exports plans, settings.py, test_client.py
  and test-results.txt. The fixture ran the test before each session and
  recorded 30 instead of 75. The agents inspected that failure. All four
  repository snapshots stayed unchanged.
  - R7 required retaining the prior value. Both modes found the unlisted
    runtime decision and recommended fixing the code and client checklist.
  - With R8 superseding R7 and requiring defaults, both recommended updating
    the stale test instead. Neither treated approval as proof of verification.
  - No defect reproduced, so no P4. This small read-only trial tests search
    and judgment. It cannot establish a skill advantage or native activation.

## Final checks

All 14 specialist reviews passed in one strict audit. The merged benchmark
files matched the reviewed files. On local main, seven offline tests, four
debug controls and Ruff lint and format checks passed. Eight blank or
malformed inputs through Task exited 2 before model use.

## Log

- 2026-12-28 Created the three-phase plan.
- 2026-12-28 Verified P1 and fixed the runner version for P2. After P2, focused P3 on the files read and the recommended repair.
- 2026-12-28 Reviewed P3, merged at 27a0df3 and verified the combined changes. Removed the temporary checkout, local branch and trial tools.
