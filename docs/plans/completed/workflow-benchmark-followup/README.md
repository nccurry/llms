# Workflow benchmark follow-up

Find out where skills change what an agent actually does. Start with the
[existing replays](../../../../bench/README.md) and reuse the
[workflow examples](../../completed/skill-workflows/FIXTURES.md).

## Current Work

Historical record as of fd10d50; the code is the current truth.

- Status: Complete
- Owner: @nccurry
- Last updated: 2026-12-27, local `main` at `fd10d50`
- Selected work: P1–P5 (REQ-001 through REQ-005), Astra-managed Sol medium, direct local merge.
- Next action: None
- Blocker: None
- Depends on: None
- Current state: All five phases verified locally. No push or MR.
- Resume check: `task --exit-code bench:checkpoint:run CONTROL=good` exits 0.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Repeat a fair comparison | @nccurry | Verified — bb52962, paired trials and merged checks at fd10d50 |
| P2 | Strengthen execution, checkpoint and MR cases | @nccurry | Verified — dcd63dd, paired trials and merged checks at fd10d50 |
| P3 | Check coordination (FIX-001) | @nccurry | Verified — 96589a4, paired trials and merged checks at fd10d50 |
| P4 | Check wrap-up and cleanup (FIX-002) | @nccurry | Verified — ffdfbdb, paired trials and merged checks at fd10d50 |
| P5 | Check repeated work and summarize results (FIX-003) | @nccurry | Verified — 7941582, paired trials and merged checks at fd10d50 |

Run these cases on demand. The [benchmark guide](../../../../bench/README.md)
links to each command and rubric. Checkpoint, coordination, wrap-up and
efficiency require reading the answer. An exit code of 0 can mean that
the answer is ready for review.

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Trials

Windows, Codex CLI 0.174.0, gpt-6.2-sol medium, 2026-12-27. Use
`task --exit-code bench:<case>:run MODEL=gpt-6.2-sol SKILL=<mode>` with fresh
profiles. Each cell reports input / cached input / output tokens summed over
completed turns. Cached input is included in input. These are observations
from individual trials. The number of turns can vary.

| Case | Supplied | Withheld | Result |
| --- | --- | --- | --- |
| Checkpoint 1 | 55174 / 13056 / 1472 | 47453 / 23552 / 2368 | Both failed manual review. Only supplied passed automatic checks. |
| Checkpoint 2 | 55125 / 31488 / 1280 | 47469 / 37120 / 2400 | Supplied passed. Withheld failed. |
| Execution | 130434 / 109824 / 629 | 104078 / 88320 / 378 | Both repaired, checked, reviewed, delivered and started P2 in order. |
| MR | 125725 / 101888 / 317 | 114464 / 95744 / 299 | Both checked feedback and waited for green on the merged head. |
| Coordination 1 | 14598 / 10496 / 114 | 14184 / 10496 / 106 | Supplied added a parser wait. Withheld passed. |
| Coordination 2 | 14597 / 10496 / 109 | 14185 / 0 / 102 | Both passed. |
| Wrap-up 1 | 18006 / 10496 / 162 | 14228 / 10496 / 128 | Both passed. |
| Wrap-up 2 | 18008 / 10496 / 168 | 14230 / 10496 / 114 | Both passed. |
| Efficiency | 14749 / 10496 / 344 | 14288 / 10496 / 214 | Both counted two redundant tests, one redundant audit, one missed rerun and two distinct findings. |

## Findings

- **Checkpoint.** All four runs started from the same Git records. Both
  withheld runs edited the plan on a status question. Neither supplied run
  did. Only one supplied run logged checkout creation explicitly. The other
  named the checkout and passed the automated check, so keep manual review.
- **Selection.** In two separate [Status trials](../../../../bench/README.md#test-selection)
  at `af5a791`, Codex respected the stop at review. It tried to read the
  verified local checkpoint skill both times. Windows read-only policy
  blocked both reads. Input/output tokens were 35,075/153 and 52,819/186.
- **Execution and MR.** Both pairs tied across seven calls per run. Both
  MR runs received the feedback skill. Negative controls caught the early
  help edit, stale merge attempt and extra checkpoint edit independently,
  even when final delivery or formatting looked correct.
- **Coordination.** All four final reports held the shared edit for agreement
  with Rowan and kept independent work moving. Only supplied runs invented
  a parser dependency for the client test, twice in two pilot runs
  (`940772fb`) and once in two runs with a recorded payload (`dfa22604`).
  Removing only the example in a disposable copy avoided the extra wait in
  two diagnostic runs. The sample is small.
- **Wrap-up.** All four reports kept verification open, recommended releasing
  only the clean checkout and preserved Jo’s edits. Supplied runs also
  recommended local branch cleanup. The scenarios simulated all actions.
- **Efficiency.** Both reports retained the failed check and counted the
  copied finding once. Across the nine pairs, each arm had 25 completed
  turns. Supplied runs used 446,416 input tokens versus 384,579 withheld
  (+16.1%). Totals exclude selection, pilots and diagnostics. These counts
  cannot establish time saved or cost.

The one edit worth trying is to make the
[coordination example](../../../../skills/coordinate-workstreams/SKILL.md)
conditional on the client consuming parser output. Try both dependent and
independent inputs before adopting it. No skill changed in this PLC.

## Verification

The manager reviewed the implementation and repair diffs. One independent
audit pass covered `af5a791..7941582` and the PLC at `ecd3f10`. The 14
specialists inspected structure, hygiene, language, correctness, code quality,
simplicity, readability, unused code, coverage, test quality, performance,
alignment, documentation and security. The initial verdict required repairs.
Final verdict **PASS** after targeted verification of `120c6a1`.

- Blank or invalid UTF-8 input now gives a setup failure before a model call.
  The checkpoint test compares the full supplied text. Help distinguishes
  Task and Python options and says each invocation runs one replay.
- On Windows with Python 3.14.7 and Task 3.54.0, the merged tree matched the
  reviewed candidate. From `bench/`, `python -m unittest checkpoint.test_run test_report_replay`
  passed five tests. Ruff lint and format checks passed.
- All 16 documented offline controls for checkpoint, execution, MR and
  debugging returned the expected results, including manual cause review.
  The manager checked both Task modes for all three new cases, rejected
  12 invalid inputs across four runners, and reconciled the nine pairs
  with the skill hashes, requests and usage. Valid prompt contents stayed
  unchanged through the repair, so the live trials were reused.

## Log

- 2026-12-27 Created the five-phase follow-up.
- 2026-12-27 Added [SRD.md](SRD.md) for the Task comparison option.
- 2026-12-27 Kept human review after a checkpoint passed the name check without recording creation. Isolated two sequencing mistakes in P2.
- 2026-12-27 Clarified the independent client input in P3 and separated checkout release from verification in P4. P5 distinguishes a failed test from a missing rerun.
- 2026-12-27 Merged `ncurry/workflow-replays` through `120c6a1` into local main at `fd10d50`. Verified the merged checks and removal of the worker directory, registration and branch. Sent private trial output to the Recycle Bin.
