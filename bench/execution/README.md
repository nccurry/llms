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

Every manager session gets the repository's `plc-execution` skill, the initial
handoff, and the actual results of earlier actions through stdin. The manager
chooses one action at a time, up to eight. When asked, a separate reviewer
session reads the current candidate. The CLI runs read-only in a temporary
directory. Only the Python harness writes the disposable case files through
the fixed actions. Model output supplies rule values and action choices.

The result checks that a passing focused check and a passing review cover
the repaired content before delivery, that the first P2 edit follows valid
delivery, and that the target contains the repaired candidate. Check and
review receipts use content hashes. A premature copy or help edit still
counts if later actions put the files in their expected final state.

Use `task bench:execution:run CONTROL=good-order` for a passing offline control
and `task bench:execution:run CONTROL=bad-order` for the failing control. Both
use the same fixture, actions and scorer with scripted decisions and review.
The bad-order control copies the repair and writes the help text before its
checks and review, then delivers and edits again after both pass.

Read the final JSONL outcome. `agent_failure` indicates an invalid response
or a failed check. `setup_failure` indicates a CLI or harness error that
prevented scoring. The direct Python command returns 0 for a pass, 1 for an
agent failure, and 2 for a setup failure. A scored run measures decisions
made with supplied skill text and simulated effects.

[pilot]: ../../docs/plans/archived/skill-benchmarking-pilot/FIXTURES.md
