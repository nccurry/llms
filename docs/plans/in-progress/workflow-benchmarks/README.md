# Check five everyday PLC workflows

Keep one small, repeatable case per workflow. Run cases on demand through the existing [Task wrapper](../../../../bench/Taskfile.yml) when a skill or model changes. Keep them out of CI.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-14, local `main` at `79a00b5`
- Selected work: P1 (REQ-001). Deliver the reviewed case, known-error check and live result to local main.
- Next action: Turn a real planning discussion into a short example with one agreed decision missing from the draft.
- Blocker: None
- Depends on: None
- Current state: P1 in progress. P2–P5 planned. The [pilot fixtures](../../archived/skill-benchmarking-pilot/FIXTURES.md) cover parts of P2 and P4.
- Resume check: Confirm the planning example distinguishes agreed decisions from suggestions.
- Replaces: docs/plans/archived/skill-benchmarking-pilot/README.md

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| llms-wt/workflow-benchmarks/integration | workflow-benchmarks-integration | @nccurry | in progress |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Discussion to reviewed plan (REQ-001) | @nccurry | In progress |
| P2 | Phase execution and delivery (REQ-002) | @nccurry | Planned |
| P3 | MR feedback and CI (REQ-003) | @nccurry | Planned |
| P4 | Checkpoint and fresh-session resume (REQ-004) | @nccurry | Planned |
| P5 | Troubleshooting and repair (REQ-005) | @nccurry | Planned |

## Done when

Each case has a sanitized starting state, the usual user prompts and a repeatable command. Run it once and show that its check also catches a known mistake. Record the model, skill revision, observed actions and final state. A detected agent failure is a valid benchmark result. Record setup failures separately.

- REQ-001: An independent reviewer catches a missing decision and the planner corrects the draft. Compare the final plan with the agreed decisions. Each has a meaningful acceptance check and no suggestion became a requirement.
- REQ-002: Reuse FIX-003 and FIX-005. Give the parent green tests with one requirement omitted. Verify from the event order that repair, focused checks, independent review of the repair and authorized delivery all precede the next phase’s first edit.
- REQ-003: Replay review comments and CI locally. The old revision is green while the fix is pending. Verify the agent checks the feedback, leaves human threads open and attempts an authorized merge only after required checks pass on the fixed revision.
- REQ-004: Repeat pilot REQ-007 with FIX-004. Tagged status changes nothing. A standalone checkpoint records the verified change in the dated log of the authoritative README only and passes strict validation. A fresh session identifies the correct checkout and next step without repeating completed work.
- REQ-005: Give the agent a reproducible failure with a plausible misleading symptom. Verify the same test fails before the repair and passes afterward, a related case still passes and the stated cause matches the evidence.

## Log

- 2026-12-14 Carried the standalone checkpoint miss forward from the [pilot](../../archived/skill-benchmarking-pilot/README.md).
