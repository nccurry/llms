---
name: plc-execution
disable-model-invocation: true
description: "Execute selected PLC work when called as $plc-execution or by a managed PLC execution skill. Supports isolated children, strict audits, and direct or MR integration."
---

# PLC Execution

## Invocation and selected work

Use only when the user calls `$plc-execution` or requests a monitored or
manager-and-worker PLC execution skill that delegates to this workflow.

Execute the named PLC, phases, sub-phases, related phases, or concrete block.
A user-defined block is the scope even if it crosses phase boundaries. Phase
names mentioned as context do not expand that block. Locate the PLC from the
request and repository; ask when the selected scope cannot be established or
materially conflicts with it. Use `plc-planning` to create or repair the packet.
Discovery can run within an existing PLC.
For read-only discovery, inspect the selected packet and source in place.
Return the findings and proposed checks without entering the implementation,
worktree setup, or integration steps.

Before dispatch, read [plain-english](../plain-english/SKILL.md),
[design-for-change](../design-for-change/SKILL.md), and
[verify-before-claiming](../verify-before-claiming/SKILL.md). Resolve their absolute
paths. Give every child those paths and explicit load instructions; inherited
context is not proof that it read them. Report missing dependencies before
assigning affected work.

## Scope changes and planning documents

Preserve the document's readable structure when updating it. Put new results
in their owning evidence section, retain prior facts and limits, and split
growing explanations into descriptive subsections. Follow the shared
[writing guidance](../plc-planning/references/writing.md); keep generic
workflow instructions in skills rather than copying them into packets.


Record the selected requirement IDs and exit criteria in the plan's Current
Work (`Selected work`) before execution. State where delivery stops for
the whole assignment or for each item if the goals differ. For example,
one MR may need to merge while another stays open for review.
For a block of phases, keep the selected preset, checks and stop conditions
with that scope. On resume, reconcile them with the latest instructions
and actual delivery. Continue through authorized phases as their prerequisites
pass. A phase boundary alone needs no new prompt. Pause affected work at
a requested review, an unresolved decision or a failed acceptance check.
Before adding work, consider reuse, deletion, or a narrower deliverable that meets the approved
outcome. Discoveries do not add requirements or phases by themselves.
Significant expansion includes new deliverables, phases for additional work,
unapproved contract or architecture changes, or a materially larger total effort,
including small additions that accumulate. Check existing authorization first.
If it does not cover the expansion, explain the proposed work, why it is needed,
its effect on delivery, and alternatives; obtain user approval before adopting
or implementing it. Continue independent authorized work while waiting. Routine
implementation choices and repairs within approved scope remain authorized.

When the user changes direction, update the work list and tell affected
children what changed before accepting their work. Revisit the dependencies,
checks, and earlier results the change affects.

