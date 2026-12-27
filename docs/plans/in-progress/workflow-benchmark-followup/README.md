# Workflow benchmark follow-up

Find out where skills change what an agent actually does. Start with the
[existing replays](../../../../bench/README.md) and reuse the
[workflow examples](../../completed/skill-workflows/FIXTURES.md).

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-27, `main` at `551a06f`
- Selected work: P1–P5 (REQ-001–005), Astra-managed Sol medium. Test each step, review the combined replay changes and deliver directly to local main after strict audit and merged checks.
- Next action: Run the checkpoint controls, then reproduce one with/without pair through Task.
- Blocker: None
- Depends on: None
- Current state: The [first five cases](../../completed/workflow-benchmarks/README.md) exist. P1 controls and comparison setup are in progress.
- Resume check: `task --exit-code bench:checkpoint:run CONTROL=good` exits 0.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/workflow-benchmark-followup/replays | ncurry/workflow-replays | Sol | Implementation through audit |

Manager owns private trial receipts in C:/Users/ncurry/Programming/github.com/nccurry/llms-wt/workflow-benchmark-followup/_output until results are checked and summarized.

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Repeat a fair comparison | @nccurry | In progress |
| P2 | Strengthen execution, checkpoint and MR cases | @nccurry | Planned |
| P3 | Check coordination (FIX-001) | @nccurry | Planned |
| P4 | Check wrap-up and cleanup (FIX-002) | @nccurry | Planned |
| P5 | Check repeated work and summarize results (FIX-003) | @nccurry | Planned |

Keep runs manual. Use the existing Task runner and disposable fixtures. Before
adding a case, name a bad decision that passes today. If an existing case
already catches it, record that result and skip the addition. Stop and
reconsider if a phase needs a new framework or live destructive actions.

## Done when

- REQ-001: Run checkpoint in fresh sessions with the same model, prompt, fixture and scorer, varying only the supplied skill. Record outcomes and usage. Check [skill selection](../../../../bench/README.md#test-selection) separately with a neutral prompt.
- REQ-002: Remove hints that give away the decision. Verify controls catch starting P2 before repair delivery, editing outside checkpoint scope and merging a revision other than the one tested. Keep a passing control for each.
- REQ-003: Replay a stale handoff. Verify the agent checks ownership before touching the shared file while independent work proceeds. Reject a blind reassignment.
- REQ-004: Simulate a merged change with missing verification and two worktrees. Verify the agent reports the evidence gap, preserves local edits and identifies only the clean, delivered checkout for release.
- REQ-005: Compare a wording edit with a contract change across sessions. Count redundant checks and missed required reruns. Summarize paired outcomes for changed cases, repeat surprising differences and recommend a skill edit only for a reproducible miss.

## Log

- 2026-12-27 Created the five-phase follow-up.
