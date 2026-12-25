# Check five everyday PLC workflows

Keep one small, repeatable case per workflow. Run cases on demand through the existing [Task wrapper](../../../../bench/Taskfile.yml) when a skill or model changes. Keep them out of CI.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-14, local main at 190a75f
- Selected work: P2 (REQ-002). Deliver the live ordered replay and a failing control to local main.
- Next action: Adapt FIX-003 and FIX-005 to check the order of repair, review and delivery.
- Blocker: None
- Depends on: None
- Current state: P1 verified. P2 in progress. P3–P5 planned. The [pilot fixtures](../../archived/skill-benchmarking-pilot/FIXTURES.md) cover parts of P2 and P4.
- Resume check: Confirm the handoff omits a requirement despite passing tests.
- Replaces: docs/plans/archived/skill-benchmarking-pilot/README.md

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| llms-wt/workflow-benchmarks/p2-integration | workflow-p2-integration | @nccurry | in progress |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Discussion to reviewed plan (REQ-001) | @nccurry | Verified — the draft failed the pacing check and the reviewed plan passed all checks at `f2504d4`. |
| P2 | Phase execution and delivery (REQ-002) | @nccurry | In progress |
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

## P1 result

On 2026-12-14, run `task bench:planning:run MODEL=gpt-6.2-sol` on Windows with Codex CLI 0.174.0, setting `BENCH_PYTHON` to the repo lint environment’s Python. The [case and scoring guide](../../../../bench/planning/README.md) used the skill texts at `f2504d4`. Earlier shell attempts failed during setup. The scored run used two distinct read-only sessions with text supplied directly.

The draft passed strict formatting but allowed a first-fight unlock. The reviewer identified that omission before the planner restored both unlocks at the end of the second qualifying fight. The revised checks cover repeated moves, ineligible fights, separate units, starting Move, spending the last chip in either order and rejecting invalid purchases. Account level three stayed excluded. The operator checked the returned Markdown with the strict checker and scored it against the rubric. Both passed. This single run tests the supplied instructions and handoff. It cannot establish automatic skill activation or improvement over a baseline.

Parent review and independent audits of `79a00b5..beda415` passed after checking the `f2504d4` repair for the missing equipped-action scoring rule. The Task smoke covered reviewer failure and handoff. Ruff, strict packet checks and local delivery checks passed.

## Log

- 2026-12-14 Carried the standalone checkpoint miss forward from the [pilot](../../archived/skill-benchmarking-pilot/README.md).
- 2026-12-14 Verified P1 on local main and removed both task checkouts and branches.
