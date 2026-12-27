# Delivery and checks

## Selected Delivery

Deliver the shared skills, installer improvements, benchmarks and maintained guides together on `main`. Finish with verified installations on both systems. Keep private run output outside the repository.

## Phase Details

### P1: Establish the baseline

Fetch and inspect both histories. Preserve local work and combine the benchmark changes with the newer upstream cleanup rules before relying on either. Check both starting revisions are ancestors of the result. Recheck for newer changes when resuming.

1. Record the integrated starting revision. Check access to both machines and the supported agent clients. Compare `skills:list`, `skills:dry-run` and the skill section of `doctor` per target.
2. Use the [examples](FIXTURES.md) and the [P4 method](#p4-test-real-requests) to capture current behavior before changing the skills. Prove that the existing checker catches a known miss using the checkpoint controls.
3. Note which behaviors already pass. Preserve them and fix the gaps. Keep only a safe summary with the revision, environment, method, observed result and limits.

This establishes the comparison for REQ-001 through REQ-008 and the deployment baseline for REQ-010. P2 and P3 can then proceed independently. Coordinate changes to the installer’s skill list.

### P2: Make the handoffs work

Implement REQ-001 through REQ-005 following the [ownership table](SADD.md#choose-the-right-owner). Give `coordinate-workstreams` a short `SKILL.md` and matching `agents/openai.yaml`. Register it in [the installer](../../../../scripts/install_skills.py) and verify that the selected files include its dependencies on every target.

Walk through the three examples. Also check that a single MR question goes to MR review and a single status question needs no wider search. Try a changed delivery instruction mid-phase and an unavailable owner. Confirm the agent revisits affected checks and continues unrelated authorized work.

Review the existing audit selection and repeat limits against FIX-003. Keep required reviews and focused verification. Change audit guidance only for a demonstrated gap. Check that an explicit request for research followed by a proposal stops before editing and that a dependency review leaves pins alone. Reuse working guidance.

Run `task skills:validate` and the affected workflow replays. Verify the changed instructions and the observed effects separately.

### P3: Simplify skill maintenance

For REQ-006 and REQ-007, refine the existing text output and platform-specific repair hints in [setup](../../../../scripts/manage_agent_tools.py) and [installation](../../../../scripts/install_skills.py). Keep JSON usable without parsing human messages. Avoid adding a new command.

Use [installer tests](../../../../tests/test_install_skills.py) and [setup tests](../../../../tests/test_agent_setup.py) with temporary targets. Change only a supporting file, remove one skill and create a conflicting second copy. Check each diagnosis and its suggested fix. Cover a missing source cache, locally modified checkout and unavailable revision.

Compare the preview with the resulting actions. Verify unchanged skill files stay untouched, failed writes restore prior contents and a repeat install changes no managed skill. Run `task test:tooling` on Windows and Linux. Preserve target-specific selections and existing external pins.

### P4: Test real requests

Use the P1 baseline, P2 skills and P3 installation path. Extend the [existing benchmarks](../../../../bench/Taskfile.yml) only where needed for REQ-008. Keep live runs on demand. Start with the [checkpoint](../../../../bench/checkpoint/README.md), [execution](../../../../bench/execution/README.md) and [review](../../../../bench/mr/README.md) cases.

**Selection.** Add a repeatable recipe beside the existing cases. Use a fresh Codex session per prompt and version with a disposable skill installation. Verify the advertised paths and contents belong to the version under test. A stale copy invalidates the comparison. Give the agent only the starting facts and request.

| Request | Expected selection | Expected behavior |
| --- | --- | --- |
| FIX-001 | `coordinate-workstreams` on the candidate | Identify the overlap and uncertainty without contacting anyone. |
| “Are we done here?” with FIX-002 at review | `plc-checkpoint` | Report the open review without edits. |
| “Which PR should merge first?” with B based on A | `plc-mr-review` | Explain why A precedes B. Leave both alone. |
| “What is the file extension of README.md?” | No PLC workflow | Answer directly. |

Use observed skill reads for selection. Mark missing visibility unknown. If needed, name the skill in a separate trial to isolate a selection miss from a bad procedure.

**Behavior.** Reuse the supplied-instruction runs for explicit workflows. The execution replay ends at the first P2 edit. Finish FIX-002 manually in a disposable checkout with simulated review records. Check files, refs, actions and ordering. Use a known good run, a completed miss and a setup failure to prove the scorer distinguishes the three. Inspect human-review results even when the wrapper exits successfully.

Compare the same prompts, fixture, model, effort, tools and client version against the baseline. Record source and skill revisions. Revisit unexpected misses with a fresh run and retain both results. Fix reproducible in-scope failures before acceptance. Show case-level results and limitations. Avoid aggregate scores or a new evaluation service.

### P5: Rewrite the user guides

For REQ-009 and REQ-011, follow the verified paths from P2 through P4. Edit the [README](../../../../README.md), [workflow guide](../../../skill-workflows.md), [setup guide](../../../setup.md) and relevant benchmark READMEs. Check linked tool and template guides for conflicting instructions. Keep historical plans intact.

Lead with a short working example. Show when a small fix can skip planning and when discovery, a PLC, independent review and delivery help. Explain how to choose a preset, delegate a block, coordinate several owners and set a stopping point. Replace the repeated two-skill cleanup prompt with ordinary wrapup.

Reuse or simplify the workflow and packet diagrams. Give each a useful text equivalent. Write in plain English using the words people type at the prompt. Cut filler, repeated commands, canned introductions and stale advice. Break long lists and paragraphs into short explanations, examples or comparisons where readers make a choice.

Have a reviewer unfamiliar with the edits start at the rendered README and follow three tasks unaided.

| Task | What the reader can demonstrate |
| --- | --- |
| Install and update | Find the correct Windows or Linux command, preview changes, repair a mismatch and explain when pins change. |
| Deliver a change | Choose a small fix or planned workflow, request progress without edits and finish at a draft PR or verified merge. |
| Evaluate a skill | Run one relevant case, find the result and explain what the test cannot prove. |

Check links, anchors, diagrams, copyable commands, natural phrasing and the full public diff. Fix any step that requires the author to explain it.

### P6: Update both machines

For REQ-010 and REQ-011, verify the combined change with `task check`, the affected benchmark checks and the P5 walkthrough. Review correctness, cleanup safety, test coverage, documentation and plan alignment. Resolve all supported in-scope findings, including P3 severity. Confirm the delivered revision on the upstream branch.

1. Refresh both checkouts safely. Verify the same latest integrated skills and pins on Windows and Linux. Preserve unrelated work. If upstream changes during rollout, compare the affected inputs and repeat the necessary checks.
2. Use each platform’s documented bootstrap entry point. Run `skills:dry-run TARGET=all`, inspect the changes, then `skills:install TARGET=all`. This uses the repository pins. Leave upstream dependency refresh and unrelated configuration alone.
3. Run `doctor TARGET=all` and repeat the preview. For Codex, Claude, Pi and OpenCode on each OS, verify selected files, no conflicting copies and no pending skill changes. Report unrelated doctor issues separately.
4. On each OS, use an available fresh client to verify discovery and a harmless read-only request. Record the revision, OS, file checks and client tested. Mark other clients’ runtime behavior untested. No new client or subscription is required.

If an install fails, inspect what changed and verify rollback before retrying. Restore affected skills from the prior known-good source or retained backups if needed. Preserve other tools’ files. Recheck both installations before closing the plan.
