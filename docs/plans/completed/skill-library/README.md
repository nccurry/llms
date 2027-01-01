# Make skills easier to find and keep managed execution choices

Keep every manager and worker pairing available by name. Help agents
recognize when to assess a feature, plan tests, measure performance or
learn from earlier work without adding steps to routine changes.

## Current Work

- Status: Complete
- Owner: @nccurry
- Last updated: 2027-01-01, main at 735ce12
- Selected work: P1–P5 (REQ-001 through REQ-009)
- Next action: None
- Blocker: None
- Depends on: None
- Current state: Verified on main. The five phases shipped together.
- Resume check: Run `git ls-files 'skills/*-managed-*/SKILL.md'` from the repo root. Expect the 13 names described below.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Check model guidance and retire obsolete entries (REQ-001–002) | @nccurry | Verified — installed presets and retirement checks @ 735ce12 |
| P2 | Make tuning and session reviews easier to find (REQ-003–004) | @nccurry | Verified — paired selection trials @ 735ce12 |
| P3 | Add independent feature assessment and test strategy (REQ-005–006) | @nccurry | Verified — workflow and coverage trials @ 735ce12 |
| P4 | Refine existing workflows and test a shorter checkpoint (REQ-007–008) | @nccurry | Verified — checkpoint and decision replays @ 735ce12 |
| P5 | Check selection, behavior and installation together (REQ-009) | @nccurry | Verified — combined checks and upgrade tests @ 735ce12 |

## Done when

The requirements and their checks are in [SRD.md](SRD.md).

## Delivery

Before editing, record the baseline revision and installed names in
disposable profiles. Keep the [installer](../../../../scripts/install_skills.py),
[dependencies and targets](../../../../agent-dependencies.json), client
metadata and [workflow guide](../../../skill-workflows.md) in sync in each
phase. Check that each phase installs on its own.

P2 and P3 can proceed independently after baseline capture. Coordinate
edits to shared files. P4 can link to P3 once the new names exist. P5
checks the combined result. Keep the existing audit and delivery rules.

When retiring wrappers, check the shared execution rules, parent review,
front-end skills and starter examples for references. Remove a helper
only after checking its callers. Preserve historical records and tests
that deliberately simulate an older install.

## Managed presets

Retain the seven Codex and six Claude presets. Names follow
`<manager>-managed-<worker>-plc-execution`. Keep the shared
[execution skill](../../../../skills/plc-execution/SKILL.md).
Direct selection is intentional. Usage frequency is irrelevant to retention.

Use these examples to review each pairing. They are not a requirement to
run 13 live projects or copy this table into the skills.
Check vendor guidance again before editing profiles or model instructions.
Record the date, relevant source and any host limitation. Put common advice
in [worker profiles](../../../../skills/plc-execution/references/worker-profiles.md)
or the client management rules. Check where each worker needs more context
or a narrower assignment. Keep a wrapper unchanged when the shared guidance
already covers that pairing.

| Manager | Worker | Assignment and review emphasis |
| --- | --- | --- |
| Astra | Astra | Trace an ambiguous failure across components. Independently try to disprove the proposed cause. |
| Astra | Sol | Set cross-component contracts first. Give Sol a phase and check the integration. |
| Astra | Terra | Supply the visual target and states. Check rendered behavior and underlying logic. |
| Astra | Luna | Settle the design first. Give a bounded change and check omitted edge cases. |
| Sol | Sol | Assign one coherent feature. Compare producer and consumer behavior independently. |
| Sol | Terra | Scope the visual change to a component. Check interactions at relevant sizes. |
| Sol | Luna | Provide entry points for a repeatable fix. Check the changed path and its neighbors. |
| Fable | Opus | Delegate a long implementation with explicit boundaries. Check the architectural assumptions. |
| Fable | Sonnet | Agree on the interface. Check the integrated result and failure handling. |
| Fable | Haiku | Isolate a mechanical task. Verify exceptions against the wider requirements. |
| Opus | Opus | Give a coupled change one owner. Check an independent counterexample. |
| Opus | Sonnet | Assign a clear feature slice. Review contracts and integration. |
| Opus | Haiku | Give a narrow task with examples. Inspect edge cases and unintended changes. |