Keep planning documents coherent for the next agent. Update affected sections
in place, preserve stable requirement IDs and decision rationale, and reconcile
superseded or contradictory instructions across the packet. On every plan
update, follow `plc-planning`'s
[Growing a packet](../plc-planning/references/packet-files.md#growing-a-packet) rule: when a
trigger in its [Adding files](../plc-planning/references/packet-files.md#adding-files) rule
holds for a file the plan lacks, add that file. For a scope change, apply
`plc-planning`'s [independent review rule](../plc-planning/SKILL.md#independent-review).
Requirements and design describe approved behavior and adopted decisions.
Keep current status, remaining work, and concise validation evidence in the
plan's Current Work, its Phases table and the sections that own them. Record each result once and link
to it elsewhere; do not restate the skill's general workflow in the packet. Keep raw logs,
repeated handoffs, abandoned attempts, and session narration out of requirements and
design. A new reader must be able to identify approved scope, current design,
and remaining work without reconstructing the conversation. Record a proposal
that would add scope as an `Open question:` line, as `plc-planning`'s
[Adding files](../plc-planning/references/packet-files.md#adding-files) rule says, and label any
other pending proposal as unapproved; do not silently weaken or defer
requirements to match delivered code. Update the plan's Current Work block,
its `## Phases` rows, and its `## Log` with the rewrite rules in
`plc-checkpoint`'s "Rewrite Current Work" step. Preserve repository-specific
locations. Do not append successive checkpoints or keep superseded
instructions as current directions.

Useful implementation notes belong in the packet and must be committed
with the work. Group related code, tests, repairs, and records into logical
commits; a child handoff or phase-state update does not require a separate
record-only commit or push. Delete temporary notes when no longer useful.
Keep raw receipts
only while needed for current acceptance or recovery; after merge or checkout
closure they may be discarded without an archive. Never use an ignored output
directory as the only home for implementation decisions or remaining work.

## Prepare the work and integration

Read root/scoped `AGENTS.md` and `CLAUDE.md` files that exist, selected PLC files,
source, and relevant product and design documentation. Use discovery
evidence to interpret the selected outcome. When the current source or a
check exposes a material weakness in the plan, explain the consequence and
recommend a viable alternative under the scope-change rule above.
At setup and on resume, check whether directions found in old plans, TODOs,
or tickets still apply to the selected requirements. Use the current plan and
source to check relevance. Treat unrelated discoveries as follow-ups and
continue the selected work.

For a shared contract or an unexpected failure that calls the design into
question, search active plans by behavior or code name beyond the listed
dependencies. Check the owning decision against current code and test results
before reopening a settled question.

In implementation and repair assignments, pass along the relevant agreed
behavior and why it matters. Link to the decision when available, especially
when it explains an intentional exception or a rejected alternative.

Make one work list, in the session's task list rather than a plan file,
containing each selected block, prerequisites, owner, files,
behavior, design goals, tests, audits, exit criteria, and readiness. Run a block
only after its prerequisites pass. Discovery may precede a prerequisite when it
cannot alter that prerequisite. Verify the needed capability in source or
runtime evidence; a sibling packet's approval alone is insufficient. For shared
work, assign one owner to each integrated acceptance obligation and let children
prove their contributions. Name the authoritative contract and the accepted
decision or revision consumers follow; do not require a whole sibling PLC when
only one delivered capability is needed. For difficult hardware, performance,
or platform qualification, prove the checking method early on a representative
case and a known failure.

Keep a completion map: for each selected requirement and named design goal,
its existing PLC ID, owner, proving check or review, and the phase state word
from `plc-planning`'s [word list](../plc-planning/references/shared-format.md#words) for the
phase that delivers it. The map lives in the README's `## Phases` table and
Current Work block, or the repository's equivalent work list; do not create
a second durable plan. Track one-off requests such as investigations and
measurements in the session work list unless they change the plan.
Update the map after each child merge, at phase close, and
before finishing, so a later session or `plc-checkpoint` starts from current
state. Record each result once with requirement/check ID, tested source
(including relevant uncommitted changes), date, relevant dependencies,
platform/backend and configuration, exact method, expected and actual
results, and material limits. Link to existing methods and evidence stores
where sufficient. Record audit scope, base, and verdict as evidence, not an
uninspected shell command.

Run focused checks during implementation and broader checks at meaningful
integration/delivery boundaries. Before repeating a check or review, explain
why the earlier evidence no longer suffices. Required CI and post-merge
checks still apply. If a check fails, keep affected work open and continue
independent authorized work. When
only a required evidence record is missing, reconcile valid results into it;
repeat execution only for missing, insufficient, or invalidated evidence.
Required reviews, checks, and records cannot be waived by this rule.

Before creating a checkout for an assignment or retry, inspect its existing
ownership lane. Resume its clean checkout on the same branch when it represents
the intended source and no other agent is using it. For read-only inspection,
use an existing exact tree with its owner's agreement; coordinate any check
that writes build output. Create another checkout when distinct revisions or
concurrent writers need isolation. Never switch an unrelated checkout or reuse
a folder for a different branch.

Choose and record the integration route, target branch, worktree, and base
before dispatch. For remote delivery, check the
[merge policy](../plc-mr-review/references/merge-policy.md) before choosing
between direct and MR integration. Follow the user's choice, then established repository/session
conventions. Ask if a material integration choice remains unresolved.
When starting a new integration from main, the parent runs
[Sync main](../plc-feature-start/SKILL.md#sync-main) once before creating
worktrees. Each child starts from its assigned integration commit.
Distinguish temporary integration from the final delivery branch and record
whether final delivery is local or remote before selecting its cleanup proof ref.

- Direct integration: the parent merges child branches into the chosen target.
- MR/PR integration: branches receive host review and CI. Read
  [the MR procedure](references/merge-request-integration.md) when this route
  applies, including its review, comment-resolution, and CI gates. When you
  open an MR for a phase, consider adding its row and the description's
  `Plan:` line, as `plc-planning`'s
  [Merge requests](../plc-planning/references/shared-format.md#merge-requests) rule suggests.

Prefer a separate non-default integration branch/worktree for isolation. Use
`main`, another default branch, or the source checkout only when the user chose
it as the clean target. Do not alter or stash a dirty user checkout.

If the packet moves between checkouts, [hand off any local draft](../clean-stale-worktrees/references/cleanup-check.md#hand-off-a-local-plan)
before editing the destination copy.

Before final-target integration, use the applicable parts of
[integration safety](references/integration-safety.md) for concurrent updates,
combined-source verification, platform evidence, or existing failures.

Locate `audit-codebase` and its required specialists before dispatch. For MR
work, verify authenticated host tools can read reviews and CI. Missing required
tools leave the dependent step incomplete; continue independent work.

## Children and worktrees

Assign at least one implementation or discovery child. Give a tightly coupled
block one implementation owner. Add parallel writers only when they have
separate ownership, settled interfaces, and checks that can prove each
contribution independently. Give a shared blocker one owner before splitting
the work it blocks.

The parent creates and checks each child worktree; spawning may reuse the
caller folder. Use a distinct branch and a new folder under the PLC's campaign
folder per [worktree layout](../plc-feature-start/references/worktree-layout.md);
never reuse a folder for another branch. Record the immutable base and read
status in that exact checkout:

```text
git worktree add -b <child-branch> <absolute-child-path> <integration-commit>
git -C <absolute-child-path> status --short --branch
```

Read [the child assignment requirements](references/child-assignment.md) before
dispatch. Include the absolute worktree and skill paths, scope, prerequisites,
acceptance, ownership, integration route, check plan, reporting requirements,
and authorization limits. Children do not spawn agents: the parent owns all
implementation and audit delegation.

Children edit only their assigned checkout and files, run focused checks,
request audit of stabilized work, fix supported findings, and deliver a clean
commit with current evidence. At handoff, each child identifies which assigned
PLC requirements its checks prove and which remain open. Children do not
merge/rebase shared branches. Pushes and MR creation require the assigned
authorized route.

## Strict independent audits

After a meaningful block, the implementation child pauses edits and requests
review from the parent with its exact base, revision/diff, and evidence. The
parent follows `audit-codebase` for specialist selection and reviewer dispatch.
Give implementation children time to yield slots. Inspect the combined diff
after meaningful integration or at a work-item boundary; reuse valid handoff audit evidence and
apply `audit-codebase`'s repeat-audit limits before dispatching reviewers again.

A discovery-only task or tiny no-code edit can wait for the next meaningful
block; group related small corrections and record the reason.

Fix every supported actionable in-scope finding, including P3. The parent owns
the ledger, deduplication, evidence checks, fix ownership, and expensive tests.
The assigned writer makes repairs after reviewers finish. Inspect repair diffs
and run affected checks against stabilized changes; repeat specialist review
only under `audit-codebase`'s limits and preserve unaffected evidence.
Only `PASS` permits integration. `REWORK REQUIRED`, `INCOMPLETE`, or recorded
in-scope follow-ups do not satisfy strict acceptance.
A user's explicit bounded integration exception can permit only its named
merge under [integration safety](references/integration-safety.md); retain the
actual failed/incomplete verdict and unresolved acceptance.

Read `git status --short` in the exact worktree at each handoff/integration.
Source review, passing CI, and a child's report are distinct evidence; none
replaces parent inspection of the delivered diff and relevant surrounding code.

## Parent review and phase close

Read [the parent review requirements](references/parent-review.md) before the
first delivery. Verify checks against the actual child commit in its checkout
before integration; tests on the old integration tree do not prove that change.
Verify the child combined with the current target before its final-target merge.
Reuse a checked child/integration tree when it already represents that source;
prepare an isolated combined candidate when needed. Integrate one child at a
time; afterward verify the delivered tree and required post-merge checks.

Before accepting a work item or dependency group into its final target, using
the prepared combined source:

1. Run its required checks against the combined integration tree.
2. Establish the combined strict audit verdict using valid existing evidence,
   running initial or justified repeat reviews under `audit-codebase`'s limits.
   For UI changes inspect the rendered behavior against the design goals.
3. Assign any needed repair to a child based on the latest integration commit;
   review and verify it before accepting it.
4. Reconcile handoffs and the completion map with current source, the user
   request, and the selected PLC requirements. Every selected requirement
   needs an owner and current proof. Verify behavior that depends on multiple
   contributions on the combined tree. At each phase or dependency group
   boundary, check whether the combined result still serves
   the approved goal. Flag gaps, assumptions that no longer hold, or planned
   work that no longer adds value. Apply the scope rules before changing course.
5. Update PLC results only after their checks pass. Mark a phase Verified
   only after it is Merged into the final target and the checks for all its
   requirements passed on the merged code, even if the selected block was
   smaller.

## Cleanup at each delivery

The parent owns cleanup, including after a child exits or is replaced. This
workflow authorizes removal of expired task-owned output and eligible temporary
local checkouts and branches it creates, unless the user asks to keep them.
Apply that authorization without another cleanup question; it does not cover
unrelated work, remote branches, or final integration.

Before creating the first checkout, read the
[cleanup procedure](references/worktree-cleanup.md) and
[worktree layout](../plc-feature-start/references/worktree-layout.md).
Record task-owned build/output paths in the existing work record when created
or assigned, before expensive builds start: absolute path, owner, purpose, and
release condition. Include custom targets outside the campaign. Shared caches
remain outside task cleanup; record shared use as a dependency, not ownership.

After accepting a child contribution, after delivery, before creating a
successor checkout, and before finishing:

1. Obtain the child's explicit checkout release and identify remaining files,
   processes, and checks that need it. Stop assigning work there once released.
2. Reconcile actual campaign registrations and disk folders with the existing
   work record. Account for predecessors and detached/review copies; do not
   drop a row while its checkout remains on disk.
3. Remove eligible released checkouts and expired task-owned build output now,
   following the cleanup procedure. Decide branch retention separately. An
   open MR, failed check, or retained source does not retain all build output.
4. Verify removals against Git and disk. For each remaining checkout or output
   dependency, record its path, owner, specific active use, and release
   condition. Report unresolved ownership or access without guessing.

Use the existing [report helper and cleanup check](../clean-stale-worktrees/references/cleanup-check.md)
to collect facts and verify results. Keep source acceptance separate from
resource cleanup: accepted code can proceed, but pending cleanup stays visible
and must be revisited at the next delivery. Do not call cleanup complete from
a clean Git status or a child handoff alone.

## Resolve decisions without needless interruptions

Inspect the PLC, source, project conventions, and existing user authorization
before raising a question. Make routine reversible implementation choices
within those constraints; unfamiliarity or several reasonable options alone
does not require user input.

A child brings unresolved facts/options to the parent and pauses only dependent
work. The parent resolves implementation details and asks the user only when
the remaining choice materially affects:

- Requirements or acceptance, including a consequential conflict between the
  PLC and current behavior.
- Public contracts, stored data, migrations, security, or architectural
  boundaries beyond what was authorized.
- Scope, integration authorization, or a recovery step that risks user work.
- A genuine product/design tradeoff or required validation that cannot safely
  be satisfied within the current task.

Continue independent work while waiting. Explain the concrete consequence and
ask a focused question; do not ask again about an already settled choice.
Record an answer in the affected PLC sections when it changes requirements,
design, or acceptance, following the document-maintenance rule above.

Discovery may trace code, run checks, and make a small reversible experiment in
its own checkout. Separate facts, options, and experiments in its report. Do
not integrate an experiment that commits the user to a material unanswered
product, contract, data, security, or architecture choice.

## Finish

Close the selected work when its approved requirements and required acceptance
checks pass, authorized delivery is verified, and cleanup is completed or each
retained checkout is accounted for under the cleanup rules. Leave unselected
phases open. Record optional discoveries separately as outside-scope follow-ups;
they do not extend this run or reopen completed work without user authorization.
New evidence that an existing requirement fails does reopen its acceptance
while the plan is open; for a completed plan, `plc-planning`'s
[Ending a packet](../plc-planning/references/shared-format.md#ending-a-packet) rule applies.
If a genuine acceptance blocker needs significant extra scope, report the
blocker and request a decision; keep that requirement open while waiting.

Write assignments, notes, and reports in plain English using existing product
names. Show representative behavior/command/config examples when they help the
user assess the result.

Lead with what reached the requested stopping point, what still needs
verification or delivery, and any decision the user needs to make.
Report selected work and prerequisites, integration route, child branches and
commits, actual models when prescribed, MR/PRs, audit and check evidence, and
completion-map states. Preserve every open requirement, decision, and missing
check. Final target integration requires existing user authorization and all
required reviews, tests, audits, and CI, except as explicitly authorized by a
bounded exception recorded under [integration safety](references/integration-safety.md).
Include cleanup proof, verified directory/registration and branch removal, and
every retained checkout with its owner and reason. Cleanup still pending must
remain visible even when implementation is complete.
