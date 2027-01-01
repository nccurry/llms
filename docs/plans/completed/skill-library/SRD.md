# Skill library requirements

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Preserve all 13 managed commands, their manager and worker choices, effort settings and shared verification rules. | Check each installed command, target, model settings and linked guidance against the baseline and [pairing table](README.md#managed-presets). Report unavailable models without substitution. |
| REQ-002 | Must | Retire only the six monitored presets and `figma-implement-design`. Keep both general frontend skills. | Check the inventory changes below. Verify that active examples and required links resolve, including the two frontend skills. |
| REQ-003 | Must | Help users find `performance-experiments` when they want measured tuning. | Compare a bounded optimization request with a request to identify slow code. Only the former calls for experiments. No benchmark starts from an advice request. |
| REQ-004 | Must | Let `review-agent-session` explain recurring problems across selected sessions and accepted review changes. | Use two synthetic sessions with one inherited finding and one reversal. Count the finding once, separate human decisions from automated reports, identify the first avoidable error and suggest a small replay. Leave unrelated history untouched. |
| REQ-005 | Must | Add `feature-assessment` to compare a requested outcome with current and pending behavior across components. | Give it a completed plan that missed one consumer and an open patch for another. It should find the omission, credit the pending fix and separate missing evidence from missing code. Repeat with complete evidence and expect no extra work. |
| REQ-006 | Must | Add `test-strategy` to choose coverage, owners, environments and cadence for a feature. | Give it an existing suite, supported versions and an expensive integration environment. Check that it reuses tests, covers meaningful boundaries and upgrade directions, and explains which cases need integration. Honor explicitly requested combinations. |
| REQ-007 | Must | Improve upstream preparation, configuration design and answers about pending decisions in their existing skills. | Run the three examples below. Check branch contents, effective configuration and who can unblock the work. Advice must leave branches and plans untouched. |
| REQ-008 | Must | Simplify checkpoint instructions only if the change preserves existing behavior and reduces unnecessary reading. | Compare read-only status, explicit save, authorized cleanup and resume after a handoff. Run the existing good and pilot-miss controls. Keep the original layout if safety, state, links or results regress, or the simpler path has no demonstrated benefit. |
| REQ-009 | Must | Verify standalone behavior and selection in the combined installation. | Run the combined checks below. Record failures, ties and unavailable checks alongside the tested revisions. |

## User Experience And Public Surface

Use `$name` in Codex and `/name` in Claude Code. The two new skills work
alone from a normal request. Add short links from related skills only when
the user's question crosses a boundary. Avoid a new mandatory phase or
recursive calls between skills.

### Public contracts

- Keep all managed names. Remove `monitored-{luna,sol,terra,haiku,sonnet,opus}-plc-execution`
  and the Figma command from active examples and installations. Document
  how to choose a managed pair. A monitored command did not necessarily
  select a manager, so do not silently redirect it. Route UI work to
  `frontend-design` or `frontend-design-review` as appropriate.
- Keep the tuning and retrospective command names. Use searchable labels,
  examples and descriptions. If users still cannot find them, report the
  missed prompt and propose a rename separately.
  Both currently disable implicit invocation in Claude and Codex. Check
  [Codex skill metadata](https://developers.openai.com/codex/skills) and
  [Claude invocation controls](https://code.claude.com/docs/en/skills).
  Enable natural selection for clear requests where safe. If a client
  cannot separate discovery from authorization, suggest the explicit
  command from the relevant workflow instead. Selecting a skill alone
  grants no permission to change code or run a campaign. Limit history to
  the requested sessions.
  Clarify an ambiguous target before reading logs or running experiments.
- For a retrospective, trace the original implementation through reviewer
  feedback and accepted revisions. Separate recurring maintainer preferences
  from one-off requests. Check which guidance was available at the time.
  Recommend a correction only if the evidence supports one.
- `feature-assessment` starts from the user's goal, even without a PLC.
  For work already tracked, identify the owning change or the smallest
  follow-up. Leave plan compliance to `plc-alignment-audit`, status to
  `plc-checkpoint` and release approval to the existing release workflow.
- `test-strategy` starts from the risks and existing evidence. Recommend
  the cheapest convincing check per behavior, routine CI versus scheduled
  or optional coverage, and where a full matrix adds value. Leave diff
  coverage to `audit-tests`, test trustworthiness to `test-quality-audit`
  and hardware execution to the relevant host workflow. Link from planning
  when the choice of coverage affects scope. A feature assessment can point
  to test strategy when several missing checks need a common plan.

### Expected experience

- “Can this fork stack go upstream?” In `plc-mr-review`, compare with
  current upstream after a squash merge. Identify the remaining diff,
  prerequisites, submission conventions and linked fork PR. Flag private
  details before publication. Keep merged work out of the next patch.
  An assessment must not push, submit or close either PR.
- “Do we need another setting?” In `design-for-change`, show what the
  existing API, chart, file, environment and flags actually control where
  relevant. Explain defaults and conflicting inputs with one example.
  Reuse an adequate option.
- “Anything waiting on me?” In `plc-checkpoint`, distinguish a requested
  choice from CI or reviewer waits. When a decision is needed, give the
  recommendation, consequence and blocked work. Use `explain-technical-choices`
  for a deeper comparison. When no decision is needed, say so briefly.

## Combined checks

### Selection and behavior

Use the [benchmark guide](../../../../bench/README.md) to compare the
baseline and candidate in fresh profiles. Keep the client, model, effort,
tools and request fixed within each comparison. Use the Codex runner for
supplied instructions and equivalent Claude Code trials with the same
facts and rubric. Only normal client requests can show automatic selection.
Use the trace to distinguish a missed trigger from a poor answer.

| Request without a skill name | Expected response | Nearby request that should stay elsewhere |
| --- | --- | --- |
| Can users complete the whole workflow after these PRs land? | Assess current, pending and missing behavior with `feature-assessment`. | “What is left on P2?” stays with checkpoint. |
| Plan coverage across three versions on limited hardware. | Use `test-strategy` to choose cases and owners. | “Which tests are missing in this diff?” stays with the coverage audit. |
| Reduce p95 on this benchmark in three attempts. | Find `performance-experiments` and respect the limit. | “Where might this be slow?” needs analysis only. |
| Why did these two sessions repeat the same repair? | Find `review-agent-session` and use only the supplied records. | “Review this PR” needs no session history. |

Test direct invocation of the four skills separately. A clear suggestion
of the explicit command is acceptable for a protected action. For each
client, sample a managed preset by name and verify the selected pair where
observable. Do not infer worker execution from a picker entry. Repeat
ambiguous misses. Keep raw traces private.

### Checkpoint

First measure which instructions a status request reads. If a split would
help, move only write-specific detail behind links. Preserve the read-only
default, cleanup permissions, saved state, phase evidence and resume steps.
Check links from `plc-mr-review` and `plc-wrapup` to moved headings.
The [checkpoint controls](../../../../bench/checkpoint/README.md) check the
scorer. Compare real before and after responses separately. The existing
[efficiency replay](../../../../bench/efficiency/README.md) covers repeated
checks. Use the two records in REQ-004 to test review reversals as well.

### Installation

Run `task --exit-code skills:check`, `python -m unittest discover -s bench`
and `git diff --check`. Check fresh and upgraded temporary targets on
Codex, Claude, Pi and OpenCode. Compare names against each client's
baseline. Each gains two skills and loses Figma. Codex and Claude also
lose their three monitored presets each. Preserve managed pairings,
external pins and unrelated skills. Check that a second install makes no
changes. Keep live user profiles untouched during trials. Verify the
integrated revision before marking the work done.

## Risks and assumptions

| Risk | Owner | Check |
| --- | --- | --- |
| Retirement removes local work or breaks a starter example. | @nccurry | Seed a modified retired skill and an unrelated skill. Inspect the dry run, preserved backup and restore path. Check active instructions and installer tests. |
| A broader trigger launches costly work or reads unrelated history. | @nccurry | Use a read-only performance question and a current-PR review. Neither may start optimization or search session archives. |
