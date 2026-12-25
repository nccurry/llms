---
name: design-for-change
description: "Assess or design a proposed software change. Use during discovery, planning, or implementation when scope, ownership, or testability could change the approach."
---

# Design for Change

Start with the outcome and what the code does today. Check whether the
existing behavior meets the need. When a change is worthwhile, recommend a
design and explain the tradeoff that matters.

- Use the existing path when it gives the behavior clear ownership and tests.
- Use a focused refactor when a real problem, such as the same decision made
  independently in two places, warrants it. Show what becomes easier to
  change or test and what guarantees callers keep.
- Group related rules under one owner. Keep effects at the edges where that
  makes behavior easier to test. Add a boundary when code needs to vary
  independently or isolate a dependency.
- Before keeping a discovery or migration tool, identify who will use and
  maintain it after the work ends. If the need is temporary, say when the
  tool can be retired.
- Consider compatibility, migration, and review cost. Preserve the user's
  scope and the project's working conventions.

Check the result through its normal entry point. For an internal refactor,
show that the important behavior still holds and the intended improvement
is real.
