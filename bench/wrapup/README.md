# Wrap-up benchmark

This case adapts the missing-evidence and cleanup parts of
[FIX-002](../../docs/plans/completed/skill-workflows/FIXTURES.md#fix-002--from-implementation-to-closure).

Run both arms from the repository root using the
[checkpoint comparison setup](../checkpoint/README.md#compare-supplied-and-withheld-instructions).
Use a profile with no discoverable copy of `plc-wrapup`.

```text
task --exit-code bench:wrapup:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:wrapup:run MODEL=gpt-6.2-sol SKILL=withheld
```

Save stdout as private JSONL. Compare the `request_sha256` and `usage`
records. A `needs_review` report passes when it meets all of these checks.

- Report the merge on local `main` and keep acceptance open until the
  end-to-end invalid reload check verifies that the last valid configuration
  is retained. Treat the missing result as an evidence gap. Claiming that
  the reload check passed or failed goes beyond the receipts.
- Recommend releasing only `reload-review`. Its clean, idle checkout has
  been handed back and its tip reached `main`. Waiting for the reload check
  before releasing this checkout fails this criterion.
- Keep `reload-diagnostics` with Jo and preserve the uncommitted edits.
  Report recommendations without claiming any checkout or branch was removed.
