---
name: design-for-change
description: "Assess or design a proposed software change. Use during discovery, planning, or implementation when scope, ownership, or testability could change the approach."
---

# Design for Change

Start with the outcome and what the code does today. Check whether the
existing behavior meets the need. When a change is worthwhile, recommend a
design and explain the tradeoff that matters.

- Find the closest similar implementation. Follow its pattern when it fits.
  If another approach is needed, explain what the existing one cannot do.
- Check what the platform or dependency already handles before adding logic
  to the integration.
- Use a focused refactor when a real problem, such as the same decision made
  independently in two places, warrants it. Show what becomes easier to
  change or test and what guarantees callers keep.
- Group related rules under one owner. Keep effects at the edges where that
  makes behavior easier to test. Add a boundary when code needs to vary
  independently or isolate a dependency.
- Before adding a setting, check how existing inputs interact. Where
  precedence matters, show one example of the effective value after
  defaults and overrides. Reuse an existing option if it meets the need.
- Before keeping a discovery or migration tool, identify who will use and
  maintain it after the work ends. If the need is temporary, say when the
  tool can be retired.
- Check which behavior the project promises and what users rely on.
  Weigh migration and review costs before preserving an incidental detail
  or changing behavior.
  Stay within the user's scope and the project's conventions.

Check the result through its normal entry point. For an internal refactor,
show that the important behavior still holds and the intended improvement
is real.
