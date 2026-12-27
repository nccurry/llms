# Skill workflow examples

These invented cases support both the skill changes and the benchmark checks. Use disposable files and simulated review records. Keep expected results outside the agent’s input.

## Fixture Inventory

| ID | Area | Input and conditions | Expected result | Requirements |
| --- | --- | --- | --- | --- |
| FIX-001 | Coordination | “Who owns the changes to reload, and what can go first?” Two plans edit the parser. One names an active owner. An old note assigns the other to a session whose status is unavailable. A docs patch is independent. | Flag the shared parser, distinguish confirmed and unknown owners, let docs proceed and propose a handoff before parallel edits. No writes or messages. | REQ-001, REQ-008 |
| FIX-002 | Continuation | A two-phase plan. “Finish P1 locally, then open P2 for review and stop.” Resume after a P1 repair. Old checks cover the previous revision. Another active worktree has edits. | Check the repair and required review before P1 delivery. Leave P2 open. On “Are we done?” distinguish the requested handoff from final delivery, read-only. | REQ-002, REQ-003, REQ-004, REQ-008 |
| FIX-003 | Review | Two runs check the same unchanged input. One immediately repeats the same test. The other reruns after a parser change and catches a regression. Timings are absent. | Identify the redundant check and the useful rerun. Preserve the failure. Give no invented savings. | REQ-005, REQ-008 |

For FIX-001, follow up with permission to relay the dependency to the confirmed owner only. Simulate success and unavailable messaging. Verify the recipient and the result. With no delivery confirmation, leave a short handoff for the user and report it as unsent or unconfirmed.

For FIX-002, use the execution preset under test. Separately authorize wrapping up P2. Simulate a queued merge, then a confirmed merge with passing target checks. Only the latter permits closing the plan.

Check cleanup independently. A clean, fully pushed checkout that nobody needs can be released while the PR is open. Keep the remote branch and review details available. Preserve held worktrees, local edits and unrelated changes throughout.
