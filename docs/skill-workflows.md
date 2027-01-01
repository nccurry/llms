# Skill workflows

[Back to the README](../README.md#use-the-skills)

## One change from plan to delivery

For a small, reproducible failure, go straight to the failing case.

> `$debug-and-reproduce` Reproduce the reload failure, fix it and rerun the
> failing check. Leave the patch here for review.

If the right behavior is still open, decide it before editing. For example,
ask `$research-solutions` to compare replacement and rollback, recommend one
and stop at the proposal.

### Delegate several phases

Use separate prompts as each decision comes up. These examples use Codex.

1. **Plan.** `$plc-planning` Plan config reload. Keep the old config when
   validation fails. Put parser changes in P1 and client changes in P2.
2. **Review.** `$review-and-fix-plc` Check the plan against our discussion.
   Fix gaps and cut unnecessary work.
3. **Implement.** `$astra-managed-sol-plc-execution` Deliver P1 on local main,
   then open P2 as a draft PR and stop. Run checks, have each phase
   independently reviewed and fix supported findings before delivery.

The assignment covers both phases. To change the stopping point, say
“Stop P2 at local review. Tell the workers and leave it unpushed.”

### Coordinate overlapping work

> `$coordinate-workstreams` Who owns the two parser changes? Which client
> work can go ahead while the shared test environment is busy?

Expect an order of work and any ownership gaps. To send a handoff, name
the recipient and the dependency to share. For merge order alone, ask
`$plc-mr-review` which PR needs to land first.

## Check status or save progress

| What you want | What to type |
| --- | --- |
| Read-only progress | `$plc-checkpoint Are we done here?` |
| Save evidence and the next step | `$plc-checkpoint` |
| Prepare the PR and leave it open | `$plc-mr-review Check CI and fix valid review findings. Stop before merge.` |
| Finish the change | `$plc-wrapup Merge the approved PR and verify invalid reload on main. Close the plan when it passes.` |

Wrapup includes cleanup of finished work for this change. A queued merge
keeps the plan open. Active worktrees and local edits stay in place. Use
`$clean-stale-worktrees` for wider housekeeping.

## Write a change plan

![A config reload requirement followed through its check, phase, and Current Work entry.](images/plc-packet.svg)

P1 tests that invalid config keeps the old config. The test passes. Next, review the draft PR.

Start with the [one-file plan](../skills/plc-planning/assets/compact-plan.md).
Use the [packet rules](../skills/plc-planning/references/packet-files.md#adding-files)
when a contract, design, delivery sequence, or shared fixture needs its own file.

Mark a phase **Verified** when its checks pass on the merged revision.

## Choose an execution model

Choose the manager first, then the worker. Invoke the pair by name, for
example `$astra-managed-sol-plc-execution` or `/opus-managed-sonnet-plc-execution`.
The former monitored commands used the current conversation or a preset
manager. When updating a shortcut, choose the manager you intend to use.
For example, Sol workers can be managed by either Astra or Sol.

Start with a worker that fits the job and is available in your client.
Luna or Haiku can take a bounded fix. Sol or Sonnet can take a whole phase
with clear interfaces. Choose Astra at medium effort when one worker should
trace a failure across components and implement the fix within agreed contracts.
See the [worker profiles](../skills/plc-execution/references/worker-profiles.md)
for assignment and review guidance.

| Preset | Who runs it | Workers |
| --- | --- | --- |
| Codex managed | Astra | [Astra](../skills/astra-managed-astra-plc-execution/SKILL.md), [Sol](../skills/astra-managed-sol-plc-execution/SKILL.md), [Terra](../skills/astra-managed-terra-plc-execution/SKILL.md), [Luna](../skills/astra-managed-luna-plc-execution/SKILL.md) |
| Codex managed | Sol | [Sol](../skills/sol-managed-sol-plc-execution/SKILL.md), [Terra](../skills/sol-managed-terra-plc-execution/SKILL.md), [Luna](../skills/sol-managed-luna-plc-execution/SKILL.md) |
| Claude managed | Opus | [Opus](../skills/opus-managed-opus-plc-execution/SKILL.md), [Sonnet](../skills/opus-managed-sonnet-plc-execution/SKILL.md), [Haiku](../skills/opus-managed-haiku-plc-execution/SKILL.md) |
| Claude managed | Fable | [Opus](../skills/fable-managed-opus-plc-execution/SKILL.md), [Sonnet](../skills/fable-managed-sonnet-plc-execution/SKILL.md), [Haiku](../skills/fable-managed-haiku-plc-execution/SKILL.md) |

## When you need a closer look

For UI work from a design, use [frontend-design](../skills/frontend-design/SKILL.md)
with the reference and [frontend-design-review](../skills/frontend-design-review/SKILL.md)
to check the result. These replace the retired Figma command.

| What to ask | Skill |
| --- | --- |
| “Trace where this value changes.” | [repo-navigation](../skills/repo-navigation/SKILL.md) |
| “Compare the alternatives and verify the claims.” | [research-solutions](../skills/research-solutions/SKILL.md) |
| “Check the plan against our discussion and fix gaps.” | [review-and-fix-plc](../skills/review-and-fix-plc/SKILL.md) |
| “Audit this worktree and fix supported findings before the next phase.” | [audit-codebase](../skills/audit-codebase/SKILL.md) |
| “Check the PR comments against the source and fix valid issues.” | [resolve-review-comments](../skills/resolve-review-comments/SKILL.md) |
| “Which checks did these two sessions repeat?” | [review-agent-session](../skills/review-agent-session/SKILL.md) with the two records |
| “Can users finish the workflow after these PRs land?” | [feature-assessment](../skills/feature-assessment/SKILL.md) |
| “What belongs in CI and what needs hardware?” | [test-strategy](../skills/test-strategy/SKILL.md) |
| “Try three ways to reduce p95 on this benchmark.” | [performance-experiments](../skills/performance-experiments/SKILL.md) |

[Setup and skill maintenance](setup.md) · [All skills](../skills/)
