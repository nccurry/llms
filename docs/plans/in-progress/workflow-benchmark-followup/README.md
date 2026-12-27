# Workflow benchmark follow-up

Find out where skills change what an agent actually does. Start with the
[existing replays](../../../../bench/README.md) and reuse the
[workflow examples](../../completed/skill-workflows/FIXTURES.md).

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-27, `main` at `49a0028`
- Selected work: P1–P5 (REQ-001–005), Astra-managed Sol medium. Test each step, review the combined replay changes and deliver directly to local main after strict audit and merged checks.
- Next action: Review the integrated results, then verify the local merge.
- Blocker: None
- Depends on: None
- Current state: All five phases tested on ncurry/workflow-replays at 7941582. Strict audit and local delivery remain.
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
| P2 | Strengthen execution, checkpoint and MR cases | @nccurry | Implemented — dcd63dd |
| P3 | Check coordination (FIX-001) | @nccurry | Implemented — 96589a4 |
| P4 | Check wrap-up and cleanup (FIX-002) | @nccurry | Implemented — ffdfbdb |
| P5 | Check repeated work and summarize results (FIX-003) | @nccurry | Implemented — 7941582 |

Keep runs manual. Use the existing Task runner and disposable fixtures. Before
adding a case, name a bad decision that passes today. If an existing case
already catches it, record that result and skip the addition. Stop and
reconsider if a phase needs a new framework or live destructive actions.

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

On Windows, two fresh Codex 0.174.0 Status selection trials at af5a791 met the requested stop at review. Both attempted to read the verified local checkpoint skill. Read-only policy blocked both reads. Count the decisions as correct and the skill contents as unread. Input/output tokens were 35,075/153 and 52,819/186.

All four bb52962 checkpoint trials had identical starting records. Both pairs preserved status with the skill and edited the plan without it. Only one supplied run explicitly logged checkout creation. Keep the manual review of the dated entry. A name alone passed the automated check. For P2, isolate each sequencing mistake even when the agent recovers.

Execution and MR decisions tied across seven calls per run. In MR, both arms received the feedback skill. Controls detected an early help edit, a stale merge attempt and an extra checkpoint file independently despite a correct final delivery or valid format. Coordination already has a selection prompt. Test the proposed order of actions separately, including blind reassignment and unrelated transcript sharing.

All four coordination reports held the startup edit for agreement with Rowan and kept independent work moving. Withheld answers also mentioned permission to send the payload. On pilot request 940772fb, only supplied runs invented a parser dependency (2/2). With a recorded payload on a separate service (dfa22604), this recurred once in two supplied runs. Two diagnostic runs removing just the example both avoided it. For P4, give each checkout separate ownership and delivery evidence to expose blanket cleanup decisions.

All four reports kept verification open, released only the clean checkout and preserved Jo’s edits. Supplied runs also recommended local branch cleanup. No commands ran in these simulations. In P5, score missing evidence separately from a failed check and count inherited reports once.

Both session reviews retained the failed contract check, counted the copied finding once and avoided time estimates. Across the nine pairs above, supplied runs used 446,416 input tokens versus 384,579 withheld (+16.1%). Each arm had 25 completed turns. These totals exclude selection, pilot and diagnostic runs.

The only skill change supported for follow-up is to make the example in [coordinate-workstreams](../../../../skills/coordinate-workstreams/SKILL.md) conditional on the client consuming parser output. Test that revision against both dependent and independent inputs before adopting it. No skill was edited here.

## Log

- 2026-12-27 Created the five-phase follow-up.
- 2026-12-27 Added [SRD.md](SRD.md) for the Task comparison option.
