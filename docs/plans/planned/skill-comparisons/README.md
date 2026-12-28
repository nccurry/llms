# Reliable skill comparisons

Make it easy to tell whether a skill edit helps. Then check whether an
agent can find a shared design decision without being told where to look.

## Current Work

- Status: Planned
- Owner: @nccurry
- Last updated: 2026-12-28, `main` at `77784f3`
- Next action: Reproduce the ignored `SKILL=withheld` option in planning and debugging with `task --verbose --dry`.
- Blocker: None
- Depends on: None
- Current state: Planning and debugging currently run the same command for both modes. Implementation has not started.
- Resume check: `task --verbose --dry bench:planning:run SKILL=withheld` currently omits the mode.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Honor the selected skill mode (REQ-001) | @nccurry | Planned |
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
