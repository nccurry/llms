# Skill workflows

[Back to the README](../README.md#use-the-skills)

## One change from plan to delivery

Send one prompt at a time. This example uses Codex syntax.

```text
$debug-and-reproduce Reproduce the reload failure. Show which check catches it.

$plc-planning Plan config reload. Keep the old config if the new one is invalid.

$sol-managed-sol-plc-execution Implement P1 and open a draft PR for my review.
Run the checks and fix audit findings before opening it.

$plc-mr-review Get the PR ready. Check CI and address valid review feedback.
Leave it open for me.

$plc-wrapup $clean-stale-worktrees Merge the approved PR, verify main,
update the plan, and remove this PLC’s finished worktrees. Keep active worktrees.
```

For direct delivery, name the target branch and any required checks. For
another phase, name it in a new execution prompt. Small fixes can go from a
repro straight to a repair and a check.

## Check status or save progress

| Prompt | Result |
| --- | --- |
| `$plc-checkpoint What’s left?` | Report what passed, what’s next, and what’s blocked. Read-only. |
| `$plc-checkpoint` | Update Current Work and the plan’s evidence. |
| `$plc-wrapup` with a delivery request | Verify delivery and update the plan. |
| `$clean-stale-worktrees` | Preview or remove eligible worktrees as requested. |

## Write a change plan

![A config reload requirement followed through its check, phase, and Current Work entry.](images/plc-packet.svg)

P1 tests that invalid config keeps the old config. The test passes. Next, review the draft PR.

Start with the [one-file plan](../skills/plc-planning/assets/compact-plan.md).
Use the [packet rules](../skills/plc-planning/references/packet-files.md#adding-files)
when a contract, design, delivery sequence, or shared fixture needs its own file.

Mark a phase **Verified** when its checks pass on the merged revision.

## Choose an execution model

| Preset | Who runs it | Workers |
| --- | --- | --- |
| Codex monitored | Your current model | [Sol](../skills/monitored-sol-plc-execution/SKILL.md), [Terra](../skills/monitored-terra-plc-execution/SKILL.md), [Luna](../skills/monitored-luna-plc-execution/SKILL.md) |
| Claude monitored | Opus | [Sonnet](../skills/monitored-sonnet-plc-execution/SKILL.md), [Opus](../skills/monitored-opus-plc-execution/SKILL.md), [Haiku](../skills/monitored-haiku-plc-execution/SKILL.md) |
| Codex managed | Astra | [Sol](../skills/astra-managed-sol-plc-execution/SKILL.md), [Terra](../skills/astra-managed-terra-plc-execution/SKILL.md), [Luna](../skills/astra-managed-luna-plc-execution/SKILL.md) |
| Codex managed | Sol | [Sol](../skills/sol-managed-sol-plc-execution/SKILL.md), [Terra](../skills/sol-managed-terra-plc-execution/SKILL.md), [Luna](../skills/sol-managed-luna-plc-execution/SKILL.md) |
| Claude managed | Opus | [Opus](../skills/opus-managed-opus-plc-execution/SKILL.md), [Sonnet](../skills/opus-managed-sonnet-plc-execution/SKILL.md), [Haiku](../skills/opus-managed-haiku-plc-execution/SKILL.md) |
| Claude managed | Fable | [Opus](../skills/fable-managed-opus-plc-execution/SKILL.md), [Sonnet](../skills/fable-managed-sonnet-plc-execution/SKILL.md), [Haiku](../skills/fable-managed-haiku-plc-execution/SKILL.md) |

## When you need a closer look

| What to ask | Skill |
| --- | --- |
| “Trace where this value changes.” | [repo-navigation](../skills/repo-navigation/SKILL.md) |
| “Compare the alternatives and verify the claims.” | [research-solutions](../skills/research-solutions/SKILL.md) |
| “Check the plan against our discussion and fix gaps.” | [review-and-fix-plc](../skills/review-and-fix-plc/SKILL.md) |
| “Audit this worktree and fix supported findings before the next phase.” | [audit-codebase](../skills/audit-codebase/SKILL.md) |
| “Check the PR comments against the source and fix valid issues.” | [resolve-review-comments](../skills/resolve-review-comments/SKILL.md) |
| “Find missed checks or repeated work in this run.” | [review-agent-session](../skills/review-agent-session/SKILL.md) |

[Setup and skill maintenance](setup.md) · [All skills](../skills/)
