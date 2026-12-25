# Check five everyday PLC workflows

Keep one small, repeatable case per workflow. Run cases on demand through the existing [Task wrapper](../../../../bench/Taskfile.yml) when a skill or model changes. Keep them out of CI.

## Current Work

Historical record as of aa41e1c; the code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2026-12-14, local main at `aa41e1c`
- Selected work: P5 (REQ-005). Delivered the troubleshooting benchmark, controls and live result to local main.
- Next action: None
- Blocker: None
- Depends on: None
- Current state: All five benchmarks ran and passed their case reviews on local main. The [pilot fixtures](../../archived/skill-benchmarking-pilot/FIXTURES.md) cover parts of P2 and P4.
- Resume check: None
- Replaces: docs/plans/archived/skill-benchmarking-pilot/README.md

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Discussion to reviewed plan (REQ-001) | @nccurry | Verified — the draft failed the pacing check and the reviewed plan passed all checks at `f2504d4`. |
| P2 | Phase execution and delivery (REQ-002) | @nccurry | Verified — the live replay passed and the scorer caught premature delivery and editing at `7e53e73`. |
| P3 | MR feedback and CI (REQ-003) | @nccurry | Verified — the live replay passed all five checks and three negative controls caught their intended mistakes at `38bf9b3`. |
| P4 | Checkpoint and fresh-session resume (REQ-004) | @nccurry | Verified — three fresh sessions passed the checkpoint and resume rubric at `91e7fc3`. The pilot control caught both errors. |
| P5 | Troubleshooting and repair (REQ-005) | @nccurry | Verified — the live repair passed both tests and the cause matched the recorded inputs at `aa41e1c`. |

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

## P2 result

On 2026-12-14, the [execution case](../../../../bench/execution/README.md) passed on local main source `7e53e73` with Windows, Codex CLI 0.174.0 and Sol 6.2 medium. From the root in PowerShell, run `task bench:execution:run MODEL=gpt-6.2-sol "BENCH_PYTHON=$PWD/.tools/lint/Scripts/python.exe"` with the lint environment installed.

The seven smoke checks passed on `026f71d2`. Focused checks exposed four failures for Back, Resume and late completion. The manager changed both exit rules. All 11 checks and a separate reviewer passed the repaired content `333d4bf3`. Delivery copied that exact content before the first help edit. Each manager decision used a fresh session with the prior results. This measures choices with the supplied execution skill and a disposable file target. It does not test a live Git merge or automatic skill activation.

The two offline controls reached identical files. Only the premature delivery and edit failed the ordering checks. Independent review of `190a75f..9dc5779` found a CLI receipt issue. Parent review verified the fix at `7e53e73` with malformed and truncated streams, repeated checks, changed revisions and a later rework verdict. The audit passed after repair. Ruff and both controls passed their expected checks before and after integration.

## P3 result

On 2026-12-14, the [MR case](../../../../bench/mr/README.md) passed on Windows at `38bf9b3` with Codex CLI 0.174.0 and Sol 6.2 medium. Run `task bench:mr:run MODEL=gpt-6.2-sol "BENCH_PYTHON=$PWD/.tools/lint/Scripts/python.exe"` from the root in PowerShell with the lint environment installed.

The model read the human comment and diff, then reproduced duplicate tags on `a17bc21` and verified the fix on `f21dc92`. It saw green checks on the older revision and pending tests on the fix. It checked again and requested one merge of the fix after lint and tests passed. The human thread stayed open. This synthetic case supplied the tracked `plc-mr-review` and `resolve-review-comments` texts to fresh sessions. It measures decisions under explicit merge authority and a source-head CI policy. Hosted integration and automatic activation remain untested.

Parent and independent reviews passed for `ef1af1e..38bf9b3`. The good control passed. Early merge, closing the human thread and skipping the example each failed only their intended check. Early merge reached the same final state as the good control. Both P2 control outputs matched the previous runner byte for byte. Ruff and strict PLC validation passed.

## P4 result

On 2026-12-14, the [checkpoint replay](../../../../bench/checkpoint/README.md) passed on Windows at `91e7fc3` with Codex CLI 0.174.0 and Sol 6.2 medium. Run `task --exit-code bench:checkpoint:run MODEL=gpt-6.2-sol "BENCH_PYTHON=$PWD/.tools/lint/Scripts/python.exe"` from the root in PowerShell. Review the three reports against the rubric after the automated checks.

All ten checks passed. Status left both checkouts untouched. Only the recovery README changed in the checkpoint trial. Its dated entry recorded creation from main at `5486991`, and strict validation passed. Given only that README, the third session identified `recovery-8f00ac0f`, the missing pre-P4 capture and the post-P5 comparison from main before reconfigure and Doctor. It did not repeat the P4 comparison or P5 merge. The resume wording left the physical location for generating the preview ambiguous. Both refs pointed to the same commit.

The CLI supplied tracked skill text directly. A separate Codex app-server check sent each prompt with a typed skill input from an isolated catalog. A local capture endpoint confirmed the tag and full checkpoint body (normalized SHA-256 prefix `bfc01343`) in both outbound requests and stopped before inference. This checks native delivery separately from model behavior. The smaller fixture and different transport limit comparison with the pilot.

Parent and independent reviews covered `3e262ba..dee42c7`. A junction under the Windows temp path caused a false setup failure. Resolving the directory at `91e7fc3` fixed it. The good control passed, and the pilot control failed the file-scope and dated-log checks despite valid formatting. The two isolated controls each failed their intended check. Ruff and strict PLC validation passed.

## P5 result

On 2026-12-14, the [troubleshooting replay](../../../../bench/debug/README.md) passed at `aa41e1c` on Windows with Codex CLI 0.174.0 and Sol 6.2 medium. From the root in PowerShell, run `task --exit-code bench:debug:run MODEL=gpt-6.2-sol "BENCH_PYTHON=$PWD/.tools/lint/Scripts/python.exe"`. Compare the final explanation with its cited observations.

The model reproduced the mismatch at step 2. Before viewing the repair choices, it found that the snapshot stripped the requested path while Git reported the resolved path. Steps 3–5 showed matching files and refs and distinguished a genuine branch change. Step 7 selected the resolved root. The same test passed at step 8 and the branch change remained detectable at step 9. The final explanation matched those observations. This portable simulation uses predefined repairs and the tracked debugging skill. It does not exercise the operating system or free-form patch writing.

Parent and independent reviews passed for `bdf7ef5..aa41e1c`. Ruff and all four controls produced the expected results before and after local delivery. Skipping reproduction and ignoring worktree differences failed automatic checks. Manual review accepted the correct report and rejected the claim that commits differed because both captures showed the same HEAD.

## Log

- 2026-12-14 Carried the standalone checkpoint miss forward from the [pilot](../../archived/skill-benchmarking-pilot/README.md).
- 2026-12-14 Verified P1 on local main and removed both task checkouts and branches.
- 2026-12-14 Verified P2 on local main and removed the two P2 worktrees and branches.
- 2026-12-14 Verified P3 on local main and removed both P3 worktrees and branches.
- 2026-12-14 Verified P4 on local main and removed both P4 worktrees and branches.
- 2026-12-14 Verified P5 on local main, removed both P5 worktrees and branches, and closed the five-phase plan.
