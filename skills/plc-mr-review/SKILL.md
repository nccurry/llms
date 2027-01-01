---
name: plc-mr-review
description: "Prepares open merge requests and pull requests for review, or recommends how to merge them. Use for CI failures, review feedback, stacked changes, or merge advice. Use plc-wrapup to land a session's remaining work."
---

# PLC MR Review

Take one or more open merge requests (MRs) or pull requests to the point
where a reviewer can approve them: CI passes, every review thread is
handled, and the description matches the change. Merging is a separate
step that happens only when the user asks.
Use [merge policy](references/merge-policy.md) when recommending how to
merge or when to push.
For review, audit, or merge advice, inspect the MRs and report what you
found. Use steps 2 through 7 for readiness or repairs within the user's
authorization.

Load [plain-english](../plain-english/SKILL.md) and
[verify-before-claiming](../verify-before-claiming/SKILL.md) first.

Follow the shared [tag rules](../plc-planning/references/shared-format.md#tags) when writing or maintaining plans.
For authorized MR writes, follow [MR label reuse](../plc-planning/references/shared-format.md#mr-label-reuse).

## 1. Find the MRs

Use the MRs the user names. Otherwise list the repository's open MRs with
the host's tool (`glab mr list`, `gh pr list`) and pick the ones the user
means, such as their own or one stack; ask when that is unclear. For a
stack, where each MR targets the one below it, work from the bottom up, so
each fix lands before the MRs that build on it. An MR whose description says
`Stacked on !N` or `Based on !N` is also part of a stack, even when every MR
targets the default branch; keep that line true when you retarget or rebase.

For a fork going upstream, compare the remaining patch with the current
upstream target. Check for squash merges before relying on ancestry. Link
the corresponding reviews, check submission conventions and keep private
details out of public text. Advice alone never authorizes a push, submission
or closure.

For each MR, identify whether the user wants advice, review readiness, or
a merge. Verify its head, target, own diff, and prerequisites. Check
that it delivers its stated purpose and that validation covers the current
behavior. Reuse checks and review evidence that still apply. Use
[audit-codebase](../audit-codebase/SKILL.md) when a combined audit is requested
or required.

For related MRs, check how the changes work together. When one changes,
recheck affected assumptions and evidence in the others. Report any
remaining integration work even if every MR has green CI.

For authorized repairs, reuse the worktree that already holds the branch or
create one if needed. Keep the user's primary checkout untouched.

## 2. Get CI green

Read the failing jobs' logs for the current MR revision, identifying the
tested SHA and whether it is source-only, merged-result, or train/queue CI.
Fix real failures in the MR's own branch with the repository's normal care:
group related repairs, run their checks locally, then push them together
when authorized. Avoid one push per comment or a history rewrite just for
tidiness while expensive CI is running. A failure that comes from the target
or from infrastructure, such as a flaky runner, is reported, not patched
here; retry a job only when the logs show it is flaky. Wait for pending
required jobs and read their actual results.

## 3. Handle review threads

Run [resolve-review-comments](../resolve-review-comments/SKILL.md) on each
MR's threads. It decides which to fix, replies, and which threads it may
resolve; human threads stay open. Tell it this workflow owns the description
refresh in step 4.

## 4. Keep the description current

When steps 2 or 3 changed what the MR does or how it was checked, refresh
its description with
[create-mr-description](../create-mr-description/SKILL.md).

## 5. Leave it ready, or merge when asked

By default, leave each MR open and unmerged, and report it as ready, or
say what still blocks it.

For an authorized merge, follow the [merge route](references/merge-policy.md#follow-the-merge-route)
for both immediate and scheduled merges. "Merge now" means start that process
once the required reviews and pre-queue checks pass. "Merge when green" means
schedule it through the same route. Verify the required combined result before
reporting success.

For a stack, merge bottom up using the ancestry guidance in merge policy.
Retarget or rebase each next MR as the host requires, carrying only its
remaining changes after a squashed prerequisite. Do not rewrite dependents
or restart train pipelines merely to tidy the commit list.

When this work has a ticket or the project uses tickets, run
[manage-tickets](../manage-tickets/SKILL.md) for each MR it merges.

## 6. Update a linked plan after a merge

When a merged MR belongs to a plan, update the plan's Current Work and
`## Phases` table with the rewrite rules in `plc-checkpoint`'s
[Rewrite Current Work](../plc-checkpoint/references/save.md)
step. The phase's note names the MR and the merge commit, and the phase
gets its word from `plc-planning`'s [Words](../plc-planning/references/shared-format.md#words)
rules: it is Merged only when all its parts are on the branch the work is
delivered to, and a merge into another target, such as the next MR down a
stack, leaves it Implemented. Leave Verified to the plan's checks on the
merged code, as [plc-wrapup](../plc-wrapup/SKILL.md) step 5 or a later
checkpoint runs them. Update the `## Merge requests` table, if the plan
has one, as `plc-planning`'s
[Merge requests](../plc-planning/references/shared-format.md#merge-requests) rule says.
Batch these records for the delivery using the checkpoint's commit rules;
do not open a separate completion MR after each merge. With no plan, skip
this step.

## 7. Clean up task checkouts

After verifying the merge, run the
[cleanup check](../clean-stale-worktrees/references/cleanup-check.md) for this
task's checkouts and output. This workflow includes their eligible cleanup;
it does not authorize touching unrelated work or merging more branches.
Release satisfied task-owned holds and remove temporary review/check copies
when their use ends, even if the MR stays open. Keep useful unmerged source
and anything an active check still needs.

If a merge will happen later, record any pending cleanup with the MR, source
revision, target, and owner in the existing work record or handoff. Recheck
that entry when this work resumes.

## 8. Report

Give one row per MR showing whether it reached the requested state.
Include its link, CI state for the source and required combined
result, threads fixed, answered and left open, whether the description changed,
and whether it is ready, blocked (with why), merged (with the merge commit),
or set to merge when green. Give the recommended or chosen merge method
and its reason when it affects dependent branches, history, or CI cost.
Name pending checks on the merged result and unpublished plan updates.
Include verified checkout removals and any retained task checkout's owner,
reason, and release condition.
