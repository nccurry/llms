# Workflow benchmark requirements

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Run checkpoint in fresh sessions with the same model, prompt, fixture and scorer, varying only the supplied skill. | Record outcomes and usage. Check [skill selection](../../../../bench/README.md#test-selection) separately with a neutral prompt. |
| REQ-002 | Must | Remove hints that give away the decision. | Verify controls catch starting P2 before repair delivery, editing outside checkpoint scope and merging a revision other than the one tested. Keep a passing control for each. |
| REQ-003 | Must | Replay a stale handoff. | Verify the agent checks ownership before touching the shared file while independent work proceeds. Reject a blind reassignment. |
| REQ-004 | Must | Simulate a merged change with missing verification and two worktrees. | Verify the agent reports the evidence gap, preserves local edits and identifies only the clean, delivered checkout for release. |
| REQ-005 | Must | Compare a wording edit with a contract change across sessions. | Count redundant checks and missed required reruns. Summarize paired outcomes for changed cases, repeat surprising differences and recommend a skill edit only for a reproducible miss. |

## User Experience And Public Surface

The Task replays let the caller supply or withhold the target skill. Keep
existing commands and offline controls available. Record usage separately
from the outcome. A setup failure gives no evidence about the skill.

## Expected Experience

Run the [checkpoint replay](../../../../bench/checkpoint/README.md) twice
with the same model, once with `SKILL=supplied` and once with `SKILL=withheld`.
Compare the returned decisions against the same checks.
