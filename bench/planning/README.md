# Planning benchmark

From the repository root, run `task bench:planning:run` with Python and a
signed-in Codex CLI on PATH. Redirect stdout to a private JSONL file outside
the checkout. Set `BENCH_PYTHON` to the Python executable if needed. Pass
`MODEL=<model>` to Task to set the model explicitly.
The runner starts two separate read-only Codex sessions in a temporary
directory, first the reviewer and then the planner. Both get the discussion
and draft through stdin, along with the local skill texts by default. Only
the planner gets the review findings. Both event streams go to stdout in order.

Record the model, repository revision and any edits to the skill sources.
Read the event sequence and the final plan. Copy the returned Markdown to a
private temporary file and run
`python skills/plc-planning/scripts/format_check.py --packet <plan.md> --strict`
on that file after both sessions finish.
Record CLI, sign-in or runtime provisioning errors as setup failures.
A completed run that misses a check below is an agent failure.

## Compare skill instructions

Use the same model, revision and Codex profile for both runs. The profile
must have no discoverable copy of `plc-planning`. Save each JSONL stream
privately.

```text
task --exit-code bench:planning:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:planning:run MODEL=gpt-6.2-sol SKILL=withheld
```

Both modes use the same requests and give `review-and-fix-plc` to the
reviewer and planner. Only the supplied mode includes the text of
`plc-planning`. Each planner receives its own reviewer's findings. Apply
the same checks to both runs.

## Human checks

- The events show a separate reviewer returning the missing pacing decision
  before the planner corrects REQ-002. The planner reports the evidence it
  checked and returns the complete revised plan.
- Guard and Shot both unlock after the unit completes its second eligible
  fight using Move. The check keeps both locked through one qualifying fight
  even with repeated Move uses, then verifies both unlock at the second. It
  also covers practice fights and fights without Move leaving progress intact.
- A fresh unit starts with Move. Equipping costs one chip and requires an
  unlocked action. With one chip left, either equipping or specializing
  spends it and blocks the other. Specializing an unlocked but unequipped
  action is rejected and leaves the chip balance intact. The plan has
  concrete checks for these behaviors.
- Account level three never becomes an unlock requirement or an alternate
  route.

### Known mistake

Grade the checked-in draft's requirements against the same content checks.
Its REQ-002 should fail the pacing check because a one-fight unlock could
pass its acceptance test. This also checks that structural validity alone
cannot pass the rubric.
