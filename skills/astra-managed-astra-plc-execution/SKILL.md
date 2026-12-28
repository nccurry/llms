---
name: astra-managed-astra-plc-execution
description: "Use when the user requests Astra-managed Astra PLC execution. Astra workers use medium reasoning effort to investigate and implement changes across components."
---

# Astra Managed Astra PLC Execution

Read and follow [PLC execution](../plc-execution/SKILL.md) and the
[Codex management rules](../plc-execution/references/codex-management.md).
Resolve missing sibling files from the installed `plc-execution` skill and
report missing dependencies before dispatch.

Use `gpt-6.3-astra` as manager. Keep the manager's configured effort.
For implementation, repair, and replacement workers, explicitly pass
`model="gpt-6.3-astra"`, `reasoning_effort="medium"`, and `fork_turns="none"`.
Include the full assignment even though both roles use Astra. Keep this pair
unless the user changes it. Do not automatically escalate after a failure.

Apply the [Astra worker profile](../plc-execution/references/worker-profiles.md#astra-workers)
and [Astra manager guidance](../plc-execution/references/worker-profiles.md#astra-and-fable-managers).
The manager owns delegation, independent review of the code and repairs,
and integration. Audit reviewers inherit the manager's model unless separately
specified. Preserve the shared strict audit gates, scope, merge route,
authorization, and cleanup rules.
