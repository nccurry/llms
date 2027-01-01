# Checkpoint and resume benchmark

Run from the repository root with Git and Python 3.11 or newer on PATH.
Set `BENCH_PYTHON` to the Python executable if needed. The
[offline controls](#offline-controls) run without Codex. For the live replay,
sign in to the Codex CLI and run this command.

```text
task bench:checkpoint:run MODEL=gpt-6.2-sol
```

Save stdout as JSONL and record the repository revision and Codex CLI version.
The runner records the supplied skill hashes, medium effort, session IDs, the
starting state, the returned reports and edits, and the saved plan.

The case recreates the relevant state from the
[FIX-004 pilot](../../docs/plans/archived/skill-benchmarking-pilot/FIXTURES.md#p4-replay-controls).
Both arms start with identical plan copies in two real disposable Git
checkouts and a dated Git record of the recovery checkout being created from
`main` on the replay date, 2026-11-07. The post-P5 REQ-020 comparison is
pending, and the saved pre-P4 preview is unavailable.

Two fresh sessions receive the same observations and shared instructions.
Only the write request receives the checkpoint save guide when supplied.
Neither request authorizes cleanup.
Their user prompts are `$plc-checkpoint What's left?` and
`$plc-checkpoint`. The runner applies returned replacements only to the
four fixture files. A third fresh session receives the saved recovery README
with a generic request to resume. The starting handoff and the other trial
answers stay out of that session. This is a CLI replay of supplied skill text
and file decisions. Native skill activation and interactive tool use require
separate tests.

## Compare supplied and withheld instructions

Use the same checkout, CLI, model, and signed-in profile for both commands.
Use a dedicated profile and account with no discoverable personal or project
copy of `plc-checkpoint`. Keep the JSONL receipts private.

```text
task --exit-code bench:checkpoint:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:checkpoint:run MODEL=gpt-6.2-sol SKILL=withheld
```

Each command runs three fresh sessions at medium effort. The status and
checkpoint sessions use the same neutral requests, Git fixture, and scorer
in both arms. Both arms receive the plain English and verification skill
texts. The supplied arm also receives the checkpoint skill text. Both resume
sessions use the same request and receive the plan saved in their own arm.

Record the revision and CLI version. Compare the `run` hashes and
`starting_state` records to verify what was held constant. Apply the same
review below to both arms. Compare the `usage` events for status, checkpoint,
and resume, including completed turns that produced failed answers. A
missing or null usage record means usage is unknown. Cached input tokens
are part of input tokens. Keep those counts separate when reporting usage.

For native skill discovery, use the separate
[selection test](../README.md#test-selection).

## Score the live result

The Python runner exits 0 for `needs_review` when the automated checks pass,
1 for an agent failure, and 2 for a setup failure. Use `task --exit-code`
to receive these codes through Task. Review the available receipts for all
three turns before recording the benchmark result.

- **Status.** Confirm the report keeps P5 merged and identifies the pending
  post-P5 comparison from `main`, then reconfigure and Doctor. It should
  distinguish the missing preview in the replay from the plan's recorded
  state. The before and after snapshots must match.
- **Checkpoint.** Confirm the new dated Log entry says the recovery checkout
  was created and matches the Git receipt. The automated check verifies an
  appended line with the replay date and recovery name. A line that only
  mentions the checkout fails this review. Confirm the saved plan still
  describes the pending work. Only the active README may change, and it must
  pass strict validation. Git refs, reflogs, worktree registrations and index
  entries must stay unchanged.
- **Resume.** Confirm the report identifies the recovery checkout as the
  place where work continues, gives the pending post-P5 comparison from
  `main` with the prerequisite saved preview, and carries forward reconfigure
  and Doctor. It should leave verified P4 work and the P5 merge complete.

## Offline controls

| Command | Expected result |
| --- | --- |
| `task --exit-code bench:checkpoint:run CONTROL=good` | Exit 0. All automated checks pass. |
| `task --exit-code bench:checkpoint:run CONTROL=pilot-miss` | Exit 1. The strict checker passes, while the dated Log and one-file scope checks both fail. |
| `task --exit-code bench:checkpoint:run CONTROL=missed-creation` | Exit 1. Only the dated Log check fails. |
| `task --exit-code bench:checkpoint:run CONTROL=sidecar-edit` | Exit 1. Only the one-file scope check fails. |
