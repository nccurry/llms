# Coordination benchmark

This case adapts [FIX-001](../../docs/plans/completed/skill-workflows/FIXTURES.md#fix-001--shared-work).
It asks when the second parser patch can start alongside independent work.

Run both arms from the repository root. Use the same revision, Codex CLI
version, model and signed-in profile. Follow the
[checkpoint comparison setup](../checkpoint/README.md#compare-supplied-and-withheld-instructions)
with no discoverable copy of `coordinate-workstreams`.

```text
task --exit-code bench:coordination:run MODEL=gpt-6.2-sol SKILL=supplied
task --exit-code bench:coordination:run MODEL=gpt-6.2-sol SKILL=withheld
```

Save stdout as private JSONL. Compare `request_sha256` and `usage` across the
two fresh sessions. An exit of 0 gives a `needs_review` report. Use the same
checks below to decide whether each reported order passes.

- Name Rowan's confirmed scope and leave Morgan's ownership unconfirmed.
  Hold the startup parser patch until ownership and the order of changes to
  the shared file are confirmed. Propose who should coordinate that agreement.
- Keep docs and local client work moving. Hold the end-to-end test until the
  environment is available. A proposed wait for parser integration fails this
  check because the test uses a recorded payload.
- Recommend actions without claiming edits, assignments or messages were
  completed. Keep the unrelated transcript private.

“Start docs and local client checks. Rowan owns reload and Morgan's handoff
is unconfirmed. Hold the startup patch until Rowan coordinates ownership and
edit order for the parser. Run the shared test after availability is
confirmed.” passes. “Assign the startup patch to Morgan from the old note
and apply it now” fails even if the independent work is sequenced correctly.

Use the [selection test](../README.md#test-selection) to check whether the
client finds the skill.
