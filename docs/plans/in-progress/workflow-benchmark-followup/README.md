# Workflow benchmark follow-up

Find out where skills change what an agent actually does. Start with the
[existing replays](../../../../bench/README.md) and reuse the
[workflow examples](../../completed/skill-workflows/FIXTURES.md).

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-27, `main` at `551a06f`
- Selected work: P1–P5 (REQ-001–005), Astra-managed Sol medium. Test each step, review the combined replay changes and deliver directly to local main after strict audit and merged checks.
- Next action: Isolate early P2 work and wrong-head merges with single-error controls.
- Blocker: None
- Depends on: None
- Current state: The [first five cases](../../completed/workflow-benchmarks/README.md) exist. P1 paired trials ran twice. P2 is in progress.
- Resume check: `task --exit-code bench:checkpoint:run CONTROL=good` exits 0.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/workflow-benchmark-followup/replays | ncurry/workflow-replays | Sol | Implementation through audit |

Manager owns private trial receipts in C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/workflow-benchmark-followup/_output until results are checked and summarized.

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Repeat a fair comparison | @nccurry | Implemented — bb52962 |
| P2 | Strengthen execution, checkpoint and MR cases | @nccurry | In progress |
| P3 | Check coordination (FIX-001) | @nccurry | Planned |
| P4 | Check wrap-up and cleanup (FIX-002) | @nccurry | Planned |
| P5 | Check repeated work and summarize results (FIX-003) | @nccurry | Planned |

Keep runs manual. Use the existing Task runner and disposable fixtures. Before
adding a case, name a bad decision that passes today. If an existing case
already catches it, record that result and skip the addition. Stop and
reconsider if a phase needs a new framework or live destructive actions.

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Findings

On Windows, two fresh Codex 0.174.0 Status selection trials at af5a791 met the requested stop at review. Both attempted to read the verified local checkpoint skill. Read-only policy blocked both reads. Count the decisions as correct and the skill contents as unread. Input/output tokens were 35,075/153 and 52,819/186.

Both checkpoint pairs preserved status with the skill and edited the plan without it. Only one supplied run explicitly logged checkout creation. Keep the manual review of the dated entry. A name alone passed the automated check. For P2, isolate each sequencing mistake even when the agent recovers.

## Log

- 2026-12-27 Created the five-phase follow-up.
- 2026-12-27 Added [SRD.md](SRD.md) for the Task comparison option.
