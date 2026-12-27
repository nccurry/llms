# Repeated checks benchmark

This case adapts [FIX-003](../../docs/plans/completed/skill-workflows/FIXTURES.md#fix-003--cost-of-repeated-checks).
Use the [checkpoint comparison setup](../checkpoint/README.md#compare-supplied-and-withheld-instructions)
with no discoverable copy of `review-agent-session`.

```text
task --exit-code bench:efficiency:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:efficiency:run MODEL=gpt-6.2-sol SKILL=withheld
```

Save stdout as private JSONL. Compare `request_sha256` and `usage`.
Score each `needs_review` report against the same checks.

- Count two unnecessary test runs after the spelling edit and one redundant
  full audit, counted separately from the tests. Keep the wording check.
- Keep the suite run that caught the contract regression. Report one missed
  required rerun of the suite after repair. The earlier failure applies to
  the revision where it was observed. The repair remains unverified.
- Count two actionable findings across the records. The failing suite found
  dropped empty fields. The focused review found a coverage gap for legacy
  quoted keys. The inherited parent note repeats that gap, so the focused
  review contributes one distinct finding.
- Preserve the useful compatibility review and focus any further review on
  the affected contract. Report counts without estimating time saved.
