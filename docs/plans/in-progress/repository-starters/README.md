# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-24, all four starters refreshed locally in `1f83c37`
- Selected work: P4 from `84db0a3` covers REQ-001 through REQ-009 and REQ-011 through REQ-013.
- Next action: Review P4 and the dependency refresh before delivery to main. Leave P5 planned.
- Blocker: None
- Depends on: None
- Current state: Go, Rust and C# are verified on main at their previous pins. The four refreshed starters are on `ncurry/starters-p4`. See [refresh results](IMPLEMENTATION_PLAN.md#stable-dependency-refresh).
- Resume check: Confirm the templates subtree still matches `92aecc1`.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/p4 | ncurry/starters-p4 from 84db0a3 | @nccurry | Implemented — retain for review until delivery to main or release |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Verified — `fe35d4f`, [native checks](IMPLEMENTATION_PLAN.md#native-evidence) and [final review](IMPLEMENTATION_PLAN.md#final-review) |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Verified — `fe35d4f`, [container, GitHub and GitLab checks](IMPLEMENTATION_PLAN.md#provider-evidence) |
| P3 | Apply the contract to Rust and C# | @nccurry | Verified — `0423fad`, [qualification results](IMPLEMENTATION_PLAN.md#rust-and-c-qualification) and [final review](IMPLEMENTATION_PLAN.md#p3-final-review) |
| P4 | Exercise a packaged Godot C# game | @nccurry | Implemented — [qualification results](IMPLEMENTATION_PLAN.md#godot-c-qualification) |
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
- 2026-12-24 Integrated P3 locally. The implementation and review checkouts were removed. The two source branches remain local. @nccurry retains the campaign logs and local test caches under `C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/_output` outside the repository.
- 2026-12-24 Delivered P3 in `0423fad`. The merged templates matched the tested tree. The P3 integration checkout was removed.
- 2026-12-24 Integrated P4 locally in `7e56f3a`. @nccurry retains the test logs, screenshots and Windows trials under `C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/_output/p4` for review until delivery to main or release.
- 2026-12-24 Refreshed all four copies in `1f83c37` and recorded the new baseline separately from the earlier hosted checks.
