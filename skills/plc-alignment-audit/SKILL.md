---
name: plc-alignment-audit
description: Check completed implementation against the PLC document or plan guiding the current work. Use during a full audit when the session is working from a plan.
---

# PLC Alignment Audit

If the current work has no guiding PLC document or plan, report `not applicable`.

Identify the plan version and phases in scope. Cover work completed so far,
including finished parts of an ongoing phase and phases beyond In progress
in `plc-planning`'s word list. Leave future work out.

- Match each relevant requirement and design decision to the code and tests.
  Report missing, partial, or conflicting work with evidence from both.
- Check the reverse too. Flag significant changes in behavior or complexity
  that the approved work does not justify. Allow routine implementation choices.
- For shared behavior, compare affected active plans with the owning decision.
  Flag conflicting requirements or checks and any claim that treats approval
  as evidence of implementation.
- Across MRs, check that the parts work together and preserve earlier
  guarantees. Check whether scripts, generated files, or compatibility
  layers added along the way now duplicate work or have outlived their purpose.
- Say what the evidence proves for each requirement. Distinguish implemented
  from verified. Keep acceptance open when a required integration check is
  pending. Name any missing plan, source, or evidence.

Meeting a requirement is acceptance evidence, not an audit finding.
Use `audit-codebase`'s severity and confidence rules and leave the overall
verdict to that skill.
