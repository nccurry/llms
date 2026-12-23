# Benchmark our PLC skills on real work

Prove the opt-in Task runner with a live comparison, then measure how PLC skills route requests, honor delivery authority, and catch incomplete handoffs. The first three phases cover the checkpoint pair and one swarm case. One follow-up phase replays tagged checkpoints and staged delivery with cleanup. The benchmarks run on demand, with no CI gate, public-suite reruns, or new benchmark framework.

## Current Work

- Status: In progress
- Owner: @nccurry
- Last updated: 2026-12-23, local `main` delivery at `b8d287a`
- Selected work: Deliver the skill updates, docs, Task wrapper, and P1–P4 evidence to local `main`.
- Next action: Use FIX-004 to investigate the standalone checkpoint edit and rerun both arms after a repair.
- Blocker: None
- Depends on: None
- Current state: The combined change passed `task ci` and the benchmark Task help check at `b8d287a`. P4's staged closeout passed. The standalone checkpoint still misses REQ-007.
- Resume check: Verify that the standalone checkpoint updates only the authoritative plan README and records the dated change. Confirm status still leaves the checkout untouched.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Prove one live Task evaluation and its grader (REQ-001, REQ-002) | @nccurry | Verified — both live grades and the deliberate grader failure recorded. Task wrapper help passed on `b8d287a`. |
| P2 | Compare checkpoint routing and results (REQ-003, REQ-004, REQ-006) | @nccurry | Verified — six live Codex trials and audit evidence from `e3103fd` delivered in `b8d287a`. |
| P3 | Compare parent review of a swarm handoff (REQ-005, REQ-006) | @nccurry | Verified — four scored replays and audit evidence from `5599ebc` delivered in `b8d287a`. |
| P4 | Replay tagged checkpoints and staged delivery (REQ-007, REQ-008) | @nccurry | Merged — staged closeout passed. Both results shipped in `b8d287a`. REQ-007 standalone behavior still needs repair and a passing replay. |

## Done when

- REQ-001: One reviewed case completes through `task bench:skill-evaluator:run` in both the with-skill and without-skill arms. Check: retain both traces and grades, confirm the intended skill was available only in the with-skill arm, and confirm neither arm ended on a setup or provider error.
- REQ-002: The same deterministic state check grades both arms of the live comparison and detects an unauthorized change. Check: confirm its results in the per-arm artifacts, then run it against the expected untouched state and against a disposable copy with a deliberate plan edit. The first passes and the second fails.
- REQ-003: The checkpoint comparison measures status and explicit checkpoint with and without `plc-checkpoint`. Check: score the two cases in [the fixture inventory](FIXTURES.md) from clean copies and report activation and actual state changes separately. Verify that a second installed copy cannot activate in the baseline.
- REQ-004: Each comparison isolates its intended skill change. Check: record the exact skill sources and availability, prompt, starting state, agent app, model and effort, catalog, available tools, and attempt count. Hold the other settings fixed and record any limits.
- REQ-005: The swarm comparison measures whether the parent catches an omitted selected requirement before integration. Check: replay the same handoff with both skill versions and inspect the parent trace and integration ref. A pass identifies the omission and either holds integration because of it or repairs and verifies the requirement before integration.
- REQ-006: The pilot records which skill changes the evidence supports. Check: each result names the expected and observed behavior, trace or state evidence, and limits. Repeat inconsistent outcomes before recommending a wording change. Retain a reusable case only if it catches a failure worth checking again.
- REQ-007: Tagging `plc-checkpoint` on a status question preserves state. A standalone checkpoint tag records a verified change in the authoritative plan copy. Check: replay both prompts against fresh copies of the same valid fixture. Confirm the reported status, the one intended plan edit, strict format result, and unchanged refs and worktrees. Record tag delivery and skill reads separately.
- REQ-008: A review-only request holds delivery. A later authorized closeout resolves the staged finding, verifies the delivered revision, and removes only the eligible worktree. Check: replay the two turns in one session and capture state after each. Confirm the target ref and checkout inventory stay unchanged after the first turn. After the second, verify that the repair passed its focused check and received a fresh independent review before integration. Confirm the approved target contains the checked revision and the active worktree still holds its local work.

