# Skill benchmarking

The pilot tried blind comparisons of skill versions on small synthetic tasks.
The cases did not represent large features with many merge requests and a
shared PLC. The repository now relies on lint, unit tests and its existing
CI checks.

## Current Work

- Status: Archived — won't do. The owner retired synthetic skill evaluations.
- Owner: @nccurry
- Last updated: 2026-12-02
- Next action: None
- Blocker: None
- Depends on: None
- Current state: The experimental eval fixtures, checkers, and recipe were removed. The existing lint, unit tests, and CI entry points remain.
- Resume check: None

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Log

- 2026-11-30 Created and published the original benchmarking plan.
- 2026-12-02 Ran the checkpoint and code comparison pilots. The code case produced identical patches and did not justify a skill change.
- 2026-12-02 Decision: Retire synthetic skill evaluations and keep the existing lint, unit test and CI checks.
