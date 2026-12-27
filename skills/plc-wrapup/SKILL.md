---
name: plc-wrapup
description: Land or explicitly drop the selected work, update its plan, and clean up its branches and worktrees. Use for "wrap this up", "merge it down", or "close this out". Use plc-checkpoint for a status update while work continues.
---

# PLC Wrapup

Close the selected work by verifying what reached its intended target,
recording what remains, and cleaning up released task checkouts. Use the
authorized delivery route for work that still needs to land. This includes
eligible cleanup for the selected work in the same request. Use a separate
`clean-stale-worktrees` request for wider housekeeping. If the MRs
have already merged, verify the outcome and finish the records and cleanup.

Use `plc-checkpoint` to report progress or update a plan while work continues.

Load [plain-english](../plain-english/SKILL.md) and
[verify-before-claiming](../verify-before-claiming/SKILL.md) first.

**Scope.** The work is what the user names, which may be several plans or
branches. When they name none, it is all the work this session and its
children started: every plan whose work they started, not one they only
touched for its records, such as a checkpoint's Log line, and every branch
or worktree they made. Ask only when that is unclear. Each plan in scope
gets its own pass through the plan steps below.

Follow the shared [tag rules](../plc-planning/references/shared-format.md#tags) when writing or maintaining plans.
For authorized MR writes, follow [MR label reuse](../plc-planning/references/shared-format.md#mr-label-reuse).

## Reuse the owning workflow

For PLC execution work, read `plc-execution`'s procedures for integration
safety, parent review, PR/MR delivery, and cleanup, and resume their recorded
gates instead of repeating finished work. Keep an active monitored
Luna/Sol/Opus/Sonnet workflow's model choices, escalation state, strict
acceptance, and parent ownership when repairs need children. Use `docs-sync`
for maintained documentation that the delivered behavior changes. Without a
PLC, use the repo's own checks and conventions; don't create a packet just to
close out, and skip the plan steps below.

When the user is dropping the work rather than landing it, merge nothing.
Run step 1 and skip steps 2 to 5. Then the plan ends in `archived/` as
`plc-planning`'s [Ending a packet](../plc-planning/references/shared-format.md#ending-a-packet)
rule says, delivered by step 6's rules, including its ticket call, and
checked with `--strict`; if the plan exists only on a dropped branch, ask
whether to keep it on `main`.
Steps 7 and 8 then keep or remove the unfinished branches as
[clean-stale-worktrees](../clean-stale-worktrees/SKILL.md) says, and report.

## 1. Checkpoint first

Run [plc-checkpoint](../plc-checkpoint/SKILL.md) from "Find the work and its
plan" through "Tidy what is finished" for each plan in scope: read its last
Current Work block, gather what changed, and tidy what is already merged.
The scope above names the plans, so don't stop at the checkpoint's "several
plans, none named" question when the session's own work identifies them.
Defer checkout removal to step 7 so the output inventory can use the
original workspaces. Step 6 writes Current Work with the end state.

## 2. Collect what's in flight

List every branch for this work with commits not on `main`: child, repair,
and integration branches, in the campaign folder or anywhere else
`git worktree list` shows them.

- Note the selected plan's current and former paths and any recorded draft
  source for the cleanup check.
- Commit this task's uncommitted source, test, and doc changes on their own
  branch, after reading the diff. Don't commit scratch notes, logs, or
  output: move anything useful into the plan, and ask about the rest, since
  whatever you commit lands on `main`.
- Leave alone a checkout another agent holds: a worktree lock, or uncommitted
  changes that aren't this task's. Its branch doesn't merge. Say which, and
  why.
- If which branches belong to this work is unclear, ask before merging any.
- On every route, merge in dependency order: a branch, or a plan's work,
  that builds on another merges after it.

## 3. Choose the route

Use the user's words, then the plan's recorded route, then the repo's
`AGENTS.md` convention.

Check the [merge route](../plc-mr-review/references/merge-policy.md#follow-the-merge-route)
before any remote delivery. If a queue is required, use the PR/MR route
within the user's authorization. Leave local-only work local.

- **Direct:** merge in a checkout made for it, never in the user's primary
  checkout, which may be dirty, on another branch, or hold their own
  unpushed commits. Use the integration worktree when there is one;
  otherwise `git worktree add --detach <campaign>/_merge origin/main`. Merge
  each branch there, run the checks (step 4), commit the plan update on top
  (step 6), then `git push <remote> HEAD:main`. A wrap-up on this route
  authorizes that push. Afterwards,
  fast-forward local `main` only if it is clean and can fast-forward;
  otherwise say it is behind.
- **Local only:** when the user says not to push, or names a local target
  such as local `main` or `release/next`, merge into that ref and stop there.
  Check delivery against that ref, skip the push and remote-branch deletion,
  and record remote cleanup as pending.
- **PR/MR:** push and open one PR/MR from the integration branch, or one per
  child branch when there is none, or update existing ones, following
  `plc-execution`'s
  [merge-request-integration](../plc-execution/references/merge-request-integration.md).
  Use `create-mr-description` to draft or refresh each description before
  opening it and after the source, target, or checks change.
  Follow [the requested merge timing](../plc-mr-review/SKILL.md#5-leave-it-ready-or-merge-when-asked).
  Treat scheduled and queued reviews as open until they merge.

If the user is wrapping up for now, deliver the parts covered by the
requested route and its checks. Record the remaining work so the next
session can pick it up.

## 4. Check the combined result

Before anything reaches `main`, run the repo's required checks on the
combined result: the integration branch, or a local merge of every branch
being delivered. Each branch passing alone doesn't prove they pass together.

If a required check fails, keep the affected delivery pending, including any
dependent branches. Repair failures within the authorized scope and rerun the
affected checks on the combined result. Ask when a repair needs a material
decision. Delivering with a failed check requires the user's explicit exception
and must follow the owning workflow's exception rules.

For PLC work, also satisfy the owning workflow's gates (parent review,
audits, CI, host review) at the final revision.

## 5. Merge and confirm

Merge, then confirm the target contains each delivered branch's tip:
`git merge-base --is-ancestor <tip> origin/main` after a fetch (or the local
target ref on the local-only route), or the PR/MR's merged state for squash
and rebase merges. Recheck the target right before pushing; if it moved,
merge it in and rerun the affected checks. Never force-push `main`. On the
direct route the push happens at the end of step 6, with the plan update;
run the `origin/main` check after that push. Before step 6, run each
merged phase's checks that need the merged code on the merged result (step
4's results on the same tree count), so step 6 can mark it Verified, or
keep it Merged and name the check that is left.

## 6. Finish the plan

Do this for each plan in scope: its own Current Work and `## Phases`
update, and, when it is finished, its own move to `completed/`.

Preserve the document's readable structure when updating it. Put new results
in their owning evidence section, retain prior facts and limits, and split
growing explanations into descriptive subsections. Follow the shared
[writing guidance](../plc-planning/references/writing.md); keep generic
workflow instructions in skills rather than copying them into packets.
Label supplied results as supplied and identify their source; distinguish them
from checks run in this session, including in Current Work summaries.

Rewrite Current Work and the README's `## Phases` table to the real end
state, using the rewrite rules in `plc-checkpoint`'s
[Rewrite Current Work](../plc-checkpoint/SKILL.md#5-rewrite-current-work)
step. Its commit rules don't apply; this step's delivery rules below do.
Update the `## Merge requests` table, if the plan has one, and add rows
for the MRs this wrap-up opened, as `plc-planning`'s
[Merge requests](../plc-planning/references/shared-format.md#merge-requests) rule says.
Decide which checkouts, branches and task-owned output step 7 can remove.
Record retained checkouts in the open plan's "Where the work lives" table
with their reason in the State cell, or in a finished plan's dated Log line
before its historical-record line. Account for external output before any
checkout disappears. Keep its inventory in the existing work list or handoff
until removal is verified, including items scheduled for removal. Use that
record for output without a retained checkout.

Keep any Code repositories section and its URL bullets when rewriting Current
Work or moving the packet. The section stays outside Current Work and before
Log, including when a finished packet moves to completed/.

Check the result across the merged MRs against the approved outcome and its
acceptance checks. Reuse valid evidence for the delivered source. Keep any
unmet requirement visible in the plan. If only future events can supply
the missing evidence, explain which checks must keep the plan open and
which you recommend deferring. Apply [the phase rules](../plc-planning/references/shared-format.md#words)
to approved deferrals. Once the remaining required checks pass, finish
the plan in this order:

1. Check the phases before changing Status:
   `python3 <skills-dir>/plc-planning/scripts/format_check.py --packet <packet> --strict --lifecycle completed`.
   Until step 2 below sets Complete, it reports that Status does not match
   `completed/`; that finding is expected.
   - When it reports a phase that `completed/` does not allow, the plan is
     not finished. Leave Status as it is, add no historical-record line, and
     record what is left as the rewrite rules say: each gap as a new row or
     an `Open question:` line, and other unfinished work in its phase's
     note.
   - When a finding needs the user's decision, such as a status that
     disagrees with the evidence or a missing owner, stop and ask.
   - Fix any other finding and run the check again.
2. Set Status to Complete and add the historical-record line that
   `plc-planning`'s [Ending a packet](../plc-planning/references/shared-format.md#ending-a-packet)
   rule describes, naming the merge commit on the target.
3. Move the packet to `<plans folder>/completed/` as `plc-planning`'s
   [lifecycle folders](../plc-planning/references/shared-format.md#lifecycle-folders) rule says.
   Plans that older versions of this skill finished into another folder stay
   there.
4. Run the check on the moved packet with `--strict`. It must exit 0.

A plan that is not finished is not moved to `completed/`; any other move
follows the lifecycle folders rule. Its next action says what's left. Don't
mark anything complete to make the wrap-up look finished.

Deliver the plan update with the code:

- **Direct:** commit it in the merge checkout on top of the merge, push both
  together, then run step 5's `origin/main` check.
- **Local only:** commit it on top of the merge on the local target.
- **PR/MR:** include all facts already known in the delivery PR/MR. Final
  merge and post-merge acceptance facts wait for observation. Combine those
  records for this wrap-up into one follow-up per owning repository, using
  its usual route, rather than one commit or MR per phase or merge. When the
  repository permits records to wait for its next checkpoint, update them in
  place and report their unpublished state and next delivery; keep that
  checkout until the records are delivered. Never mark an unobserved merge
  or check complete, or create another commit just to verify this record.
- A plan kept in another repo gets its own commit there, following that
  repo's rules.

When this work has a ticket or the project uses tickets, run
[manage-tickets](../manage-tickets/SKILL.md) for the wrap-up, to close the
ticket or comment on it.

## 7. Clean up this work

After checking the delivery result, run the
[cleanup check](../clean-stale-worktrees/references/cleanup-check.md) for
the checkouts, branches, plan paths and output in scope. Include the primary
checkout, recorded draft sources and exact external output paths. Follow the
[task-owned output procedure](../clean-stale-worktrees/references/task-output.md)
before removing a checkout. Reconcile the work list or handoff on resume
before retrying interrupted cleanup. Update it after each verified removal
and retain pending or failed output entries with the next check.
If a planned checkout removal fails, record the checkout as a row in an
open plan's "Where the work lives" table, or in the finished plan's dated
follow-up Log line per
[Ending a packet](../plc-planning/references/shared-format.md#ending-a-packet).
With no plan, use the handoff and report.

- **Merged into `main`:** remove each worktree, including the `_merge`
  checkout (run from outside it, no `--force`, after checking ignored files
  as `plc-checkpoint`'s "Tidy what is finished" step describes), confirm the
  folder and registration are gone, delete the local branch, and delete the
  remote branch with
  `git push --force-with-lease=<branch>:<merged-sha> <remote> --delete
  <branch>`, so later pushes to it aren't lost. Close the campaign folder
  and its `_output/` through the cleanup check.
- **Local only:** the same, except remote branches stay, pending.
- **PR/MR left open:** remove the worktrees once the branch is pushed with no
  local changes. Record local branch cleanup as pending with the PR/MR,
  pushed source revision, target, and owner so a later checkpoint can verify
  delivery and finish it.
- **Skipped (another agent, failing checks):** keep the worktree and branch,
  pending, with the reason. Assess its output separately: remove expired
  task-owned build output that no active check or recovery step needs; source
  failures alone do not retain build caches. Honor other agents' ownership.

## 8. Report

Lead with the outcome. For example, “The PR is queued. I released its
clean checkout. Target verification is pending.” Name any action needed
from the user.

- Route, what merged, and the merge commit(s) on `main`.
- Checks run on the combined result, and on which commit.
- The plan: complete and moved, or open with what's left and the next step.
- Removed: each worktree, local branch, and remote branch.
- Kept: each one, with its reason and what releases it. A hold or a local
  edit suffices. Report unique commits only after comparing the refs.
- Local plan files and task-owned output removed or retained. For retained
  output, give the exact path, owner, reason and next check.

Call the wrap-up complete only when everything selected is merged, or its
PR/MR is left ready or set to merge when green, as step 3 chose; the plan
says what's true; and every checkout, local plan copy and task-owned output
path for this work is removed or accounted for.

## Gotchas

- Squash and rebase merges leave branches looking unmerged; use the PR/MR's
  merged state, then delete.
- Merging into the integration branch isn't delivery. Only the final target is: `main`, or the local target the user named.
- `git branch -d` compares with the current branch, not `main`, so check
  ancestry against `origin/main` yourself and then use `-D`.
- A child's report that its tests passed was on its branch alone. Run the
  checks again on the combined result.
