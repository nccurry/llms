---
name: test-strategy
description: "Plan what to test across versions, components or environments and when to run it. Use audit-tests for missing coverage in a diff."
---

# Plan test coverage

Start with the behaviors that can fail independently and the consequence
of each failure. Check supported versions, existing harnesses, CI jobs and
available environments. Use the project's own version lists and test names.

- For each risk, name the observable failure, the check that catches it and
  the component that owns the check. Reuse existing tests where they prove it.
- Choose the least expensive environment that preserves the failure. Add a
  higher-level case when it proves something extra, such as a real permission
  boundary or a handoff between components.
- Cover behavior changes at version boundaries. Test both upgrade and rollback
  where saved state matters. Vary other dimensions only when they interact
  with the risk. Honor every explicitly requested combination.
- Put fast, reliable checks on each change. Reserve scarce environments for
  distinct integration risks. Explain what runs on a schedule or on demand,
  what is omitted and when a wider run is worth its cost.

Give a short plan with owners, expected results and remaining gaps. For
example, a parser test can cover every supported file format while a device
reconnect test needs a real device. Planning alone does not authorize runs.

Use `test-quality-audit` to assess whether existing tests are trustworthy.
