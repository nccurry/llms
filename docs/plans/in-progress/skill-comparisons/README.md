# Reliable skill comparisons

Make it easy to tell whether a skill edit helps. Then check whether an
agent can find a shared design decision without being told where to look.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-28, `main` at `d403a8f`
- Selected work: P1–P3 (REQ-001 through REQ-003), Astra-managed Sol medium. Deliver to local main after strict review and checks. P4 depends on the rule below.
- Next action: Fix the ignored `SKILL=withheld` option in planning and debugging with `task --verbose --dry`.
- Blocker: None
- Depends on: None
- Current state: Planning and debugging currently run the same command for both modes. P1 is underway.
- Resume check: `task --verbose --dry bench:planning:run SKILL=withheld` currently omits the mode.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:\Users\ncurry\Programming\github.com\nccurry\llms-wt\skill-comparisons/replays | ncurry/skill-comparisons | Sol | In progress — P1 and P2 through review |

Manager owns C:\Users\ncurry\Programming\github.com\nccurry\llms-wt\skill-comparisons/_output for private trial copies and results until verification.

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Honor the selected skill mode (REQ-001) | @nccurry | In progress |
| P2 | Compare an edit with its previous version (REQ-002) | @nccurry | Planned |
| P3 | Test discovery across active plans (REQ-003) | @nccurry | Planned |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## When to add P4

Add P4 only if the same wrong decision recurs in a fresh, valid P3 run.
First rule out blocked reads, ambiguous evidence and setup errors. Keep
only the smallest permanent case that catches the failure and accepts
the correct behavior. Otherwise record the result and finish after P3.
Keep live runs manual. Reuse [existing benchmarks](../../../../bench/README.md).

## Log

- 2026-12-28 Created the three-phase plan.
