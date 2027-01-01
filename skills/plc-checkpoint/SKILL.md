---
name: plc-checkpoint
description: Answer “Are we done?” or “What’s left?” for active work without edits. An explicit checkpoint saves progress. Use plc-wrapup to finish the work.
---

# PLC Checkpoint

For "where are we?" or "what's left?", inspect the facts needed and report
the status, remaining work, and blockers. Keep files, refs, worktrees, and
tickets untouched. Skip steps 4 and 5.

For "checkpoint this" or a request to update the plan, also run step 5.
Run step 4 only when cleanup is requested or covered by the authorized
delivery. Preserve active work. Use `plc-wrapup` to finish the campaign.

Load [plain-english](../plain-english/SKILL.md) and
[verify-before-claiming](../verify-before-claiming/SKILL.md) first.

Use a different skill when the request is something else:

- "Wrap this up", "merge it", "we're done": `plc-wrapup`.
- Clean up old worktrees across campaigns or repos: `clean-stale-worktrees`.
- "Does the code match the plan?" as a review: `plc-alignment-audit`.
- One narrow fact, such as whether a command finished: answer directly.

Follow the shared [tag rules](../plc-planning/references/shared-format.md#tags) when writing or maintaining plans.

## 1. Find the work and its plan

Use the argument, the conversation, then the current branch. Otherwise look in
the repo's plan folders the way [plc-planning](../plc-planning/SKILL.md) does.
If several plans are in progress and none is named, give one headline per
relevant plan. Ask which one only if an update or a deeper answer needs it.

The plan is one of three kinds:

- **A PLC packet or one-file plan in this repo.**
- **A plan in another repo.** The repo's `AGENTS.md` or `CLAUDE.md`, or a
  pointer in the packet, says where. Read and update it there.
- **No plan (ad-hoc work).** The conversation, the session's task list, and
  Git hold the current state. Use `plc-planning` when the user wants a
  durable plan.

Name the campaign: the plan ID or slug used for its worktree folder and
branches. Read the repo's `AGENTS.md` for its worktree layout, target branch,
and how plans are committed.

## 2. Start from the last Current Work

Read the plan's Current Work block first: its "Last updated" date and commit,
current state, next action, blockers, and where the work lives. Also read the
README's `## Phases` table and the last lines of its `## Log`. The rest of the
checkpoint is "what changed since then". An older packet may have no Current
Work block, phase state in `IMPLEMENTATION_PLAN.md`, or state scattered across
sections; read those, and step 5 converts it to the shared template.

## 3. Gather what changed

Check only the sources needed for the request. In a status report, use
local refs, `git ls-remote`, and host queries. Label cached facts and any
gaps. Fetch only when the checkpoint or authorized delivery needs refreshed
local refs. Record the commit each fact applies to.

1. **Every copy of the plan:** local `main`, `origin/main`, the integration
   branch, and each campaign worktree. A move between lifecycle folders
   changes the path, so find each ref's copy by the packet's folder or file
   name in any lifecycle folder:
   `git ls-tree -r --name-only <ref> -- <plans folder>`. Then find the newest
   with `git log -1 --format='%h %cs' <ref> -- <that path>` for each ref, and
   note where copies disagree.
2. **Branches and worktrees.** Start from `git worktree list --porcelain`,
   not the campaign folder alone: older checkouts live in `.claude/worktrees`,
   `~/.codex/worktrees`, or elsewhere. For each one in this campaign: branch,
   commits ahead of and behind its target, `git --no-optional-locks -C <path>
   status --short --untracked-files=all`, and any lock (`git worktree list --porcelain` shows
   `locked`). The worktree report can gather the same facts. Set
   `GIT_OPTIONAL_LOCKS=0` for the report in read-only mode:

   ```sh
   uv run --script <skills-dir>/clean-stale-worktrees/scripts/worktree_report.py --path . --reviews --format table
   ```

3. **PRs/MRs** with `gh` or `glab`: state, target, merge commit, CI, review,
   for this work's branches and open MRs whose description has a `Plan:`
   line for this plan, or whose branch name carries its ID. With no plan,
   use the work's own branches.
4. **Checks.** For each part the plan calls verified, identify the check and
   the commit it ran on. Use `verify-before-claiming` to decide which results
   still apply. Name any missing or failed check separately from unfinished code.
   For a Merged phase awaiting a check on the target, name the check in the
   next action. Run it only if the user requested validation or the current
   delivery calls for it.
5. **This conversation and child reports:** decisions, scope calls,
   approvals, and open questions since the work started.
6. **Other plans the plan waits on**, from its `Depends on` line. For one in
   this repo, read its Current Work and Phases. For another repo, read
   [dependency-check](references/dependency-check.md). Use one subagent per
   repo when there are several and the host supports it.
7. **Tickets** the plan or the work names, when a tracker tool is
   available: their state, as one more source. Report where it disagrees
   with the plan as drift. Don't change tickets here.

Find each phase's parts with the Parts rule in `plc-planning`'s
[word list](../plc-planning/references/shared-format.md#words), and give each part a phase
state word from that list; when the plan uses a different word, quote the
plan's word beside yours. Then choose each phase's word with the list's
rule for a phase whose parts differ, including its steps for side states.
For example, a phase with one part merged and one not started is In
progress, not Planned.

If a source is unavailable (no host login, a path on another machine), say
so under blind spots. Don't guess its state.

## 4. Tidy what is finished

Only for authorized cleanup, follow [the cleanup checks](references/cleanup.md).
Saving progress alone does not authorize removing worktrees or branches.

## 5. Rewrite Current Work

For an explicit checkpoint or plan update, follow [the save instructions](references/save.md)
to reconcile the active copy, record evidence and validate the plan.
For scope changes, apply the [independent review rule](../plc-planning/SKILL.md#independent-review).

## 6. Report

For “Anything waiting on me?”, separate user decisions from reviewer or CI
waits. If a choice is needed, give the recommendation, consequence and
blocked work. Use `explain-technical-choices` for a deeper comparison.
Otherwise answer briefly.

Distinguish reaching the requested stop from
finishing the plan. Name what remains, who can act and any decision needed.
At a milestone, explain what users can now do, what demonstrates it and
whether the next step still serves the goal. A missing check calls for
verification. A failed check calls for investigation or repair. Neither
closes acceptance.
Use the [report template](references/report-template.md) for a detailed
checkpoint. Include the records or cleanup that changed when relevant.

## Gotchas

- The integration branch is not `main`. A child merged into integration is
  finished as a branch, but its requirement is not merged into `main`.
- The plan copy in the main checkout often lags the active worktree's copy.
- Local `main` and cached remote refs can lag the host. Use a live read when
  the distinction matters.
- "Verified" in a plan may refer to an older commit.
- A dependency the plan calls "waiting" may already be on the other repo's
  `main`.
- Decisions made in chat are often missing from the plan. An unapproved one is
  still worth recording as proposed.
- A plan can contradict itself, for example a header that says pending above
  a table that says merged. Current Work replaces both with one answer.
