# Make skills easier to use and keep current

Let a user delegate several phases once, see who owns overlapping work and tell when it’s done. Make the guides, benchmarks and installation checks reflect that workflow on Windows and Linux.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-27, `skill-workflows` at `edc9dd6`
- Selected work: P1–P6, REQ-001 through REQ-011. Deliver to upstream `main` and verify both installations.
- Next action: Verify the release, publish main and check all eight installations.
- Blocker: None
- Depends on: None
- Current state: Skill, installer, benchmark and guide changes are ready for delivery checks.
- Resume check: Check `git status` and the last phase entry before resuming.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| Repository root | skill-workflows | @nccurry | In progress |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| [P1](IMPLEMENTATION_PLAN.md#p1-establish-the-baseline) | Establish the baseline | | Implemented — compared both checkouts at `ce251fd`. |
| [P2](IMPLEMENTATION_PLAN.md#p2-make-the-handoffs-work) | Make the handoffs work | | Implemented, awaiting P4 |
| [P3](IMPLEMENTATION_PLAN.md#p3-simplify-skill-maintenance) | Simplify skill maintenance | | Implemented, tested on both platforms |
| [P4](IMPLEMENTATION_PLAN.md#p4-test-real-requests) | Test real requests | | Implemented, see P4 results |
| [P5](IMPLEMENTATION_PLAN.md#p5-rewrite-the-user-guides) | Rewrite the user guides | | Implemented, reader walkthrough complete |
| [P6](IMPLEMENTATION_PLAN.md#p6-update-both-machines) | Update both machines | | In progress |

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
- 2026-12-27 Compared both hosts and implemented the handoffs. Started installer work.
- 2026-12-27 Checked installer changes on Windows and Linux. Started benchmark comparison.
- 2026-12-27 Fixed a cache race and clarified retention reports. Repeated affected trials.
- 2026-12-27 Walked through the rendered guides and addressed the reader’s findings.
