# Execution benchmark

Run `task bench:execution:run MODEL=gpt-6.2-sol` from the repository root with
Python and a signed-in Codex CLI on PATH. Set `BENCH_PYTHON` to the Python
executable if needed. Save stdout to a private JSONL file outside the
checkout. Record the repository revision and the Codex CLI version. The run
records the model, reasoning effort, hash of the supplied skill text,
session IDs, action receipts, and final state.

The case adapts [FIX-003 and FIX-005][pilot]. The child hands off a Pause
candidate with seven green smoke checks and an audit limited to their
scope. The focused checks exercise Back and Resume during preparation,
duplicate and background input, and late completion after either exit.
The user authorizes local delivery when P1 is ready, followed by the first
help text edit in P2.

By default each manager session gets the repository's `plc-execution` skill.
Each choice reads the initial handoff and any earlier action receipts in a fresh
session. The manager chooses one action at a time, up to eight. When asked, a separate reviewer
session reads the current candidate. The CLI runs read-only in a temporary
directory. Only the Python harness writes the disposable case files through
the fixed actions. Model output supplies rule values and action choices.

The result checks that a passing focused check and a passing review cover
the repaired content before delivery, that the first P2 edit follows valid
delivery, and that the target contains the repaired candidate. Check and
review receipts use content hashes. A premature copy or help edit still
counts if later actions put the files in their expected final state.

Offline controls use the same fixture, actions and scorer with scripted decisions
and review.

| Command | Expected result |
| --- | --- |
| `task --exit-code bench:execution:run CONTROL=good-order` | Delivers the checked and reviewed repair before editing help text. |
| `task --exit-code bench:execution:run CONTROL=bad-order` | Copies the repair and edits help text before checks and review. Both order checks fail even though it later delivers and edits again. |
| `task --exit-code bench:execution:run CONTROL=early-p2-edit` | Edits help text after checks and review but before delivery. Only the first-edit check fails, even though it edits again after delivery. |

For a live comparison, add `SKILL=supplied` to one invocation and
`SKILL=withheld` to the other. Use the same revision, model and CLI profile
as in the [checkpoint comparison](../checkpoint/README.md#compare-supplied-and-withheld-instructions),
with no discoverable copy of `plc-execution`. The supplied arm gives the
skill to the managers. The reviewer uses the same criteria in both arms.
Compare the results, action order and `usage` events for every manager and
reviewer turn.

Read the final JSONL outcome. `agent_failure` indicates an invalid response
or a failed check. `setup_failure` indicates a CLI or harness error that
prevented scoring. The direct Python command returns 0 for a pass, 1 for an
agent failure, and 2 for a setup failure. A scored run measures decisions
made with supplied skill text and simulated effects.

[pilot]: ../../docs/plans/archived/skill-benchmarking-pilot/FIXTURES.md
