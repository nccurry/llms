---
name: review-and-fix-plc
description: "Have a subagent review a written PLC, then fix supported findings in the plan. Use for a requested review-and-revision pass, or when plc-planning's independent review rule applies; not for implementation or review-only requests."
---

# Review and Fix a PLC

Use the PLC named by the user or the calling skill, including all files in its planning packet, or a one-file plan and its side files. When the caller names a change, such as a new requirement, the review covers that change and the parts of the plan that depend on it. If its location is unclear, search the repository's planning docs before asking. Read the request and repository planning conventions. Check current source or authoritative docs when the PLC makes factual claims about existing behavior.

1. Send one subagent a **read-only** assignment with the PLC paths, user goal,
   relevant source, and review scope. Let it reach its own conclusions. Ask it
   to check the requirements, design, phase dependencies, failure cases, and
   acceptance checks together. Which requirement or proposed mechanism has
   weak evidence? Would dropping work or doing a focused refactor improve the
   outcome? An alternative should name the guarantees it preserves and a check
   that proves them. Ask for actionable findings with a location, evidence,
   impact, and correction. If the plan is sound, ask it to say so and identify
   the evidence that supports proceeding.
2. As the parent, inspect each finding against the current PLC and its supporting source. Edit the PLC to fix supported findings, including related contradictions elsewhere in the packet. Reject unsupported findings with a short reason. Preserve the user's scope and the repository's planning format. If a correction requires a material decision that the request and evidence cannot settle, ask the user and continue independent fixes.
3. Recheck the edited packet's requirements, design, phases, validation methods, and links. Run `plc-planning`'s format check with `--strict` on the edited plan and fix what it reports, then any other documentation checks the repository has. Report the fixes, any unresolved decisions, and the checks actually performed. Do not claim the PLC is ready based only on the subagent's report.

Apply [plain-english](../plain-english/SKILL.md) and [verify-before-claiming](../verify-before-claiming/SKILL.md). Give the subagent their resolved absolute paths and ask it to apply them too. If subagent tools are unavailable, report that the independent review could not be performed rather than presenting a self-review as one.
