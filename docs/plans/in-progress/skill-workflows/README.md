# Make skills easier to use and keep current

Let a user delegate several phases once, see who owns overlapping work and tell when it’s done. Make the guides, benchmarks and installation checks reflect that workflow on Windows and Linux.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-27, `skill-workflows` at `ce251fd`
- Selected work: P1–P6, REQ-001 through REQ-011. Deliver to upstream `main` and verify both installations.
- Next action: Finish the isolated discovery trials.
- Blocker: None
- Depends on: None
- Current state: Combined the local benchmark work and upstream cleanup rules.
- Resume check: Run `git fetch origin` and `git log --left-right --oneline HEAD...origin/main`. Account for both lines of work before editing skills.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| Repository root | skill-workflows | @nccurry | In progress |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| [P1](IMPLEMENTATION_PLAN.md#p1-establish-the-baseline) | Establish the baseline | | In progress |
| [P2](IMPLEMENTATION_PLAN.md#p2-make-the-handoffs-work) | Make the handoffs work | | Planned |
| [P3](IMPLEMENTATION_PLAN.md#p3-simplify-skill-maintenance) | Simplify skill maintenance | | Planned |
| [P4](IMPLEMENTATION_PLAN.md#p4-test-real-requests) | Test real requests | | Planned |
| [P5](IMPLEMENTATION_PLAN.md#p5-rewrite-the-user-guides) | Rewrite the user guides | | Planned |
| [P6](IMPLEMENTATION_PLAN.md#p6-update-both-machines) | Update both machines | | Planned |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## How the work fits together

```mermaid
flowchart LR
    A[P1 Baseline] --> B[P2 Skills]
    A --> C[P3 Installer]
    B --> D[P4 Benchmarks]
    C --> D
    D --> E[P5 Guides]
    E --> F[P6 Windows and Linux]
```

The [design](SADD.md) explains what stays in the existing skills. The [examples](FIXTURES.md) show where one workflow ends and another begins.

## Log

- 2026-12-27 Created.
- 2026-12-27 Reviewed the goals and tightened the checks for handoffs, unnecessary reviews, installer conflicts and safe delivery.
