---
name: feature-assessment
description: "Can users complete a workflow today or after open changes land? Find gaps across components, including behavior a plan missed. Use plc-checkpoint for progress alone."
---

# Assess a feature

Start with the outcome and who needs it. Use the user's examples, supported
configurations and documented promises to define success. A plan can help,
but it may miss a consumer or a step. Treat possible enhancements separately.

1. Trace a representative request from the user entry point to the visible
   result. Check relevant clients, defaults, errors and upgrades where they
   could change that result.
2. Compare what works on the target revision with what the open changes
   would deliver together. Check dependencies and call out assumptions
   about unmerged code. A passing check on one branch proves only what it ran.
3. For each gap, distinguish a missing behavior from a missing check. Name
   the smallest observation that would settle uncertainty. Credit existing
   work and identify the owning change before suggesting a follow-up.

Answer the user's question first. Explain what works now, what would change
and what remains, with evidence. If the goal is met, say so. Keep an
assessment read-only unless the user also requests changes.

Use `plc-alignment-audit` for compliance with a specific plan. If the user
needs a coverage plan across environments, use `test-strategy`.