The 2027-01-01 review used [OpenAI model selection](https://developers.openai.com/api/docs/guides/model-selection)
and [Anthropic model selection](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)
for model strengths. Check [Codex subagents](https://developers.openai.com/codex/subagents)
and [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
for client behavior. Confirm actual availability locally. A vendor's model
catalog cannot verify which worker a particular installation ran.

## Evidence

Compared b236e3d with the revised skills in 735ce12. Used Codex CLI
0.172.0 with Sol and Claude Code 2.1.348 with Opus 5.5, both at medium
effort. These were small paired trials on synthetic requests. They show
how each client answered those questions, not a general success rate.

### Finding and using skills

| Request | Earlier selection | Revised selection and result |
| --- | --- | --- |
| Import through CLI and browser | Both started with checkpoint. | Both used feature-assessment. They credited pending CLI support, found the missing browser format and stopped when given complete evidence. |
| Three versions and one GPU | Both used design-for-change. | Both used test-strategy. They kept parser tests, covered migration and rollback, and reserved hardware for reconnects. |
| Three attempts to reduce p95 | Both used performance-audit. Codex also read the experiment skill. | Both used performance-experiments, kept the limit and ran no workload. |
| Repeated fix after a privacy reversal | Both used resolve-review-comments. | Both used review-agent-session and found the missing maintainer decision. The short Codex answer omitted a replay. Both direct requests included one. When asked for the count and replay, both clients counted one finding. |

Both clients handled all four direct requests. Diff coverage, likely
bottlenecks and PR readiness still went to audit-tests, performance-audit
and plc-mr-review. The efficiency replay on both revisions found the two
extra suite runs, repeated audit, missed rerun and two distinct findings.
The inherited note counted once.

Both clients isolated the remaining patch after a squash merge, flagged
private details and the missing issue, and kept the assessment read-only.
They identified the environment override and reused the existing timeout.
They distinguished pending CI from a user decision that blocked P2.

### Checkpoint

The main instructions fell from 16,375 to 7,850 bytes. Neither client read
the write guides for status. In the supplied status replay Codex input fell
from 19,930 to 17,952 tokens and Claude input including cache writes fell
from 9,857 to 7,027. These counts include the fixture and client overhead.

An initial Claude trial allowed skill selection but blocked file reads.
Repeated both revisions with read access. Both clients preserved the unique
untracked fix, retained the active branch on save and distinguished a merge
into integration from final verification. The supplied checkpoint replay
passed all ten checks on each client and revision, including recovery from
the saved copy. Claude used the same prompts through a local CLI adapter.
The good control passed and the scorer rejected pilot-miss as expected.

### Installation and verification

Compared fresh installs with upgrades from the baseline. Codex went from
58 to 56 skills, Claude from 57 to 55 and Pi and OpenCode from 48 to 49 each.
All 13 managed presets matched their installed originals byte for byte.
Direct requests identified Sol with Sol and Opus with Opus. No workers
were launched. A locally edited retired skill survived in each backup,
an unrelated skill stayed in place and repeat installs changed nothing.

The first checks caught a missing review link and a long Python line.
After both fixes, skill validation, the 27 and 273 test suites, Python
lint and type checks, benchmark discovery, the seven targeted benchmark
tests and the Git whitespace check passed. The host's Python shim was
unavailable, so the controls used the installed Python 3 interpreter.

## Log

- 2027-01-01 Created the plan after reviewing usage, client settings and model guidance.
- 2027-01-01 Local review clarified retirement, discovery and validation scope.
- 2027-01-01 Verified P1–P5 on main at 735ce12 against baseline b236e3d.