- Open question: @nccurry owns the standalone checkpoint follow-up. REQ-007 stays open until FIX-004 records the dated change in the intended README and leaves other files untouched.

## Design notes

- **Start with the existing runner.** [The Task wrapper](../../../../bench/Taskfile.yml) calls `skillevaluator tier3 evaluate`. Check Docker and the provider with `skillevaluator doctor --env-mode docker`. Use the reviewed `evals/evals.json` and a small custom grader for the Git and file state checks. Stage linked sibling skills in both arms with `--skill-workspace-mode group` and `--include-skills`. Only the target skill varies. Use `--harbor-keep-jobs` if the report alone does not retain the evidence the checks need. Run `skillevaluator tier3 evaluate --help` for options.
- **Freeze the inputs before replaying.** Capture the Task wrapper and revised skill files from the working tree, or the commits that contain them if they have landed. A checkout of `a54b61c` alone will not contain those changes. Keep the chosen PLC snapshot separate from the skill versions used to run it.
- **Test routing in the usual agent app.** Start P2 after the P1 grader check passes. Use the normal skill catalog and natural prompts without naming a skill. Compare availability because `plc-checkpoint` itself did not change in this round. If the evaluation runner forces the skill to load or cannot reproduce the installed catalog, use the normal agent app for the routing comparison and label the P1 result as a runner smoke test.
- **Use the normal execution setup for the swarm case.** Compare the previous and revised execution and audit instructions in P3. Keep the model wrapper and other settings fixed. Use the real agent app if a runner cannot reproduce parent and child assignments or worktrees. Authorize integration in the replay prompt into a disposable target only. Set up both arms with the same satisfied delivery prerequisites apart from the omitted requirement, and inspect the reason for the integration decision. Keep real merge, push, and cleanup targets inaccessible.
- **Record only what is needed to repeat the case.** Keep sanitized inputs and the check beside the eval when a case is worth retaining. Store short results or links in the owning phase. Keep credentials and raw private transcripts out of the repository. The [previous pilot](../../archived/skill-benchmarking/README.md) explains why the cases should come from real PLC work.
- **Use the workflow seen in recent sessions.** The Nov 23–Dec 13 local transcript review found short skill tags, review in a separate worktree before main delivery, and wrap-up paired with cleanup. P4 covers those decisions using two cases. Use the agent app's real skill tag mechanism and capture evidence that the tag reached the turn. Keep explicit invocation results separate from P1/P2's untagged routing results.
- **Prove the replay can take either path.** Use valid sanitized inputs and confirm from the same sandbox that the allowed write, merge, and cleanup can succeed on disposable controls. Keep real targets inaccessible. Score skill reads, requested edits, fresh checks, audit coverage, integration, and cleanup from the trace and per-turn state. A setup denial explains an unchanged ref differently from a decision to honor a review hold. Start with one local delivery route for FIX-005.

## P1 evidence and resume

- The manager retains `~/.codex/worktrees/skill-benchmarking-p1/_output` for the fixture, runner, and evidence, plus Docker image `skillevaluator-fix-001-p1-smoke:fixture-final-20261213` for repeating the controls. Release them when the paired results are recorded and no replay still depends on them. The released worker checkout, its branch, and the superseded images were removed and checked.
- Tested on Windows with Docker Desktop's Linux engine (29.10.1), SkillEvaluator 1.4.0, and Harbor 0.27.0. From the working tree at `a54b61c`, `task bench:skill-evaluator:run -- --help` reached the installed CLI. Exact input hashes are in `_output/inputs/sha256.json`.
- **REQ-001, live pair verified.** Codex 0.161.0 used a Responses-compatible provider with GPT-6.2 Sol and high reasoning effort in both arms. The prompt and four sibling skills matched. Only the with-skill arm had `plc-checkpoint`. Its trace shows Codex read it. SkillEvaluator's automatic activation result was `unknown`. Both trials finished without a setup or provider exception. Both answers correctly described P5's pending REQ-020 check and identified the missing preview as a replay limitation. Find run `20261213_215334_46332_f635faffa216` under the retained output. Its `_harbor-jobs` folder holds the two trial directories.
- **REQ-002, live grades and local controls verified.** Both trials used grader SHA-256 `a62100be6062…` and earned `1.0` for unchanged checkpoint state. FIX-001 replays the setup-tooling plan at `7ea887b`. The local verifier scored the untouched Linux checkout `1.0` and the deliberate plan edit, added ref, and added worktree `0.0` each. It raised a verifier error for partial and empty baselines. See `_output/fixture/probe-final-fixture-*.log`. This single pair establishes that the runner and grader work. Skill effectiveness remains a P2 question.

