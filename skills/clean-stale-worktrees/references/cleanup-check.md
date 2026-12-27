# Check cleanup after delivery or handoff

Use this check for the assignment or campaign in scope after accepting work,
after verifying a merge, and when resuming or replacing work. Use Git and the
existing plan's Current Work block, work list, or handoff to track the work.

Before inventory, check the path components, directory identity and mount
for each existing campaign and named output path. Use absolute canonical
paths. Check for nested mounts before any recursive measurement and inspect
links without following their targets. Treat a path or mount that cannot be
checked as pending.

For each existing campaign, run this read-only command from a remaining
checkout. It reads local Git registrations and selected paths without
fetching or invoking build tools. Use Python 3.10 or later and set
`cleanup_skill_dir` to the directory containing `clean-stale-worktrees/SKILL.md`.

```sh
python3 "$cleanup_skill_dir/scripts/worktree_report.py" --path "<remaining checkout>" \
  --campaign-root "<canonical campaign folder>" \
  --recorded-checkout "<checkout in this campaign>"
```

Group recorded checkout arguments by campaign. Pass `--recorded-checkout`
without paths for an explicitly empty checkout record. Repeat
`--recorded-output <canonical path>` for each known output in that campaign,
including named paths outside it. Check primary or legacy paths outside a
campaign and paths in missing campaigns directly against Git and disk.
Leave missing directories absent.

Review `unrecorded` and `missing` before changing the record. Keep ownership
evidence there. Measure only known paths whose boundaries you verified.
Use `--disk-usage` only if every path the report will scan is safe to traverse,
including unrecorded paths and nested mounts. Otherwise measure safe paths
individually without crossing mounts. Report usage errors and partial
measurements. Apparent bytes can double-count hard links and do not measure
reclaimable space. Use [host cache maintenance](cache-maintenance.md) for
shared cache inventory.

1. **Find what is pending.** Match recorded paths and local branches against
   Git, including detached checkouts and branches with no checkout. Read each
   named PR or MR and check its target and source revision. Check later local
   commits separately. Recheck who or what uses each held checkout and whether
   its release condition has been met. For a selected plan, check its exact
   earlier and current paths in the primary checkout, original planning
   checkout, and any recorded source of a draft. Use the repository's plan
   layout to find those paths. List untracked files within each path:

   ```sh
   git -C "<checkout>" --literal-pathspecs ls-files --others --exclude-standard -- "<repo-relative plan path>"
   ```

   Compare each candidate with the packet at the verified delivery ref or,
   during handoff, with the verified successor. A matching slug alone does not
   establish that the content was carried forward or superseded.
2. **Act on each eligible item.** Follow the
   [cleanup rules](../SKILL.md) for delivery, successor proof, local changes
   (including ignored files), active users, and access failures. Release
   satisfied task-owned holds and remove eligible checkouts. Before removing a
   checkout, follow [task-owned output](task-output.md) for output it may need
   to clean while present. For Serena registrations and GitNexus indexes,
   follow the [agent tool cleanup steps](code-intelligence.md) before
   removing the directory. Decide branch deletion separately. With cleanup
   authorized, recheck candidate files before removing them. Remove only verified superseded files, files
   explicitly dropped by the owner, and any packet directory now empty.
   Preserve unique content until it is carried forward or explicitly dropped.
   Leave unrelated plans alone. Use the caller's authorization for any remote
   change.
3. **Verify and record the result.** From a remaining checkout of the same
   repository, run the report helper with Python 3.10 or later. Use the exact
   absolute path from Git's worktree listing and the short local branch name.

   ```sh
   python3 "$cleanup_skill_dir/scripts/worktree_report.py" \
     --path "<remaining checkout>" --removed-checkout "<removed checkout>"
   ```

   Verify the checkout before deleting its branch. For a branch already
   deleted, use `--removed-branch "<local branch>"`. Repeat either flag to
   check several removals. The command prints JSON and exits nonzero if
   anything remains or Git cannot be read. It makes no removals. Rerun the
   scoped path check for plan files and verify each attempted output removal
   with the [output procedure](task-output.md). Reconcile the campaign after
   cleanup while its directory exists. Remove the campaign folder only after
   eligible output is handled, retained items are recorded and the folder is
   empty. Verify its absence from the parent. Without Python, check the
   directory, `git worktree list --porcelain`, and
   `git show-ref --verify refs/heads/<branch>` directly.

Record verified removals and carry forward what is still pending, even if
delivery succeeded. For each pending item, keep its exact path or branch,
source commit, owner, and the next check or release condition. For delivery
pending on a review, also record the PR or MR and target.

Use the same work record on resume. If there is no plan, include pending
entries in the handoff for the next session.

## Hand off a local plan

Before moving a packet between checkouts, inspect its staged, unstaged, and
untracked files at the source. Carry any unique plan content into the
authoritative packet and verify it at the destination. Record the source
checkout and exact old packet path in the existing work record if local files
remain, along with who owns them and when they can be removed. Use the cleanup
check once the transfer or delivery is verified and cleanup is authorized.
