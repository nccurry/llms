# Cleanup of execution worktrees

Read before creating temporary worktrees and apply during execution and closeout.
The parent owns this work; children release checkouts and supply evidence.

## Record ownership and the destination

Record each temporary checkout in the plan's "Where the work lives" table,
or the existing task work list when there is no plan:
its absolute path under Checkout, its branch and source commit under Branch,
its owner under Owner, and under State its `plc-planning` state, then its
purpose and final target ref/hash after ` — `.
Include planning, child, integration, repair, replaced-child, review, and
verification checkouts, including private experiments. Record the source of
any user keep instruction.
Create them under the PLC's campaign folder per
[worktree layout](../../plc-feature-start/references/worktree-layout.md).
Useful implementation notes and concise validation outcomes belong in the
committed PLC packet, which may live in another repository. Other evidence goes
where the repository's AGENTS.md says; untracked output stays under the campaign
folder. Receipts, raw logs, binaries, caches, and disposable notes may be
deleted after merge or checkout closure; no archive is required.

Use main, or the repository's equivalent final branch, unless the user chose
another final destination. A temporary integration branch is not that destination
merely because children merge into it. If the user explicitly accepts delivery
into another branch, prove delivery to that exact ref and preserve any checkout
still needed for further integration. Use a local ref only for an authorized
local destination; remote delivery requires the actual remote result.

## Investigate delivery before removal

Read and follow [clean-stale-worktrees](../../clean-stale-worktrees/SKILL.md).
Use Git and host review tools directly to inspect current source, history,
local states, and ownership. A squash or rebase can deliver work without
preserving child commit ancestry. Check commits added after the merged source.
An MR title, child's report, or failed ancestry check alone does not settle it.

Select only task-owned candidates. Record the actual final ref/hash and source
tip. Never substitute a temporary branch just to obtain a match. Reconcile
campaigns and successor integrations before individual checkouts: duplicate
snapshots and superseded prototypes are not separate unfinished features.
Inspect each checkout's local edits even when committed trees are identical.
If delivery or source disposition remains uncertain, name the missing fact and
continue independent work.

## Before a large build

Before a heavy job, including parallel builds, check the actual mounts for
the checkout, output, temporary and writable cache paths. For a path yet to be
created, check its nearest existing parent. Check free bytes everywhere and
free inodes wherever there is a finite inode limit. Where available, use a prior
run's footprint to estimate additional capacity, accounting for concurrent
jobs and reusable output.

Unless local guidance sets other thresholds, warn at 80% used and pause at 90%
used for either resource independently. Also pause if the job will not fit or
an expected mount is missing or wrong. Report the limiting path and reason,
and apply the pause to your own new heavy jobs that depend on that path.
If helpful, reduce concurrency or reuse a compatible task-owned target with no
conflicting writers. Recheck the mounts and capacity before starting or resuming.
If capacity remains uncertain, report the blocker and keep the job paused.
Diagnose a space failure before retrying, without starting a duplicate build.

## Clean output in retained checkouts

Use the cleanup skill's artifact policy to remove task-owned output that is no
longer needed, even while its source or delivery remains unresolved. A failed
source check alone does not justify retaining a build cache. Check for unique
source, useful notes, and active users before removing selected output. Keep
only output needed for a named active check or recovery step, with its owner
and release condition; verify source changes remain intact.

When freeing capacity, remove only released task-owned output after confirming
it is on the intended mount. Preserve shared caches and active evidence. Verify
removal before rechecking capacity on the affected filesystem.

After a check is accepted or superseded, delete its expired per-attempt output
even if the wider campaign remains open. Reuse an immutable build only while
its source, inputs, and build conditions match; avoid copying the same large
executable into each attempt's folder.

Treat failed or superseded experiments separately from deliverable work.
Account for useful local changes or needed reproducers before retiring them;
test-only edits do not have to be merged just to remove the checkout.
Do not ship private fault-injection changes or preserve every failed attempt.

## Remove, verify, and revisit

After delivery or another allowed source disposition is established, confirm
no agent, test, server, review, or later dependency needs the checkout.
An idle child can resume; obtain its release
and stop using that assignment before removal. Check all staged, disk, untracked,
and ignored states. Preserve unfinished source and consolidate useful notes in
the packet. Decide which task artifacts are expired from their contents and
the user's policy; ignored status alone is not a disposal rule.
Closing a checkout does not prove its source was delivered. Dirty and detached
state alone does not prevent removal once source and local changes are accounted for.
Preserve current, primary, shared, locked, and protected worktrees under the
cleanup skill's rules. Run removal from outside the target after resolving and
checking its absolute path.

For ordinary Git worktrees, use the cleanup skill's removal and verification
steps. Verify both directory and registration absence before deleting a branch;
recheck its hash and that no other checkout uses it. Keep a branch after partial
removal. `git worktree prune` cannot replace removal of a live checkout.
Immediately before removal, recheck the exact source and target, local states,
locks, registration, ownership, and access. Use a single `--force` only when
the remaining local contents are fully accounted for under the cleanup policy.

For Codex-managed worktrees, inspect `list_artifacts` and use `archive_worktree`
when available for that exact task attachment. Apply the same source,
local-change, and ownership checks first; a recovery snapshot is not delivery evidence.
Respect native restrictions on current, pinned, shared, or primary worktrees and
do not make an extra archive of expired ignored artifacts. Do not bypass a
blocked archive through manual deletion. Detached work whose source disposition
remains unresolved stays retained.

After accepting a child contribution, after each delivery, at phase close,
and before finishing, run the [cleanup check](../../clean-stale-worktrees/references/cleanup-check.md).
On resume, start from the existing work record and recheck pending merges and
holds against current evidence and users.
Apply the cleanup skill's hold-review rules within the authorized scope before
filtering removal candidates. An ended owner session does not make a hold
permanent. Keep active or unresolved holds and honor current user keep requests.
Remove clean, unlocked, idle checkouts and keep their branches; this needs no
delivery proof. Record verified removals or the specific reason, owner, and
condition for retaining each checkout. Include current integration checkouts that
cannot yet be removed. Perform eligible cleanup now; do not leave a blanket
instruction to preserve every draft and receipt. A remaining
hold is a worktree lock whose reason names the owner, what it protects, and
when it ends; unlock it at that point.

Before the final report, compare the task's recorded checkouts with the current
Git registrations and disk paths. Every remaining checkout needs a current
purpose, owner, and release condition; a child handoff is not cleanup evidence.
