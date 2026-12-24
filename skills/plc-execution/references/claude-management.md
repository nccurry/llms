# Claude management rules

Read this with the selected Claude managed or monitored skill and
`plc-execution`. These rules add Claude model selection and the existing
monitored skills' strict acceptance standard. Keep the base workflow's
completion map, prerequisites, assignments, isolation, integration checks,
decision handling, and cleanup rules.

## Use the selected manager and worker

Use the wrapper's manager family. In Claude Code, invoking /name directly
requests the frontmatter model for that turn. When Claude invokes the skill,
the session keeps its model. Only ask for a switch via /model if the host
identifies a conflicting active family or user-pinned version. If the active
model is unknown, continue without claiming a mismatch.

Pass the worker alias (`haiku`, `sonnet`, or `opus`) to the writable Agent
tool, even when it matches the manager. Let Claude Code resolve the alias.
For an exact version, use a subagent definition pinned to that ID without
an invocation override. Other hosts use their own supported selectors.
If selection fails or the host reports a conflicting worker, ask before
substituting another model.

Keep the configured Claude effort unless the user requests one. GPT reasoning
levels do not define a Claude effort setting. Apply an explicit user choice
only through controls this runtime supports. Record the requested model and,
when exposed, the resolved model and effort. Label unknown values as unknown.

## Give children complete assignments

Dispatch at least one child as the base workflow requires. Keep tightly coupled
work with one child and use parallel children only for independent ownership.
The parent can finish small remaining changes under the same checks.

Use the base skill's full assignment, including the absolute paths and load
instructions for `plain-english`, `design-for-change`, and
`verify-before-claiming`. Ordinary Claude subagents start with fresh context;
they do not inherit the parent's conversation or loaded skills. Also give them
the resolved audit skill paths, strict acceptance rules below, and any selected
escalation policy. A configured subagent's `skills` field may preload working
skills, but each child must still confirm which files it loaded.

Tell children they are not alone in the repository. They must preserve other
agents' changes and edit only their assigned worktree and files. Do not assume
that dispatch creates a worktree: use the base workflow's parent-created,
checked worktrees from the recorded integration commit. In Claude Code, shell
directory changes do not persist between calls; use absolute paths or enter
the assigned worktree in each command. Record each child's ID, model choice,
worktree, branch, and base so repairs reach the same delivery.

Tell implementation children not to delegate further. The parent owns all
implementation and audit delegation and model selection. A child with a
material unresolved choice reports the facts, options, and question to the parent and waits or
returns a blocked handoff. It must not guess because it lacks a user-question
tool. The parent follows the base workflow's stop-and-ask rules and can keep
independent work moving while that choice is pending.

## Require strict audits and parent review

Read [parent review](parent-review.md) before the first delivery. Follow the
base's independent audit process, with `audit-codebase` owning specialist
selection, applicability decisions, and reviewer dispatch. Implementation
children request review; they do not spawn reviewers or substitute self-review.
Audit reviewers use the selected manager's model unless the user separately
prescribes their model; the wrapper's worker choice applies to implementation
and repairs.

Fix every actionable finding in scope, including nonblocking findings. Verify
repairs with diff inspection and affected tests; repeat audits only for serious
findings or substantial changes under `audit-codebase`'s three-pass limit.
Require `PASS` before either agent opens an MR/PR or the parent integrates the
delivery. `PASS WITH FOLLOW-UPS` does not meet this
standard. If a finding needs work outside the assignment or an unresolved
decision, report it through the parent. Explain rejected findings with evidence.
Apply an explicit user-approved integration exception only within the base's
recorded limits; it does not change a failed or incomplete verdict into `PASS`.

Before integration, the parent reads the actual diff from the recorded base
through the delivered commit and enough surrounding code to judge it. Review
the PLC requirements, behavior and failure paths, tests, names, responsibility
boundaries, scope, and audit evidence. Verify relevant checks against that
commit in the child's worktree. A child's model, claimed audit pass, or green
CI cannot replace this review.

Keep rejected work out of the integration target. Give the child concrete
findings and review the repair, including later review fixes. Keep the base
workflow's checks and combined audit after integration. Stop under its rules
if a blocking finding remains after repair and final audit.

## Finish with evidence

Include the base workflow's completion evidence, actual model information
available from the runtime, any escalation and its reason, and the parent's
review result. Keep deferred or blocked requirements and open decisions visible.
The parent performs the base's cleanup throughout execution, including replaced
worker checkouts, and reports verified removals and every retained checkout with
its reason and owner. Publishing and final integration keep the base workflow's
authorization boundaries.

Claude runtime references: [skills](https://code.claude.com/docs/en/skills),
[subagents](https://code.claude.com/docs/en/sub-agents), and
[model configuration](https://code.claude.com/docs/en/model-config).
