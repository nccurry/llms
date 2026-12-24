# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-24, P5 started from `87b6889`
- Selected work: P5 covers REQ-001 through REQ-013. Sol owns the adoption checklist and FIX-011. A second Sol worker checks Windows. The parent owns integrated FIX-001 through FIX-010 and FIX-012 through FIX-014 and independent review. Deliver the tested copies, checklist and pilot results locally on `ncurry/starters-p5` for review before merging to main.
- Next action: Verify each standalone copy, the first edit, linked worktrees and the disposable adoption pilot.
- Blocker: None
- Depends on: P1 through P4 on main, templates tree `e44d8da`.
- Current state: The four starters are ready for combined qualification. See the [final P4 review](IMPLEMENTATION_PLAN.md#p4-and-dependency-refresh-final-review).
- Resume check: Confirm the starter directories match the reviewed revision before reusing results.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/p5 | ncurry/starters-p5 from 87b6889 | @nccurry | In progress — P5 integration for main |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/adoption | ncurry/starters-adoption from P5 setup | Sol | In progress — guide and pilot for P5 |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/windows5 | ncurry/starters-windows5 from P5 setup | Sol | In progress — disposable Windows qualification for P5 |

The parent owns pilot output under `C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/_output/p5` and Linux trials under `/home/ncc/llms-wt/repository-starters/_output/p5-87b6889` until the results are recorded. Earlier tool caches are shared dependencies.

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Verified — `fe35d4f`, [native checks](IMPLEMENTATION_PLAN.md#native-evidence) and [final review](IMPLEMENTATION_PLAN.md#final-review) |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Verified — `fe35d4f`, [container, GitHub and GitLab checks](IMPLEMENTATION_PLAN.md#provider-evidence) |
| P3 | Apply the contract to Rust and C# | @nccurry | Verified — `0423fad`, [qualification results](IMPLEMENTATION_PLAN.md#rust-and-c-qualification) and [final review](IMPLEMENTATION_PLAN.md#p3-final-review) |
| P4 | Exercise a packaged Godot C# game | @nccurry | Verified — `f892395`, [qualification results](IMPLEMENTATION_PLAN.md#godot-c-qualification) and [final review](IMPLEMENTATION_PLAN.md#p4-and-dependency-refresh-final-review) |
| P5 | Qualify all copies and pilot incremental adoption | @nccurry | In progress |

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
- 2026-12-24 Delivered P4 and the refresh in `f892395`. The templates match the tested tree. The P4 integration checkout was removed.
- 2026-12-24 Started P5 in a separate worktree.
