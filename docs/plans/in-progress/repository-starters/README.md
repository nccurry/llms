# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-24, `main` at `fe35d4f`
- Selected work: P3 at 870de95. Sol owns Rust and C# separately for REQ-001 through REQ-009 and REQ-011 through REQ-013. The parent owns FIX-001 through FIX-005, FIX-007 through FIX-010 and FIX-012 through FIX-014 on the combined copies. Integrate locally on ncurry/starters-p3 for review before delivery to main.
- Next action: Qualify both new copies against the Go command contract.
- Blocker: None
- Depends on: None
- Current state: P1 and P2 are verified on main at `fe35d4f`. Native, container and GitHub checks passed, including deliberate failures. GitLab CI Lint passed the expanded configuration and rejected a missing include.
- Resume check: `git ls-files templates` should show the agent templates and the Go starter. Compare the Go catalog with the pilot evidence in IMPLEMENTATION_PLAN.md.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/p3 | ncurry/starters-p3 from 870de95 | @nccurry | In progress — integration for main |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/rust | ncurry/starter-rust from 072c083 | Sol | In progress — Rust for main via integration |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/csharp | ncurry/starter-csharp from 072c083 | Sol | In progress — C# for main via integration |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/review-p3 | Detached at 59f2944 | @nccurry | In progress — combined review for main via integration |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Verified — `fe35d4f`, [native checks](IMPLEMENTATION_PLAN.md#native-evidence) and [final review](IMPLEMENTATION_PLAN.md#final-review) |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Verified — `fe35d4f`, [container, GitHub and GitLab checks](IMPLEMENTATION_PLAN.md#provider-evidence) |
| P3 | Apply the contract to Rust and C# | @nccurry | In progress |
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
- 2026-12-24 Delivered P1 and P2 in `fe35d4f`. The merged tree matched the tested candidate. Host PowerShell analysis and the strict packet check passed.
