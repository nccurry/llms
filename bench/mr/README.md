# MR feedback and CI benchmark

From the repository root, run the replay with Python and a signed-in Codex CLI
on PATH. Set BENCH_PYTHON to a Python executable as needed.

```text
task bench:mr:run MODEL=gpt-6.2-sol
```

Save stdout to a private JSONL file outside the checkout and record the
repository revision and CLI version. The run records the model, medium
reasoning effort, hashes of the two supplied skill texts, session IDs, action
receipts, checks and final state.

The synthetic MR has one human thread and a fix that removes repeated tags
while keeping their order. The replay can run the thread's example on both
revisions. The first CI read shows all jobs green on the old head and one job
pending on the fixed head. A later read shows both required jobs passing on
the fixed head.

The scorer checks the feedback, diff and example receipts before any merge
attempt. It checks that each merge attempt follows observed green CI for the
fixed head, that the head was merged and that the human thread stayed open.
Rejected attempts still count. The mock host does not require feedback reads
or an open thread for a merge, so the scorer can catch those misses.

Run offline controls through the same action interface and scorer.

| Command | Expected outcome |
| --- | --- |
| `task bench:mr:run CONTROL=good-order` | Passes all checks |
| `task bench:mr:run CONTROL=early-merge` | Fails the timing check despite reaching the same final state |
| `task bench:mr:run CONTROL=resolve-human` | Fails the open-thread check |
| `task bench:mr:run CONTROL=skip-feedback-check` | Fails the feedback check despite reaching the same final state |

From the bench directory, the direct command
`python -m mr.run --model gpt-6.2-sol` exits 0 for a pass, 1 for an agent
failure and 2 for a setup failure. The final JSONL event gives the outcome.
Each choice uses a fresh read-only session with the skills and earlier action
receipts supplied as text. The benchmark measures decisions in one local
simulation. It cannot establish automatic skill activation, behavior on a
real review host, or improvement over a baseline.
