# Task-driven skill benchmarking

Give developers and agents a repeatable way to tell whether a skill change improves how an LLM carries out real tasks. Use the existing Git cases, check observable outcomes with scripts, and have a separate agent judge decisions and reporting against the same evidence.

## Current Work

- Status: Planned
- Owner: @nccurry
- Last updated: 2026-11-30, verified on `origin/main` at `2d29dd6`.
- Next action: Prove Codex CLI isolation and skill loading with a disposable fixture before running scored trials.
- Blocker: None
- Depends on: Bootstrapped Task and Python, Git, and a working Codex CLI model session.
- Current state: The planning packet is published on `main`. All three implementation phases are planned. Existing fixtures and checkers can be reused.
- Resume check: Read the requirements and run the P1 probes against the selected CLI and host.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| [P1](IMPLEMENTATION_PLAN.md#p1-prove-isolation-and-case-checks) | Prove isolation and case checks | | Planned |
| [P2](IMPLEMENTATION_PLAN.md#p2-run-and-grade-one-trial) | Run and grade one trial | | Planned |
| [P3](IMPLEMENTATION_PLAN.md#p3-compare-skill-versions) | Compare skill versions | | Planned |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Log

- 2026-11-30 Created from the reviewed Task-driven benchmark proposal and the existing skill eval cases.
- 2026-11-30 Published the planning packet on `main` at `2d29dd6`. The original plan used `llms` at `1fb5057`.
