# Worktree layout and holds

Read before creating a linked worktree, review copy, or untracked task output.
`clean-stale-worktrees` relies on these conventions to find and remove work.

## Where checkouts go

Use the repository's AGENTS.md "Worktrees" section when it exists. Otherwise:

```text
<primary-worktree-parent>/<repo-name>-wt/<campaign>/<checkout>
```

- `<campaign>` identifies related work by its plan, ticket, or feature.
- `<checkout>` names its role: a short task name, `integration`, or
  `review-<short-commit>`.
- Create checkouts, review copies, and untracked task output under the
  campaign folder by default. Record output a tool or repository puts elsewhere.
- Never reuse a folder for a different branch. Create a new checkout instead.

## Where evidence and output go

Follow the repository's AGENTS.md for how it tracks evidence. Some repositories
commit evidence; others keep plans and their records in another repository.

- Useful decisions, remaining work, and short validation outcomes go into the
  committed plan or work record, wherever the repository keeps it.
- Evidence the repository tracks goes to its documented in-repo location.
- Untracked bulky output (logs, captures, builds, staging copies) stays in the
  checkout's ignored build folder, or in `<campaign>/_output/` when it must
  outlive one checkout. Reconcile it when the campaign closes.
- Do not create "retained", "preserved", "archive", or evidence folders outside
  the campaign folder, and do not move expired output somewhere else instead
  of deleting it.

### Record output outside the checkout

When a build or tool creates reusable or bulky output outside the checkout,
record it in the existing Current Work block, work list, or handoff. Update
that entry when settings or paths change. Capture:

- The campaign, exact checkout path, Git registration and source revision.
  Include the workspace path if it differs from the checkout.
- The output's exact canonical path, filesystem and mount. Record the
  directory identity when available, such as device and inode.
- The owner, tool and version, purpose, known consumers and release condition.
  Classify the path as task-owned, shared, required for offline use, or unknown.
- The original binary or wrapper, effective startup options, and the config
  and environment settings that determine the output path. Refer to protected
  settings by location; do not record secrets.

For Bazel, capture the actual `output_base` during the normal build workflow.
Read it from the workflow's own output or query `bazel info output_base` with
the same binary, workspace and startup settings during that workflow. Record
explicit overrides and the settings that affect default resolution. Do not
guess from a cache path or start a build server to discover old output during
cleanup. If the tool cannot confirm the base, record it as unknown and name
the next check. Follow [task-owned output](../../clean-stale-worktrees/references/task-output.md)
when releasing the checkout.

## Holds

A hold keeps a checkout from being cleaned up. Make it a Git worktree lock, not
a note in a plan or handoff:

```sh
git worktree lock --reason "<owner>; keep until <condition>; <YYYY-MM-DD>" <path>
git worktree unlock <path>
```

Lock only checkouts whose local state must survive cleanup, such as uncommitted
source or output a named check still needs. Unlock when the condition is met.
Identify the owner by session or task ID, not just "parent" or "root". Name
the source or output still needed and its consumer; an open campaign alone
does not justify keeping every checkout or all its output.
An unlocked checkout with no local changes may be removed once idle; its branch
is kept.

## Review and verification copies

Prefer reading the child's own checkout. When a separate copy is needed, create
it detached under the campaign and remove it in the same step:

```sh
git worktree add --detach <campaign>/review-<short-commit> <commit>
git worktree remove <campaign>/review-<short-commit>
```

## Containers

Run containers that write into a checkout as the invoking user. Use the
repository's wrapper when it has one; otherwise, on Linux and macOS, pass
`--user "$(id -u):$(id -g)"`. If root-owned files are created anyway, report
them, because cleanup cannot remove them.

## AGENTS.md section template

Repositories may adapt this section:

```markdown
## Worktrees

- Root: `../<repo-name>-wt/<campaign>/<checkout>`; campaign is the PLC ID,
  ticket, or feature slug. Never reuse a folder for another branch.
- Evidence: <committed under `docs/evidence/` | recorded in the plan packet in
  `<other repo>`; raw output stays untracked under the campaign folder>.
- Holds: `git worktree lock --reason "<owner>; keep until <condition>; <date>" <path>`.
  Unlocked, clean, idle checkouts may be removed; branches are kept.
- Containers: <task wrapper | `--user "$(id -u):$(id -g)"`>.
```
