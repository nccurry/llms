# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

- Status: Planned
- Owner: @nccurry
- Last updated: 2026-12-24, `origin/main` at `8877c88`
- Next action: Build the Go pilot in `templates/repositories/go/` and copy it to an isolated checkout for FIX-001.
- Blocker: None
- Depends on: None
- Current state: Repository review and design are recorded. Implementation and qualification remain open.
- Resume check: `git ls-files templates` should show the existing agent templates. Check for new starter work before creating files.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Planned |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Planned |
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
