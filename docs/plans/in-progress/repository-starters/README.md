# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-24, `main` at `f7f6d5a`
- Selected work: P1 and P2 only, REQ-001 through REQ-005, REQ-007 through REQ-009 and REQ-011 through REQ-013 plus the Go bench in REQ-006. Deliver the reviewed Go pilot to main. P3 through P5 remain planned.
- Next action: Check the merged template tree against the reviewed revision and record delivery.
- Blocker: None
- Depends on: None
- Current state: The Go pilot and final review fixes are on `ncurry/starter-pilot` at `2b629e2`. Native, container and GitHub checks passed, including deliberate failures. GitLab CI Lint passed the expanded configuration and rejected a missing include.
- Resume check: `git ls-files templates` should show the agent templates and the Go starter. Compare the Go catalog with the pilot evidence in IMPLEMENTATION_PLAN.md.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| Go pilot integration | ncurry/starter-pilot from f7f6d5a | @nccurry | Implemented — held for review until merged to main or released |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Implemented |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Implemented |
| P3 | Apply the contract to Rust and C# | @nccurry | Planned |
| P4 | Exercise a packaged Godot C# game | @nccurry | Planned |
| P5 | Qualify all copies and pilot incremental adoption | @nccurry | Planned |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Reading order

[Design choices](SADD.md) explain which practices belong in every copy. The [implementation plan](IMPLEMENTATION_PLAN.md) assigns the [shared acceptance cases](FIXTURES.md) to each delivery step. The [research notes](../../../proposals/repository-starters.md) explain the alternatives. This packet defines the delivery scope.

## Log

- 2026-12-24 Created.
- 2026-12-24 Added linked worktree checks and concurrency controls to the existing phases. Background CPU scheduling remains optional for heavy workloads.
- 2026-12-24 Refined diagnostics, regression checks and agent guidance within the existing phases.
- 2026-12-24 Started P1 and P2 in a separate worktree.
- 2026-12-24 Integrated the Go pilot and removed the implementation, guide and review checkouts. See [qualification results](IMPLEMENTATION_PLAN.md#go-pilot-review-and-qualification).
- 2026-12-24 Completed the remaining P2 provider check with GitLab CI Lint. P1 and P2 await delivery to main.
