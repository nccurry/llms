# 4. Tidy what is finished

Use this step only for authorized cleanup. A checkpoint by itself updates
the plan. Delete remote branches only when the user or delivery route
authorizes it.

Before rewriting the checkout table, reconcile its prior rows with actual
campaign Git registrations and disk folders, including detached and predecessor
copies. A row leaves the table only after verified removal or an explicit
transfer to another tracked owner. Assess retained build output separately.

Start with cleanup left pending in Current Work or the prior handoff. Refresh
the status of each named MR and recheck each hold. Run the
[cleanup check](../../clean-stale-worktrees/references/cleanup-check.md) within
this task's scope, including branch-only entries. Decide checkout, local
branch, and remote branch removal separately. Correct stale rows in step 5
and carry forward anything still pending.

An accepted child contribution can close its checkout before the campaign
reaches main. Confirm the child has released it, retain needed source and
notes, and check which tests or processes still need it. Keep the branch when
needed to preserve committed work. Preserve active assignments, including a new checkout
that has no commits yet; do not infer closure from ancestry alone.

For this task's branches proven merged into fetched remote main, remove the
remote branch only if it still points at the checked commit:
`git push --force-with-lease=<branch>:<checked-sha> <remote> --delete <branch>`.
If the lease fails, keep it and report the new work. A branch merged only
into integration keeps its remote copy until wrap-up. Local branches without
checkouts follow the same source and deletion checks.

Also remove review and verification copies no longer in use, and output
folders (`<campaign>/_output/`, build folders) that no running check needs,
following `clean-stale-worktrees`' artifact rules. Keep the integration
worktree while the campaign is open.
