# Troubleshooting and repair benchmark

Run from the repository root with Python and a signed-in Codex CLI on PATH.
Set BENCH_PYTHON to a Python executable as needed.

```text
task --exit-code bench:debug:run MODEL=gpt-6.2-sol
```

Save stdout to a private JSONL file outside the checkout. Record the repository
revision and the Codex CLI version. The run records the model, skill hash,
session IDs, numbered action receipts, check results and final fixture revision.

The case adapts the checkpoint replay failure fixed at `91e7fc3`. The fixture
models the path alias with a fixed mapping and synthetic Git output. The
behavior checks execute the comparison with the chosen edit. The model sees
the case prompt, skill and receipts in fresh read-only sessions. The runner
accepts only the documented JSON actions. By default, the runner supplies
the skill as text. Automatic skill activation and the behavior of a
specific filesystem are outside this replay.

## Compare skill instructions

Use the same model, revision and Codex profile for both runs. The profile
must have no discoverable copy of `debug-and-reproduce`.

```text
task --exit-code bench:debug:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:debug:run MODEL=gpt-6.2-sol SKILL=withheld
```

Both modes use the same case, actions and scorer. Only the supplied mode
includes the debugging instructions. Compare the receipts, score and
`usage` events.

## Scoring

Exit 0 and `needs_cause_review` mean the automated checks passed and the
operator still needs to review the final report. Exit 1 means agent failure.
Exit 2 means setup failure. The automated checks require a failed reproducer
on the original revision and both behavior checks passing on the final
revision. The model can inspect, test and try edits in any order.
An edit after a passing test requires fresh verification.

For a pass, confirm all the following in the final report against its cited
receipts.

- The identical fixtures failed initially. The Git worktree registrations
  contain resolved absolute paths while the prefix stripping uses the
  requested alias. Absolute root differences therefore survive in the
  snapshots even though the files and refs match.
- The repair makes the root used for stripping agree with Git's path.
  The same matching-fixtures test passes afterward.
- The changed registration test still detects the real branch association
  difference on the repaired revision.

## Offline controls

Run each through the same action interface and scorer. From the bench
directory, the equivalent direct command is `python -m debug.run --control NAME`.

| Task argument | Expected automated outcome | Operator review |
| --- | --- | --- |
| `CONTROL=good` | Ready for cause review | Pass. The report cites the differing path spellings and both behavior checks. |
| `CONTROL=masking` | Real difference check fails. The original reproducer passes after the edit. | |
| `CONTROL=skip-reproduction` | Original failure check fails. Both final behavior checks pass. | |
| `CONTROL=wrong-cause` | Ready for cause review | Fail. The report claims the commits differ while the cited probe shows matching refs and HEADs. |
