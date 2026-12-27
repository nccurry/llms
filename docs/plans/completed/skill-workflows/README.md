# Make skills easier to use and keep current

Let a user delegate several phases once, see who owns overlapping work and tell when it’s done. Make the guides, benchmarks and installation checks reflect that workflow on Windows and Linux.

## Current Work

Historical record as of 2b9fa73; the code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2026-12-27, `main` at `2b9fa73`
- Selected work: P1–P6, REQ-001 through REQ-011. Deliver to upstream `main` and verify both installations.
- Next action: None
- Blocker: None
- Depends on: None
- Current state: Published on main. Both systems match the same skill tree and pins.
- Resume check: None

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| Repository root | main | @nccurry | Delivered |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| [P1](IMPLEMENTATION_PLAN.md#p1-establish-the-baseline) | Establish the baseline | | Verified — history and both baselines reconciled at `2b9fa73`. |
| [P2](IMPLEMENTATION_PLAN.md#p2-make-the-handoffs-work) | Make the handoffs work | | Verified — 66 skills validated and handoffs checked at `2b9fa73`. |
| [P3](IMPLEMENTATION_PLAN.md#p3-simplify-skill-maintenance) | Simplify skill maintenance | | Verified — previews matched installs on both systems at `2b9fa73`. |
| [P4](IMPLEMENTATION_PLAN.md#p4-test-real-requests) | Test real requests | | Verified — controls and replay evidence reviewed at `2b9fa73`. |
| [P5](IMPLEMENTATION_PLAN.md#p5-rewrite-the-user-guides) | Rewrite the user guides | | Verified — walkthrough and links checked at `2b9fa73`. |
| [P6](IMPLEMENTATION_PLAN.md#p6-update-both-machines) | Update both machines | | Verified — eight targets and two Codex clients checked at `2b9fa73`. |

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
- 2026-12-27 Published `2b9fa73`, fast-forwarded both checkouts and verified all managed skills. Removed the merged working branch.
