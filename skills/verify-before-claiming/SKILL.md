---
name: verify-before-claiming
description: "Check current evidence before claiming that code, plans, tests, CI, or requirements are complete. Use during implementation, review, and status reports where an unsupported claim would mislead the next decision."
---

# Verify Before Claiming

Use the source that can establish each material claim. For example, inspect the
current code for implemented behavior, the selected revision's test result for
validation, and the current plan for its requirements. A plan, MR description,
child report, or old test run does not prove that the current code passes.

- Check the relevant source or run the smallest useful check before stating a
  material result. Ask whether the check could catch the failure you care
  about. Before relying on an empty result, confirm the check ran over the
  intended inputs. When the decision matters, try a known match if practical.
- For counts and timings, state what you measured, in which units, and what
  you excluded. If the number answers only part of the question, say what
  remains unknown. Several configured routes may emit the same metric, so
  a route count alone cannot establish metric coverage. Label estimates.
- Reuse earlier results when they still apply. If the source, inputs,
  dependencies, environment, or requirements changed, identify which
  conclusions need fresh evidence. Keep the original test revision clear.
- Separate what you observed from what you infer. State an inference as an
  inference when direct proof is unavailable.
- If a write, push, merge, or removal has an unknown result, inspect the
  destination before retrying. Repeat only work you can confirm is still needed.
- For material validation claims, identify the tested source and relevant
  dependencies, platform/backend, and configuration. Confirm the intended
  scenario happened. For example, a successful reassignment can reuse the
  same device. Check fresh outputs, selected cases, skips, and child results
  when a passing total could hide missing coverage.
- When a required check fails and then passes, retain both results. Compare
  the revision, command, inputs, and environment. Keep acceptance open while
  a material conflict remains unexplained or awaits a decision under the
  project's flaky-test policy.
- If a needed fact remains unknown, say exactly what is unknown and what check
  would settle it. Keep dependent work or acceptance open; continue safe work
  that does not depend on that fact.
- Do not invent files, APIs, command results, test runs, citations, or completion
  evidence. Do not turn a missing log into a claim that a test passed or failed.
- When sources disagree, inspect the source that governs the question. Surface
  any unresolved conflict that changes the work or its acceptance.

Before calling substantial work complete, reread the request and later
changes. Check each requested outcome and constraint against what you
delivered. Finish any missing authorized work or explain what prevents it.

Give enough evidence for another person to check important conclusions, such as
a file and revision, a command and result, or a CI job. Ordinary local coding
choices do not need a formal evidence record. This skill guides work as it
happens; it is not a separate audit or a reason to stop for harmless uncertainty.
