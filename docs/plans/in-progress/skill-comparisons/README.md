# Reliable skill comparisons

Make it easy to tell whether a skill edit helps. Then check whether an
agent can find a shared design decision without being told where to look.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-28, `main` at `d403a8f`
- Selected work: P1–P3 (REQ-001 through REQ-003), Astra-managed Sol medium. Deliver to local main after strict review and checks. P4 depends on the rule below.
- Next action: Run the previous and current coordination examples from one disposable copy.
- Blocker: None
- Depends on: None
- Current state: P1 checked on the worker branch. Combined audit and local delivery remain.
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
| P2 | Compare an edit with its previous version (REQ-002) | @nccurry | In progress |
| P3 | Test discovery across active plans (REQ-003) | @nccurry | Planned |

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

## Log

- 2026-12-28 Created the three-phase plan.
