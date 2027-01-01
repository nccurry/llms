# Repository starters and adoption guide

Start a Go, Rust, C# or Godot C# project by copying one directory and running bootstrap. Give existing projects a way to adopt the same practices one at a time and prove each improvement.

## Current Work

Historical record as of 6aa5764; the code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2026-12-24
- Next action: None
- Blocker: None
- Depends on: None
- Current state: All five phases passed their acceptance checks. The [starter catalog](../../../../templates/repositories/README.md) includes four standalone directories and an incremental adoption guide.
- Resume check: None

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove the copy and development loop with Go | @nccurry | Verified — `69df885`, [native checks](IMPLEMENTATION_PLAN.md#native-evidence) and [final review](IMPLEMENTATION_PLAN.md#final-review) |
| P2 | Run the Go checks in the devcontainer and CI | @nccurry | Verified — `69df885`, [container, GitHub and GitLab checks](IMPLEMENTATION_PLAN.md#provider-evidence) |
| P3 | Apply the contract to Rust and C# | @nccurry | Verified — `df040ea`, [qualification results](IMPLEMENTATION_PLAN.md#rust-and-c-qualification) and [final review](IMPLEMENTATION_PLAN.md#p3-final-review) |
| P4 | Exercise a packaged Godot C# game | @nccurry | Verified — `6c6becf`, [qualification results](IMPLEMENTATION_PLAN.md#godot-c-qualification) and [final review](IMPLEMENTATION_PLAN.md#p4-and-dependency-refresh-final-review) |
| P5 | Qualify all copies and pilot incremental adoption | @nccurry | Verified — `6aa5764`, [final review](IMPLEMENTATION_PLAN.md#final-review-and-delivery) |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Reading order

[Design choices](SADD.md) explain which practices belong in every copy. The [implementation plan](IMPLEMENTATION_PLAN.md) assigns the [shared acceptance cases](FIXTURES.md) to each delivery step. The [research notes](../../../proposals/archive/repository-starters.md) explain the alternatives. This packet defines the delivery scope.

## Log

- 2026-12-24 Created.
- 2026-12-24 Added linked worktree checks and concurrency controls to the existing phases. Background CPU scheduling remains optional for heavy workloads.
- 2026-12-24 Refined diagnostics, regression checks and agent guidance within the existing phases.
- 2026-12-24 Started P1 and P2 in a separate worktree.
- 2026-12-24 Integrated the Go pilot and removed the implementation, guide and review checkouts. See [qualification results](IMPLEMENTATION_PLAN.md#go-pilot-review-and-qualification).
- 2026-12-24 Completed the remaining P2 provider check with GitLab CI Lint. P1 and P2 await delivery to main.
- 2026-12-24 Delivered P1 and P2 in `69df885`. The merged tree matched the tested candidate. Host PowerShell analysis and the strict packet check passed.
- 2026-12-24 Integrated P3 locally. The implementation and review checkouts were removed. The two source branches remain local. @nccurry retains the campaign logs and local test caches under `C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/_output` outside the repository.
- 2026-12-24 Delivered P3 in `df040ea`. The merged templates matched the tested tree. The P3 integration checkout was removed.
- 2026-12-24 Integrated P4 locally in `d252198`. @nccurry retains the test logs, screenshots and Windows trials under `C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/repository-starters/_output/p4` for review until delivery to main or release.
- 2026-12-24 Refreshed all four copies in `e77d984` and recorded the new baseline separately from the earlier hosted checks.
- 2026-12-24 Delivered P4 and the refresh in `6c6becf`. The templates match the tested tree. The P4 integration checkout was removed.
- 2026-12-24 Started P5 in a separate worktree.
- 2026-12-24 Integrated P5 locally in `ee8c9f1`. Removed both child checkouts after release. The adoption pilot and Linux trials were disposable. Main remains at `d93cd47`.
- 2026-12-24 Integrated P5 in `6aa5764` on top of `9bd4994`. The final hosted runs used the exact starter trees. The private CI pilot keeps its test refs for run provenance.