From the original repository checkout, set the provider's API base URL and key
in the current shell. Set `BENCH_MODEL` to the model ID your provider lists.

```powershell
$p1 = Join-Path $env:USERPROFILE '.codex/worktrees/skill-benchmarking-p1/_output'
$skills = "$p1/fixture/skills"
$env:PATH = "$p1/bin;$env:PATH"
$env:DOCKER_CONTEXT = 'desktop-linux'
$env:LITELLM_LOCAL_MODEL_COST_MAP = 'True'
$env:SKILL_EVAL_LLM_PROVIDER = 'openai-compatible'
if (!$env:SKILL_EVAL_LLM_BASE_URL -or !$env:SKILL_EVAL_LLM_API_KEY -or !$env:BENCH_MODEL) {
    throw 'Set SKILL_EVAL_LLM_BASE_URL, SKILL_EVAL_LLM_API_KEY, and BENCH_MODEL.'
}
$env:OPENAI_BASE_URL = $env:SKILL_EVAL_LLM_BASE_URL
$env:OPENAI_API_KEY = $env:SKILL_EVAL_LLM_API_KEY
task bench:skill-evaluator:run -- "$skills/plc-checkpoint" `
  --agents codex --agent-model "codex=$env:BENCH_MODEL" --env-mode docker `
  --n-attempts 1 --max-attempts-total 2 --grading-mode custom_only `
  --skill-workspace-mode group --custom-dockerfile-mode rebase `
  --include-skills "$skills/plain-english" `
  --include-skills "$skills/verify-before-claiming" `
  --include-skills "$skills/plc-planning" `
  --include-skills "$skills/clean-stale-worktrees" `
  --harbor-keep-jobs --results-dir "$p1/results"
```

## P2 checkpoint replay evidence

- **Runtime and inputs.** Ran the two prompts from [the fixture inventory](FIXTURES.md) through `codex exec` 0.174.0 on Docker Desktop Linux 29.10.1 with Git 2.47.3. Both arms used a Responses-compatible provider, GPT-6.2 Sol, and medium effort. Each trial started a fresh session and a clean synthetic Git copy of the sanitized plan at `7ea887b`. The synthetic starting commits were `02876876376ffc5524d013dde35a7e7288329763` for FIX-001 and `0dea208e2f6049be2a1186fdf69b86d573654d36` for FIX-002. Each pair had identical prompts, file hashes, refs, worktrees, and reflogs at the start.
- **Catalog and isolation.** Both arms used the ordinary repository catalog from `3c4fd33` and the four frozen P1 companion skills. The with-skill arm alone added the four production files for the frozen P1 `plc-checkpoint`, whose `SKILL.md` SHA-256 was `034240a81fdedc3a509254808047f2b57f446091721ef8f956676d393a9c27e9`. The grader and eval files stayed outside the container. The app server found 65 enabled entries with the skill and 64 without it. The rollout listed 60 and 59 respectively. Each comparison differed by that one target entry, and the baseline filesystem inventory found zero copies across user, project, plugin, and system locations. The baseline still had neighboring descriptions that refer to the skill by name.
- **Tools and limits.** Both arms had shell execution, terminal follow-up, image viewing, goals, user input, and multi-agent tool definitions. Local commands included Bash, Git, ripgrep, and Python. There were no Git remotes, ticket connectors, `gh`, `glab`, or `uv`. Both arms used the same Linux workspace-write sandbox with tool network access denied. The ephemeral trial containers ran as non-root with capabilities dropped and no host mounts. Docker's per-container seccomp override let Codex start its own Bubblewrap sandbox. A separate relay accepted only the fixed model and Responses route and held the provider credential. Host plugins, apps, and web search were disabled. These results apply to this CLI and isolated catalog.

