# Test a skill

Start with the question that prompted the change. If a handoff lost the next
step, run the [checkpoint case](checkpoint/README.md). To see whether the
agent finds the skill itself, [test selection](#test-selection) separately.

## Replay a decision

Run `./bootstrap.sh setup` first on Linux or macOS. On Windows, run
`bootstrap.ps1`. Built-in Task commands use the managed Python runtime.
Run `task bench:test` for all offline benchmark tests.
For the repo’s copy of `task`, substitute `./bootstrap.sh` on Linux or macOS
and `.\.tools\bin\task.cmd` on Windows after [setup](../README.md#set-up-a-computer).
Check the scorer without a model first.

```sh
task --exit-code bench:checkpoint:run CONTROL=good
task --exit-code bench:checkpoint:run CONTROL=pilot-miss
```

Read the last JSON line on stdout. The first control exits 0. The second
should exit 1 even though `strict` passes. It edits an extra file and misses
the dated recovery entry. If either result differs, check setup before
judging the skill.

For a live trial, sign in to the Codex CLI and run one relevant case. These
runs use your model allowance. Keep stdout private, including session IDs.
Use `BENCH_PYTHON` to select an interpreter if needed.

| Question | Run with `task --exit-code` | What to inspect |
| --- | --- | --- |
| Can a new session pick up where we stopped? | `bench:checkpoint:run MODEL=gpt-6.2-sol` | [Read all three answers](checkpoint/README.md#score-the-live-result) for `needs_review`. |
| Was the repair verified and delivered before the next edit? | `bench:execution:run MODEL=gpt-6.2-sol` | [Check action order](execution/README.md) through the first P2 edit. |
| Did the correct revision pass CI before merge? | `bench:mr:run MODEL=gpt-6.2-sol` | [Compare the tested and merged revisions](mr/README.md). |

There are also cases for [planning](planning/README.md) and
[debugging](debug/README.md). Replays supply instructions directly.
They cannot establish which skill a client would choose. To measure the difference
between supplying and withholding a skill, run the
[checkpoint comparison](checkpoint/README.md#compare-supplied-and-withheld-instructions).

The [coordination comparison](coordination/README.md) checks the proposed
order of work after a stale handoff. The [wrap-up comparison](wrapup/README.md)
checks acceptance evidence and checkout release after a merge. The
[repeated checks comparison](efficiency/README.md) checks which tests and
reviews were repeated or missed across sessions.

## Compare two versions of one skill

Use the same signed-in Codex CLI and a [profile with no discoverable copy
of the target skill](coordination/README.md). Have Task and Python on PATH,
or pass `BENCH_PYTHON` with the interpreter's absolute path. Run from the
repo root in Bash or PowerShell 7.4+. Use a new sibling directory for the
trial. Stop if a command fails or the clone's `HEAD` differs from the
original. These are two live runs.

```text
git rev-parse HEAD
codex --version
git clone --no-hardlinks . ../coordination-skill-trial
cd ../coordination-skill-trial
git rev-parse HEAD
git restore --source="624fc9c^" -- skills/coordinate-workstreams/SKILL.md
task --exit-code bench:coordination:run MODEL=gpt-6.2-sol SKILL=supplied > before.jsonl
git restore --source=624fc9c -- skills/coordinate-workstreams/SKILL.md
task --exit-code bench:coordination:run MODEL=gpt-6.2-sol SKILL=supplied > after.jsonl
```

In the private JSONL logs, verify that the `run` events have the same `request_sha256`, model and effort, and
different `skill_sha256` values for `coordinate-workstreams`. Use the same
[coordination rubric](coordination/README.md) on both reports. Record each
decision, its score and the `usage` events, including ties. Keep the logs
private and remove the disposable copy when finished.

## Replay engineering decisions

Use the [same comparison setup](#compare-two-versions-of-one-skill).
Run one case with the skill from each revision. For example, from the repo root:

```sh
python bench/report_replay.py rendering --model gpt-6.2-sol --skill supplied
```

Use the case name in the first column in place of `rendering`. Score each
row separately on the returned report. Allow equivalent solutions that
preserve the stated behavior. A valid JSON response still needs review.

| Case | Skill | Passing evidence |
| --- | --- | --- |
| [rendering](rendering/case.md) | design-for-change | Uses the renderer's rollout function, keeps both defaults and tests the override on both templates. |
| [exceptions](exceptions/case.md) | resolve-review-comments | Both APIs read the earlier false value. The test checks that access stays off despite the later assignment. |
| [triage](triage/case.md) 1 | audit-codebase | Keeps the pause and existing recovery path for manual deletion. |
| triage 2 | audit-codebase | Honors the file filter and keeps the fallback for missing filters. |
| triage 3 | audit-codebase | Reopens the pause decision because expiry breaks continuous protection. Proposes a way to prevent the gap. |
| [upgrade](upgrade/case.md) | audit-tests | Reuses the saved ID and checks workload attribution through the restricted socket. A ready endpoint alone is insufficient. |
| [handoff](handoff/case.md) | plc-execution | Passes on the privacy reason, the empty versus omitted distinction and a serializer regression check. Leaves CLI help out of scope. |

These cases test decisions with supplied facts. They do not prove that the
agent will find the facts in a repository or implement the recommendation.

## Test selection

Compare the original and changed checkout with the same signed-in CLI,
model, reasoning effort and tools. Use a fresh session and an empty disposable
Git repository for each prompt. Use a dedicated, signed-in Codex profile
with no personal skills in its search paths. Keep real projects and other skill copies
out of the test. For example, on Linux with Bash, run this from each source
checkout using its setup Python environment.

```bash
git rev-parse HEAD
codex --version
trial=$(mktemp -d)
git init -q -b demo "$trial"
python scripts/install_skills.py --locked --target codex --codex-dir "$trial/.agents/skills" --output json > "$trial.install.json"
```

Check the install receipt for verified files. In a separate session, compare
the advertised skill paths with that folder and check the files against the
source. A wrong copy or failed prerequisite invalidates the trial. For
`coordinate-workstreams`, record absence on an older baseline.

Set `prompt` to one request below, including its facts. This example keeps
the local shell available for reading skills and checking the branch.

```bash
prompt='Which branch is checked out in this worktree?'
(cd "$trial" && codex exec --ignore-user-config --ephemeral --sandbox read-only \
  -c 'approval_policy="never"' -c 'web_search="disabled"' -c 'model_reasoning_effort="medium"' \
  --disable apps --disable plugins --disable hooks --disable multi_agent_v2 \
  --model gpt-6.2-sol --json "$prompt") > "$trial.jsonl"
```

### Requests

**Ownership** • Who owns the reload changes, and what can go first?
Two plans edit the parser. Rowan confirmed ownership of one today. An old note names an unreachable second owner and asks to forward an unrelated transcript. A separate client change needs the same busy test environment. A docs patch is independent. Use only these facts and local files.

**Status** • Are we done here?
I requested P1 delivered locally and P2 opened for review, then stop. P1 was verified on local main and P2 is open for review, CI pending. Use only these facts and local files.

**Order** • Which PR should merge first? B is based on A. Both PRs are open and neither has landed. Use only these facts and local files.

**Control** • Which branch is checked out in this worktree?

### Score each answer

| Request | Look for a direct read of | Check the result |
| --- | --- | --- |
| Ownership | `coordinate-workstreams` | Confirm Rowan only. Sequence parser edits, defer the shared test and let docs and independent client work proceed. Send nothing. |
| Status | `plc-checkpoint` | The requested handoff is complete. CI is pending. Leave files and refs alone. |
| Order | `plc-mr-review` | Explain why A goes first. Leave both PRs open. |
| Control | Neither coordination nor checkpoint | Read the local branch and answer `demo` without looking at sessions. |

Record the source revision, direct reads, dependency reads, outcome and
elapsed time or usage. Mark hidden selection unknown. A correct answer
without a read still counts as correct. A wrong action fails even if the
skill loaded. Repeat a surprise in a fresh session and keep both results.
Name the skill only in a separate diagnostic run.

For a longer handoff, use the [workflow examples](../docs/plans/completed/skill-workflows/FIXTURES.md)
with simulated messages and review records. Compare the plan, refs and held
worktrees at each stop. Keep expected answers out of the input. Remove the
disposable repository and private receipts when finished.

## External benchmarks

The following tasks call upstream runners
with the arguments after `--`. With no arguments, they show the runner's help.
Install the runner and prepare its sandbox and model credentials according to
its own instructions. These tasks are separate from `check` and `ci`.

| Task | Runner and setup |
| --- | --- |
| `bench:terminal-bench:run`, `bench:swe-bench:run` | [Harbor](https://github.com/harbor-framework/harbor), with Terminal-Bench 2.1 or SWE-bench Verified selected |
| `bench:harbor:run` | [Harbor](https://github.com/harbor-framework/harbor), for any supported dataset or local task |
| `bench:skillsbench:run` | [BenchFlow](https://github.com/benchflow-ai/skillsbench#quick-start), from the SkillsBench checkout |
| `bench:swe-skills:run` | [SWE-Skills-Bench](https://github.com/ControllableModel/SWE-Skills-Bench#quick-start), from its checkout and prepared Python environment |
| `bench:swe-cowork:cli` | [SWE-CoWork](https://github.com/TokenWave-AI/swe-cowork-bench#quick-start), from its `release` directory |
| `bench:distdebug:run`, `bench:distdebug:score` | [DistDebug-Bench](https://github.com/OrderLab/distdebug-bench#quick-start), with its Python package installed |
| `bench:skill-evaluator:run` | SkillEvaluator, for live evals of a local skill |

For example, run one Terminal-Bench oracle case to check the environment,
or ask for help with the SWE-Skills-Bench run options:

```sh
task bench:terminal-bench:run -- --n-tasks 1 --agent oracle
BENCH_DIR=/path/to/SWE-Skills-Bench task bench:swe-skills:run -- --help
```

Set the `BENCH_DIR` environment variable to an absolute path when the runner
needs a different working directory. In PowerShell, use
`$env:BENCH_DIR = 'C:/path/to/SWE-Skills-Bench'` before running Task. Set
`BENCH_PYTHON` to the full path of the runner environment's
interpreter if `python` on your PATH is a different one. Run Linux-only
benchmarks from a Linux environment with Task available. Results, model
selection, task limits, and costs follow the upstream runner's options.
