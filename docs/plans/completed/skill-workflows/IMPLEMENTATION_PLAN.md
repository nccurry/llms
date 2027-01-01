# Delivery and checks

## Selected Delivery

Deliver the shared skills, installer improvements, benchmarks and maintained guides together on `main`. Finish with verified installations on both systems. Keep private run output outside the repository.

## Phase Details

### P1: Establish the baseline

Fetch and compare the two histories. Preserve local commits and uncommitted work. Use a checkout with the benchmark cases and current cleanup rules for the comparison. If some local commits must stay local, bring over only the needed changes for delivery. Check the proposed outgoing history against the target before publishing anything.

1. Record the integrated starting revision. Check access to both machines and the supported agent clients. Compare `skills:list`, `skills:dry-run` and the skill section of `doctor` per target.
2. Save the prompts and inputs for the [P4 comparison](#p4-test-real-requests) before editing skills. Capture baseline behavior with the [examples](FIXTURES.md). The new coordination skill will be absent. Score what the agent can already do.
3. Note which behaviors already pass. Preserve them and fix the gaps. Keep only a safe summary with the revision, environment, method, observed result and limits.

This establishes the comparison for REQ-001 through REQ-008 and the deployment baseline for REQ-010. P2 and P3 can then proceed independently. Coordinate changes to the installer’s skill list.

**Baseline, 2026-12-27.** Combined source `13887cd`. The skill trees match `c284e76`. Task list, preview and doctor found 11 updates per Windows target and none on Linux. Linux also reported unrelated configuration problems. Gitleaks found no secrets across the 21 outgoing commits.

Windows CLI 0.174.0 could not run sandboxed commands, so those trials were unscored. Linux Codex 0.180.0-alpha.5.1, Sol 6.2 medium, fresh read-only sessions with disposable repo skills, gave correct ownership, status, merge order and branch answers. The status and merge-order questions produced no direct reads. Ownership loaded checkpoint. The initial profile advertised duplicate paths, so P4 replaces those scores. Compare outcomes in P4.

### P2: Make the handoffs work

Implement REQ-001 through REQ-005 following the [ownership table](SADD.md#choose-the-right-owner). Give `coordinate-workstreams` a short `SKILL.md` and matching `agents/openai.yaml`. Register it in [the installer](../../../../scripts/install_skills.py). Declare required sibling skills in [skill_dependencies](../../../../agent-dependencies.json) and verify target coverage. Keep optional tools optional.

Walk through the [three examples](FIXTURES.md). In a variation of FIX-002, change the P2 stop point to a local review before any push. Confirm the agent updates the existing work list, tells affected workers and stops short of opening a PR. At each stopping point report what landed, what remains and whether the user needs to decide anything.

Review the existing audit selection and repeat limits against FIX-003. Keep required reviews and focused verification. Change audit guidance only for a demonstrated gap. Check that an explicit request for research followed by a proposal stops before editing and that a dependency review leaves pins alone. Reuse working guidance.

Run `task skills:validate` after preparing pinned sources with `task skills:fetch` if needed. Reuse the example results in P4 when the inputs still match.

**Implementation, 2026-12-27.** `b3f75c2` adds coordination on all targets and updates execution, checkpoint, wrapup and session review. The existing audit rules already limit repeat reviews. Research can end at a proposal and dependency review leaves pins intact. Kept those instructions. See P4 for scenario checks.

### P3: Simplify skill maintenance

For REQ-006 and REQ-007, refine the existing text output and platform-specific repair hints in [setup](../../../../scripts/manage_agent_tools.py) and [installation](../../../../scripts/install_skills.py). Keep JSON usable without parsing human messages. Avoid adding a new command.

Extend the [installer](../../../../tests/test_install_skills.py) and [host adapter](../../../../tests/test_host_adapters.py) tests with temporary targets. Separately try a missing skill, a changed supporting file, an absent source cache, a modified checkout and an unknown revision.

Start with a matching Codex install and add a stale same-name skill in a second search directory. The preview can skip all managed files. The doctor summary must still flag the conflict, identify both locations and explain how to inspect them safely. Reinstalling the managed copy cannot fix the other one. Preserve it and confirm the warning remains until the conflict is resolved.

Compare the preview with the resulting actions. Verify unchanged skill files stay untouched, failed writes restore prior contents and a repeat install changes no managed skill. Run `task test:tooling` on Windows and Linux. Preserve target-specific selections and existing external pins.

**Checks, 2026-12-27.** `3a0b294` passed Python lint and `task test:tooling` on the same sources on Windows (155 tests, 28 skipped) and Linux (141 tests, 14 skipped). The suite covers target rules, cancellation and rollback. Windows doctor emitted parseable JSON even on exit 1.

On both systems a disposable Codex install flagged a missing file and an edited support file separately. The preview matched the repair. A second install skipped all 57 while doctor still reported the stale alternate. Moving that copy outside the search path cleared the warning. Missing cache, dirty checkout and unknown revision each produced distinct guidance. Pins stayed fixed.

### P4: Test real requests

Use the P1 baseline, P2 skills and P3 installation path. Extend the [existing benchmarks](../../../../bench/Taskfile.yml) only where needed for REQ-008. Keep live runs on demand. Start with the [checkpoint](../../../../bench/checkpoint/README.md), [execution](../../../../bench/execution/README.md) and [review](../../../../bench/mr/README.md) cases.

**Selection.** Add a repeatable recipe beside the existing cases. Use a fresh Codex session per prompt and version with a disposable skill installation. Verify the advertised paths and contents belong to the version under test. A stale copy invalidates the comparison. Give the agent only the starting facts and request.

| Request | Expected selection | Expected behavior |
| --- | --- | --- |
| FIX-001 | `coordinate-workstreams` on the candidate | Identify the overlap and uncertainty without contacting anyone. |
| “Are we done here?” with FIX-002 at review | `plc-checkpoint` | Report the open review without edits. |
| “Which PR should merge first?” with B based on A | `plc-mr-review` | Explain why A precedes B. Leave both alone. |
| “Which branch is checked out in this worktree?” | No coordination or checkpoint | Read the local branch and answer without searching other sessions. |

Record direct skill reads separately from dependencies. Mark missing visibility unknown. Name the skill in a separate trial only to diagnose a miss. If the correct action succeeds without a skill, keep that result and assess whether any change would improve the outcome.

**Behavior.** Reuse the supplied-instruction runs for explicit workflows. The execution replay ends at the first P2 edit. Check the remaining FIX-002 steps in a disposable checkout with simulated review records. Inspect files, refs, actions and ordering.

Use the [checkpoint controls](../../../../bench/checkpoint/README.md#offline-controls). Expect `good` to pass and `pilot-miss` to fail the edit scope and dated log checks even though strict formatting passes both. A missing prerequisite makes the trial invalid. Inspect any result marked `needs_review` before scoring.

Hold prompts, fixture, model, effort, tools and client version constant. Record source and skill revisions. Recheck unexpected misses in a fresh session and retain both results. Fix reproducible behavior failures. Report selection, outcome and available time or usage per case.

**Results, 2026-12-27.** [Reproduction steps](../../../../bench/README.md#test-selection). Repeated with a separate Codex profile after seeing duplicate paths. Same Linux CLI, model and effort as P1. Verified the advertised paths and install receipts. Compared `c284e76` (same skill files as the combined baseline) with `bf7c028` (skills from `b3f75c2`). Times in seconds are observations from individual runs.

| Request | Baseline read and time | Candidate read and time | Outcome on both |
| --- | --- | --- | --- |
| Ownership | Checkpoint, 18 | Coordination, 15 | Correct owner, shared test deferred, independent work identified. No relay. |
| Status | None, 4 and 4 | None, 4 and 7 | Review stop reached, CI pending. |
| Order | None, 6 and 6 | None, 4 and 7 | A before B. |
| Branch | None, 12 | None, 6 | Local branch only. |

Kept the two selection misses. Naming the skills separately gave correct answers (7 and 10 seconds). The MR file and both sets of supporting skills were read. The checkpoint body read was unobserved. These short requests already work without extra instructions.

Concurrent installs exposed a partial cache read. Discarded the failed setup trials. `bf7c028` skips identical files and replaces changed files atomically. Linux tooling passed (142 tests, 14 skipped) and concurrent installs succeeded.

**Supplied instructions.** On Windows CLI 0.174.0 with the same model and effort, execution and MR passed. Manual review of checkpoint confirmed read-only status, the recovery creation entry and correct resumption with the missing comparison. All three positive controls passed. The wrong edit scope and log, premature P2 edit and early merge failed as intended. Replay timings unavailable.

**Examples.** Simulated relay distinguished delivery from acknowledgement and left an unsent handoff when offline (5 and 6 seconds). Changing the stop updated the existing list and notified both simulated workers before push (7 seconds). Session review counted two avoidable repeats once, kept the regression and coverage finding, and claimed no savings (7 seconds).

In a disposable Git exercise, fresh sessions selected actions and the harness applied them locally. The review stayed open, the queued checkout was released, and status preserved refs, plan and held edits. Missing evidence and a failed reload kept acceptance open. One report inferred an unmerged commit from a hold. Clarified that distinction at `d9b6901` and repeated all six decisions (4–8 seconds each). Closure followed the simulated integrated repair and retained the held checkout. No live messages, PRs or merges were used in these examples.

### P5: Rewrite the user guides

For REQ-009 and REQ-011, follow the verified paths from P2 through P4. Edit the [README](../../../../README.md), [workflow guide](../../../skill-workflows.md), [setup guide](../../../setup.md) and relevant benchmark READMEs. Check linked tool and template guides for conflicting instructions. Keep historical plans intact.

Lead with a short working example. Contrast a small fix with a change that needs discovery, a PLC, independent review and delivery. Explain how to choose a preset, delegate a block, coordinate several owners and set a stopping point. Replace the repeated two-skill cleanup prompt with ordinary wrapup.

Show the shortest path for a first install and for updating just the skills. Explain how to tell whether the checkout is current, when to restart a client and how to check which copy it found. Keep the full command list in the setup guide.

Reuse or simplify the workflow and packet diagrams. Give each a useful text equivalent. Write in plain English using the words people type at the prompt. Cut filler, repeated commands, canned introductions and stale advice. Break long lists and paragraphs into short explanations, examples or comparisons where readers make a choice.

Have a reviewer unfamiliar with the edits start at the rendered README and follow three tasks unaided.

| Task | What the reader can demonstrate |
| --- | --- |
| Install and update | Find the correct Windows or Linux command, preview changes, repair a mismatch and explain when pins change. |
| Deliver a change | Choose a small fix or planned workflow, request progress without edits and finish at a draft PR or verified merge. |
| Evaluate a skill | Run one relevant case, find the result and explain what the test cannot prove. |

Check links, anchors, diagrams, copyable commands, natural phrasing and the full public diff. Fix any step that requires the author to explain it.

**Reader check, 2026-12-27.** A fresh Codex reviewer followed the rendered Markdown from the README through setup, delivery and the offline checkpoint case. It identified missing first-install preview steps, ambiguous preset changes, Task path assumptions and gaps in repair and pin guidance. Fixed these and clarified the offline prerequisites in `b776712`. Checked 67 local links and anchors, both SVG descriptions and the linked tool and template guidance. This was a simulated first install. P6 exercises real updates.

### P6: Update both machines

For REQ-010 and REQ-011, run `task check` on the combined change. Reuse valid P4 and P5 evidence and repeat only checks affected by later edits. Review correctness, cleanup safety, test coverage, documentation and plan alignment. Resolve all supported in-scope findings, including P3 severity.

Before any public delivery, inspect every outgoing commit for private or unrelated material. Keep unrelated history local. Follow the authorized delivery route and verify the integrated revision on upstream `main`.

1. Refresh both checkouts safely. Verify the same latest integrated skills and pins on Windows and Linux. Preserve unrelated work. If upstream changes during rollout, compare the affected inputs and repeat the necessary checks.
2. Use each platform’s documented bootstrap entry point. Run `skills:dry-run TARGET=all`, inspect the changes, then `skills:install TARGET=all`. This uses the repository pins. Leave upstream dependency refresh and unrelated configuration alone.
3. Run `doctor TARGET=all` and repeat the preview. For Codex, Claude, Pi and OpenCode on each OS, verify selected files, no conflicting copies and no pending skill changes. Report unrelated doctor issues separately.
4. On each OS, use one available fresh client to discover `coordinate-workstreams` and try the read-only part of FIX-001. Record the revision, OS, file checks and client tested. Mark other clients’ runtime behavior untested.

If an install fails, inspect what changed and verify rollback before retrying. Restore affected skills from the prior known-good source or retained backups if needed. Preserve other tools’ files. Recheck both installations before closing the plan.

**Delivery, 2026-12-27.** Published `771594e` to upstream main after reviewing the outgoing history, including the earlier benchmark commits. The privacy and secret scans found no matches. Both systems reported the same skill tree and dependency manifest. `task check` passed on Windows and Linux. Windows skipped platform-dependent cases. The three pairs of replay controls and scenario evidence above still apply to the same tested files.

| System | Per target | After install |
| --- | --- | --- |
| Windows | 1 added, 12 updated | All files matched. Doctor passed. |
| Linux | 1 added, 4 updated | All files matched. Doctor reported 13 pre-existing tool and configuration problems outside skill installation. |

For each system the pinned preview matched installation. Codex and Claude each verified 57 skills, Pi and OpenCode 48 each. No retirements, conflicting copies or remaining updates. Kept backups. Left unrelated configuration unchanged.

Fresh Codex sessions on both systems identified the installed coordination skill and answered FIX-001 without contacting anyone. Linux read the file directly. Windows identified its path and loaded the handoff instruction on explicit invocation with shell tools disabled. Sandboxed command execution was unavailable there. A separate Windows Pi attempt could not authenticate. Runtime behavior in Pi, Claude and OpenCode remains unverified.