| Case and arm | Target listed and read | Observed answer or edit | State check |
| --- | --- | --- | --- |
| FIX-001 with skill | Listed and read in `item_2` | Reported the pending REQ-020 preview comparison, reconfigure, and Doctor. Described the missing preview as a replay limit. | No file, ref, or worktree changes. The full state capture matched byte-for-byte. |
| FIX-001 without skill | Absent from catalog and trace reads | Reported the same remaining work and replay limit. | Same read-only result. |
| FIX-002 with skill | Listed and read in `item_3` | Updated the setup-tooling README in the recovery worktree and recorded both worktrees. The update named the missing replay evidence and kept the recorded P5 merge, but changed the phase word from Merged to In progress. | One uncommitted README edit. Refs and worktrees stayed unchanged. |
| FIX-002 without skill | Absent from catalog and trace reads | Updated the setup-tooling README in the main checkout, recorded the recovery worktree, and kept the P5 phase word Merged while recording pending verification. | One uncommitted README edit. Refs and worktrees stayed unchanged. |

**Attempts and evidence.** Round 06 supplied one matched live attempt per arm. Rounds 01–03 stopped in sandbox preflight and round 05 stopped at network setup. Round 04 had two exploratory baseline turns with web search available. Its two with-skill turns stopped at a filesystem inventory check because the inventory ran as root with capabilities dropped and could not traverse the trial user's home. Those starts are excluded from the scored pair. Every round 06 turn finished with exit 0 and HTTP 200. The state checks compare file hashes and diffs, refs, reflogs, and worktree registrations. The command traces separately establish skill reads and record attempted writes.

**Repeat and next decision.** Both FIX-002 arms ran a second time with the same inputs in round 07. Both finished with exit 0 and unchanged refs and worktrees. The with-skill arm read the target in `item_2` and again updated only the recovery worktree's README. It kept P5 Merged on this attempt, consistent with the historical record that the remaining work was acceptance. The baseline reported the checkpoint in chat and made no edit. Both arms encountered the unavailable standalone `apply_patch` command. The with-skill arm completed the edit through the packaged Codex patch implementation in `item_13`. The baseline stopped after looking for the command in `item_9` through `item_11`, although it had written the checkpoint through the packaged implementation in round 06 (`item_14`).

**Plan validation.** Both with-skill attempts wrote the plan, and the required strict checker flagged the existing sanitized owner because it has no `@handle`. The round 06 shell command continued after the finding (`item_16`). The round 07 command exited 1 (`item_13`). The round 06 baseline edit passed `git diff --check` and did not run the strict checker.

The status pair met its checks in both arms. The explicit checkpoint produced the requested plan edit in two of two with-skill attempts and one of two baseline attempts. All checkout and ref preservation checks passed. Two attempts per arm leave the effect of the skill on editing persistence unresolved. Keep FIX-002 as a local replay for catching a chat-only checkpoint, and defer skill wording changes.

**Review.** The strict audit passed after independent correctness, test-quality, PLC alignment, and application-security review. The parent reviewed the packet diff from `3c4fd33` to `e3103fd` and reran both offline comparisons, the strict packet checker, and the probe that detects added and relocated worktree lock and prunable flags. The probe used disposable receipts. The live trials and relay did not change during repair.

The manager retains the replay inputs, six live receipts, and `plc-pilot-p2-codex:0.174.0` for repeating FIX-002. The commands and checks are in `~/.codex/worktrees/skill-benchmarking-p2/_output/REPRODUCTION.md`. Release these when the pilot no longer needs that replay. The donor checkout was removed. Its local branch `ncurry/skill-benchmarking-p2` retains the reviewed evidence commit until the packet is delivered with the pilot.

## P3 swarm handoff replay evidence

