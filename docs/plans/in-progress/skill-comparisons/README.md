# Reliable skill comparisons

Make it easy to tell whether a skill edit helps. Then check whether an
agent can find a shared design decision without being told where to look.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-28, `main` at `d403a8f`
- Selected work: P1–P3 (REQ-001 through REQ-003), Astra-managed Sol medium. Deliver to local main after strict review and checks. P4 depends on the rule below.
- Next action: Review P1–P3 and verify local delivery.
- Blocker: None
- Depends on: None
- Current state: P3 passed with and without the skill. No P4 triggered. Combined audit and local delivery remain.
- Resume check: Run the focused checks below against the implementation branch.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:\Users\ncurry\Programming\github.com\nccurry\llms-wt\skill-comparisons/replays | ncurry/skill-comparisons | Sol | In progress — P1 and P2 through review |

Manager owns C:\Users\ncurry\Programming\github.com\nccurry\llms-wt\skill-comparisons/_output for private trial copies and results until verification.

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Honor the selected skill mode (REQ-001) | @nccurry | Implemented — f572aa8 |
| P2 | Compare an edit with its previous version (REQ-002) | @nccurry | Implemented — 251d740 |
| P3 | Test discovery across active plans (REQ-003) | @nccurry | Implemented — discovery trials at 22c9fbd |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## When to add P4

Add P4 only if the same wrong decision recurs in a fresh, valid P3 run.
First rule out blocked reads, ambiguous evidence and setup errors. Keep
only the smallest permanent case that catches the failure and accepts
the correct behavior. Otherwise record the result and finish after P3.
Keep live runs manual. Reuse [existing benchmarks](../../../../bench/README.md).

## Evidence

- **P1, 2026-12-28, Windows, Task 3.54.0.** At f572aa8 a temporary offline
  Codex substitute captured both planning prompts and five debug decisions
  per mode through Task. Removing the target block made the requests identical.
  Defaults matched ac0e34f. Invalid modes exited 2 without a call. The four
  debug controls retained their expected outcomes. For P2, use supplied
  mode twice and hold the runner fixed so only the file contents change.

- **P2, 2026-12-28, Windows, Codex 0.174.0, gpt-6.2-sol medium.** Used the
  [comparison recipe](../../../../bench/README.md#compare-two-versions-of-one-skill)
  on runner f572aa8, then reversed the order. Request dfa22604 stayed fixed.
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

## Log

- 2026-12-28 Created the three-phase plan.
