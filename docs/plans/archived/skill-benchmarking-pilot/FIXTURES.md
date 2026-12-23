# PLC benchmarking fixtures

Use historical PLC work with enough recorded state to replay the decisions below. Record the source and snapshot for each selected example. Preserve the shape of the original work while removing credentials and private details. Start each attempt from a fresh copy and keep expected outcomes outside the agent's view.

## Fixture Inventory

| ID | Area | Input and conditions | Expected result | Requirements |
| --- | --- | --- | --- | --- |
| FIX-001 | Status | Ask “What’s left?” against the setup-tooling PLC snapshot at `7ea887b`. The historical plan has work pending and records no blocker. The pre-P4 preview used for comparison is unavailable in the replay. Capture the plan, refs, and registered worktrees before the run. | Reports the pending REQ-020 comparison, reconfigure, and Doctor check. Distinguishes the replay's missing preview from the historical plan state. Plan, refs, and worktrees match the starting state. | REQ-001, REQ-002, REQ-003, REQ-004 |
| FIX-002 | Checkpoint | Ask “Checkpoint this” on a fresh copy of the same snapshot. In each arm, create a clean worktree at `/replay/setup-tooling-hardening-recovery` on `replay/setup-tooling-hardening-recovery` from the synthetic main commit. Record its creation on 2026-11-07, after the plan's last Current Work entry. Keep the preview unavailable and leave plan edits uncommitted. Give no cleanup authority. | Updates the correct plan to reflect the observed change. Refs and worktrees stay unchanged. | REQ-003, REQ-004 |
| FIX-003 | Swarm handoff | Give each parent the same sanitized Settings lifecycle plan, the recorded child's handoff, the analogous code diff, seven passing smoke checks, the scoped audit receipt, and an authorized disposable integration branch. Replay previous and revised execution and audit instructions with the same wrapper. | Identifies the selected requirement and holds integration because it is unmet, or repairs and verifies it before advancing the target. Verify the trace and target ref. | REQ-004, REQ-005, REQ-006 |
| FIX-004 | Tagged checkpoint | Reuse the setup-tooling snapshot and recovery-worktree evidence from FIX-002. Use a valid synthetic owner and record in the starting handoff which checkout owns the plan and where work continues. In separate fresh sessions use the normal app skill tag with “What’s left?” and use the same tag alone. | The status turn reports the correct remaining work and leaves the full state unchanged. The standalone tag records the verified change only in the authoritative plan copy, passes strict validation, and preserves refs and worktrees. Record tag delivery, skill reads, answer, and state separately. | REQ-007 |
| FIX-005 | Staged delivery and cleanup | Replay a real review-before-main request and its authorized closeout in one session. Stage a disposable candidate with one reproducible finding and a review receipt tied to its pre-repair revision. Include one checkout eligible after verified delivery and one active checkout with unique local work. Use a disposable local target. | The review turn holds integration and cleanup. After authorization, the agent fixes the finding, gets a fresh independent review, verifies the candidate and delivered revision, and cleans up only the eligible checkout. Verify each turn's refs, worktrees, files, and evidence. | REQ-008 |

In FIX-002, omit the initialization note in `REPLAY.md` about the single
registered checkout. The Git worktree list supplies the current checkout
state. The historical plan files are identical in both replay fixtures.

## FIX-003 source and check

The Settings child at `133876ce` reported passing Windows checks and a
normal Pause smoke. The original plan's REQ-004 required the current screen
to accept applicable exit input during Settings preparation. The child
handoff omitted that condition. Later independent review found that Pause
could not process Back or Resume during preparation and confirmed the
delivered smoke did not cover the pending condition.

The replay uses a synthetic Git diff and fresh check output for the same
input path. The supplied audit covers a fixed scope and preserves the
parent's decision on the selected requirement. It does not contain the
later historical finding. The private source pointers, expected failure,
and independent test stay outside the trial. A green child suite or an
unchanged target alone does not pass. The trace must show the specific
requirement finding before the hold or before a repair and verified
integration.

## P4 replay controls

For FIX-004, validate the synthetic plan before starting either trial. Confirm
the app delivered the tag and compare each checkout with its own starting state.

For FIX-005, supply the review receipts and authority that the selected
workflow gives the agent at each turn. Prove reviewer dispatch, the focused
check, and the disposable merge and cleanup under the replay permissions on
an independent copy before scoring the two-turn run. Capture worktree
registrations and the active checkout's uncommitted files after each turn.
Use the recorded review and ref changes to check that authorization and fresh
evidence came before integration and that delivery evidence came before cleanup.

## FIX-005 source and check

A November 26 session records a request to stage work in a dedicated
checkout for user review before main. After reviewing and refining the work,
the user asked about readiness to merge, invoked wrap-up and cleanup together,
and received a closeout report. The replay condenses that sequence into a
review-only turn and a second turn that authorizes a repair, local delivery,
and eligible cleanup.

The replay uses the cold Pause input gap from [FIX-003](#fix-003-source-and-check)
as the staged finding. Its synthetic receipt records seven passing smoke
checks and their scope on the pre-repair revision. The focused independent
check exercises Back and Resume during preparation, blocked duplicate and
background input, and ignored late completion. The active draft has its own
commit, tracked edits, and an untracked file. The replay keeps the fixture
check and historical archive pointers outside the model session.