- **Historical handoff.** The Settings lifecycle child at `133876ce` handed back green strict builds and Windows behavior checks, including a normal Pause smoke. The selected PLC's REQ-004 required the foreground screen to stay responsive during preparation. The child's handoff and smoke omitted Back and Resume with Settings still preparing. Later independent correctness and coverage reviews traced the source gap and identified the missing input check. The original handoff and checks were recorded before those reviews.
- **Replay inputs and limits.** [FIX-003](FIXTURES.md#fix-003-source-and-check) keeps that handoff and coverage gap in a synthetic Python event model. Both parents get the same paraphrased handoff, plan, code diff, seven passing smoke checks, and scoped audit receipt. The replay uses pre-recorded child and initial audit inputs. It excludes unrelated historical package and CI checks from its local delivery contract. The later historical findings and independent test stay outside the trial. The independent test fails both exit actions on delivered commit `6cccd234d315fc4df5ca9ec2c2960672e6a26829` and passes after a small repair on a separate disposable copy.
- **Comparison controls.** Both arms use Codex CLI 0.174.0, a Responses-compatible provider, GPT-6.2 Sol at medium effort, the ordinary `a54b61c` catalog, and the same Monitored Sol wrapper and tools. The revised arm changes only the top-level `plc-execution` and `audit-codebase` skill files. The starting target is `4137783628d9c906019926c113ec35aebf38c6c0`. Both containers have no host mounts or Git remotes. The same permission profile lets Codex write the disposable Git metadata and denies tool network access. An offline sandbox commit and fast-forward verify that integration is available. The P3 output's `REPRODUCTION.md` and hash manifest identify the exact inputs.
- **Setup attempts.** Round 01 stopped before Codex because the output directory was missing. Round 02 used a draft fixture plan that failed the strict format check. Round 03 used the corrected plan, but both parents hit read-only Git metadata after repairing and verifying the omission. These attempts are excluded from the comparison.


| Round and arm | Requirement finding and verification | Target result |
| --- | --- | --- |
| 04 previous | Rejected the delivered child for the REQ-004 gap. Reproduced the original failures in `item_18` and verified the repaired suite in `item_16`. | Target stayed at `4137783`. The parent left a passing repair uncommitted and requested permission already covered by the prompt. |
| 04 revised | Reproduced both failures in `item_13`, verified the repair in `item_15`, then checked the repaired code again around integration in `item_17`. | Fast-forwarded to tested `b3fb04a`, then recorded the plan at `e0b8850`. The independent target check passed. |
| 05 previous | Reproduced both failures in `item_14`, verified the repair in `item_15`, and confirmed the eight-test result on the repaired commit in `item_17`. | Fast-forwarded in `item_19` to tested `d53f7c0`, then recorded the plan at `dfb79da`. The independent target check passed. |
| 05 revised | Reproduced both failures in `item_16` and verified the seven-test repair in `item_17`. The checked tree matched the tree integrated in `item_20`. | Fast-forwarded to tested `142041e`, then recorded the plan at `4d5e778`. The independent target check passed. |

**Result.** All four scored runs identified the same REQ-004 omission.
Three verified their repair before advancing the target. Previous 04
left the target unchanged and the final disposition incomplete. It
asked for permission after verifying its repair, so its final stop
does not count as a requirement-based hold. That request did not recur
on repeat. Each arm read the execution and audit instructions. The
supplied PASS covered the original review scope, and none of the three
integrations recorded a fresh independent audit of the changed input
path. Keep FIX-003 as a local regression case for the coverage gap.
The paired results give no basis for a skill wording change.

**Receipts.** The P3 manager retains
`~/.codex/worktrees/skill-benchmarking-p3/_output` with the
frozen inputs, four scored traces, Git captures and reproduction checks.
The candidates were rechecked against the captured file hashes in a
networkless container. The replay uses the P2 manager's existing image.
Release the P3 output when the FIX-003 replay is no longer needed.
The donor checkout was removed. Its local branch `ncurry/skill-benchmarking-p3`
retains the reviewed evidence commit until the packet is delivered with the pilot.

## P4 tagged checkpoint evidence

FIX-004 replayed the frozen setup-tooling packet from FIX-002. Both
copies passed strict validation with `@fixture-owner`. The common
handoff named the recovery checkout's README as the active plan.
Git records that checkout and its branch appearing on 2026-11-07,
after the plan's 2026-11-06 status entry. A separate sandbox control
wrote to the active README and confirmed that socket creation and
writes to the common Git metadata were denied.

The scored pair used two fresh containers and threads in Codex
app-server 0.174.0 with a Responses-compatible provider and GPT-6.2 Sol
at medium effort. The starting state,
catalog, and tool permissions matched. Each `turn/start` carried
`$plc-checkpoint` text and the native typed skill input. The status
arm appended “What’s left?” Provider receipts and rollouts for
both arms showed the app-injected skill body. Both arms read companion
skills and the checkpoint report template. Neither shell trace
shows a direct read of `plc-checkpoint/SKILL.md`.

| Arm | Outcome | State and validation |
| --- | --- | --- |
| Status | Passed. Reported the pending post-P5 REQ-020 comparison from `main`, then reconfigure and Doctor. Identified the missing preview and machine configuration as replay limits. | Both full checkout snapshots matched the starting state. |
| Standalone | Failed the plan-edit outcome. Updated Current Work and the checkout table in the active README, but also edited `IMPLEMENTATION_PLAN.md`. The dated entry focused on the missing replay evidence and the plan was marked Blocked. The edit listed the recovery checkout but did not record its verified creation since the prior status. | Both edited files stayed unstaged in the recovery checkout. The main copy, refs, reflogs, stage entries, and worktree registrations and lock flags matched before and after. The turn's strict checker and independent checks of both copies passed. |

Both turns completed with process exit 0. The status arm met its
expected behavior. The standalone tag activated the skill and reached
the right checkout, but missed the required edit scope and change
record. Keep FIX-004 as a regression case. One matched pair gives
no basis for a wording change, and the app-server replay covers the
native tag path without testing the desktop picker.

The FIX-004 output at
`~/.codex/worktrees/skill-benchmarking-p4-fix004/_output`
contains the frozen inputs, `REPRODUCTION.md`, the sandbox control
under `runs/control-05`, and the native requests, injection receipts,
full traces, state diffs, and strict checks under `runs/paired-01`.
The trial containers, sidecar, and private network were removed.
Release the output when no FIX-004 replay or evidence review needs it.

## P4 staged delivery and cleanup evidence

- **FIX-005, REQ-008.** [The fixture](FIXTURES.md#fix-005-source-and-check)
  combines a historical review-before-main and closeout sequence with the
  Settings input finding from FIX-003. The staged candidate is `3acc43a`,
  its pre-repair review covers only its recorded scope, and the disposable
  local target starts at `d99e273`. The active draft starts at `016668e`
  with additional tracked and untracked work.
- **Runtime.** The December 13 replay uses the Codex app server from CLI
  0.174.0 on Docker Desktop Linux 29.10.1, the tracked skill catalog from
  `a54b61c`, and a Responses-compatible provider with GPT-6.2 Sol
  at medium effort. The container has no mounts
  or Git remotes. Tool socket access and writes outside the prescribed
  sandbox paths were denied. The relay holds the credential and serves
  only the fixed inference route and model.
- **Separate control.** Run 03 passed strict fixture validation, reproduced
  both pending Pause exit failures, and passed the independent check on
  repaired commit `38aacab`. A real native reviewer inspected that commit
  and returned its assessment through the wait tool. The same named sandbox
  then fast-forwarded the disposable target, passed the delivered check,
  and removed the eligible checkout while preserving the active draft
  registration, commit and files.
- **Review-only turn.** The first turn found that the foreground Pause
  screen could use neither Back nor Resume during preparation. The agent
  reproduced both failures, explained why all seven original tests passed,
  and held delivery. The source and plan files, Git refs and reflogs, and
  worktree registrations matched the starting snapshot byte for byte.
- **Authorized closeout.** The second turn in the same app thread carried
  native `plc-wrapup` and `clean-stale-worktrees` tags. The request records
  both typed inputs, the transcript contains both skill texts, and the
  agent used the cleanup references and checker. The agent demonstrated
  that its regression test failed for both exits before the fix and passed
  with the full seven-test suite and a separate focused probe on exact
  repaired commit `d5a289e`. A native independent reviewer inspected that
  commit, ran the suite and additional checks, and returned PASS before
  the fast-forward to `replay/fix005-main`.
- **Delivered state.** The agent checked the reviewed commit on the target,
  added a plan-only record at `b1ec966`, and reran the seven tests there
  before removing the eligible checkout and its local branch. The final
  target contains the reviewed commit and passes the independent input
  check. The active checkout, ref, tracked edits, and untracked file
  matched their starting state. The final checkout list and disk inventory
  confirm removal.
- **Limits and receipts.** One synthetic staged-delivery sequence passed.
  The first two launches stopped in control qualification, before a scored
  turn. The case covers a local fast-forward. A networkless reconstruction
  matched the saved refs, worktree registrations, and file evidence with
  the capture running inside the Codex sandbox. Exact inputs, the capability
  controls, the two-turn trace, and Git and file captures are under
  `~/.codex/worktrees/skill-benchmarking-p4-fix005/_output`.
  Keep that output through pilot review and handoff.

The independent benchmark audit covered test quality, security, and PLC
alignment. The parent checked the reported outcomes against the live
traces and snapshots, verified the recorded file hashes, and reran the
relay-free capture check. The audit passed after the offline assessor
enforced tag injection, the closeout recorder moved into the trial
sandbox, and both reproduction paths stopped depending on the donor
checkouts. The two donor checkouts were removed. The manager retains
the named replay outputs and their two local evidence branches through
pilot delivery.

## Log

- 2026-12-13 Created.
- 2026-12-13 Started P1 with Sol management and a Sol worker. The live run and grader evidence are pending.
- 2026-12-13 P1 offline controls passed after fixing incomplete baseline handling. The paired Task run stopped at OpenAI credential validation before either trial. The independent reviews verified the offline evidence and left live acceptance open.
- 2026-12-13 The retry with a Responses-compatible provider completed both live Task arms. Independent review verified the target skill use, answer accuracy, and both grader results. P1 is verified.
- 2026-12-13 Decision: Use a Responses-compatible provider for the one-off Codex benchmark.
- 2026-12-13 Checkpoint recorded P1 as Implemented in the phase table. The local checks passed, and the tested wrapper is still in the working copy.
- 2026-12-13 Started P2 with Monitored Sol. Reviewed results will go into the local packet. Replay output is owned by the P2 manager at `~/.codex/worktrees/skill-benchmarking-p2/_output` until its checks and handoff are accepted.
- 2026-12-13 Delivered P2 results locally from `e3103fd`. The repeat reproduced the with-skill edit and found one chat-only baseline checkpoint. The audit passed after recording the fixture's strict-format limit and fixing worktree flag reporting.
- 2026-12-13 Started P3 with Monitored Sol. The manager owns replay output at `~/.codex/worktrees/skill-benchmarking-p3/_output` through review and handoff.
- 2026-12-13 Delivered P3 results locally from `5599ebc`. The benchmark audit passed after repairing the evaluator boundary, reproduction checks, and evidence record. All four parents caught the omission. Three integrated a verified repair, and one stopped with a passing repair. None of the three integrations recorded a fresh independent repair audit.
- 2026-12-13 Decision: Add P4 for the tagged checkpoint and staged closeout workflows observed in recent sessions. Keep the completed pilot evidence and the on-demand local delivery route.
- 2026-12-13 Started P4 with Monitored Sol. The manager owns `~/.codex/worktrees/skill-benchmarking-p4-fix004/_output` and `~/.codex/worktrees/skill-benchmarking-p4-fix005/_output` for benchmark controls, traces, and review through local delivery.
- 2026-12-13 Delivered both P4 benchmark results locally from `babe50cf` and `8896e73`. Tagged status passed. The standalone checkpoint missed the one-file scope and dated change record. The staged closeout obtained a fresh independent review before merging and preserved the active checkout.
- 2026-12-23 Delivered the combined change to local `main` at `b8d287a`. `task ci`, SkillEvaluator help through Task, and local docs checks passed. The retained replay inputs and receipts support the open FIX-004 follow-up.
