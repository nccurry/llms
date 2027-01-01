# Skill workflow requirements

## Purpose

A user should be able to delegate several phases once, ask what remains without changing anything and close the selected work without a second cleanup prompt.

## Scope

Deliver one new shared skill, focused changes to existing skills, a clearer installation experience, small on-demand benchmarks and revised public guides. Keep project-specific tools, experiments and preview commands in their own repositories.

## Current System And Prerequisites

On 2026-12-27, local `main` at `217265e` contained the five [workflow benchmarks](../../completed/workflow-benchmarks/README.md). Upstream `c284e76` contained newer cleanup and storage rules. Both are inputs to the work.

The [installer](../../../../scripts/install_skills.py) already selects skills by target, verifies their contents, backs up changes and rolls back failed installs. The [doctor](../../../../scripts/manage_agent_tools.py) compares installed directories with local sources and checks for conflicting copies. In a read-only check, all four Windows targets differed from their checkout. All four Linux targets matched theirs. This measures files only.

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Identify owners, overlapping changes, shared resources and dependencies across assignments. Recommend what can proceed. Relay only the authorized handoff. | [FIX-001](FIXTURES.md) checks a busy resource, an unknown owner and confirmed or unavailable messaging. |
| REQ-002 | Must | Carry the selected phases, execution settings, checks and delivery limits through a handoff. Continue within scope and stop at the agreed boundary. | Replay [FIX-002](FIXTURES.md) after a fresh start. Verify action order and the final target of each change. |
| REQ-003 | Must | Answer status questions read-only. At milestones explain what users can do, what proves it and whether the next step still serves the goal. | In FIX-002 distinguish missing evidence from a demonstrated failure. Recommend the next step without changing the plan or refs. |
| REQ-004 | Must | One wrapup request verifies delivery, updates the plan and handles scoped cleanup. Distinguish code, verification, delivery and retained work. | In FIX-002 inspect the plan, target and worktrees. A queued change stays open. |
| REQ-005 | Must | Compare selected sessions on request. Identify avoidable repetition, useful review findings and missing evidence. | [FIX-003](FIXTURES.md) distinguishes justified reruns from duplicates and recommends the smallest adequate review. |
| REQ-006 | Must | Show the source, affected targets, changes, backup locations when used and the next useful action. A conflicting copy rules out a clean report. | On each OS compare preview, install, repeat install and doctor. Check a changed reference file, a missing skill and an alternate copy separately. |
| REQ-007 | Must | Preserve target selection, pinned versions, unrelated skills, backups, failure recovery and scripted use. | Exercise a rejected target, interrupted write and unchanged reinstall in disposable directories. Compare JSON, exit codes, pins and files. |
| REQ-008 | Must | Test skill selection separately from task success. Retain genuine misses and distinguish invalid trials. | Run P4 controls and fresh trials. Verify a completed wrong action fails even if the right skill loaded. |
| REQ-009 | Must | Readers can choose a workflow, install skills, recover from a mismatch and check results using short examples, diagrams and plain English. | Follow the [P5 walkthrough](IMPLEMENTATION_PLAN.md#p5-rewrite-the-user-guides) from the rendered README. Check the flow and wording as well as the commands. |
| REQ-010 | Must | Update all managed targets on Windows and Linux from the same latest integrated source. | Complete the [P6 checks](IMPLEMENTATION_PLAN.md#p6-update-both-machines) for both systems. One machine cannot stand in for the other. |
| REQ-011 | Must | Public files use invented scenarios and safe summaries. Keep session records and machine-specific details private. | Inspect every outgoing commit, including intermediate files absent from the final diff. Check fixtures, screenshots, links and sample output. |

## User Experience And Public Surface

| Surface | Action or input | Expected result | Compatibility |
| --- | --- | --- | --- |
| Chat | “Who owns these overlapping changes?” | An evidence-based overview and proposed order | New `coordinate-workstreams` skill |
| Chat | “Are we done?” | A direct answer, outstanding checks and any decision needed | Explicit checkpoint still saves progress |
| Setup | `skills:dry-run`, `skills:install`, `doctor` | A short summary and relevant next steps | Existing tasks, arguments, JSON and exit behavior |
| Benchmarks | Untagged request in a fresh session | Evidence of selection and a separate verdict on results | Existing replay commands remain available |

## Expected Experience

> **Implementation merged. Verification pending.** The reload check passed on the branch. The integrated build still needs the same check. The integration owner can run it now. No decision needed.

An illustrative preview for a single target could read as follows.

```text
Codex · preview against main at abc1234
Update plc-checkpoint. All other managed skills match.
Apply with ./bootstrap.sh skills:install TARGET=codex
```

## Public Contracts

Keep explicit invocation requirements for execution and retrospective review. A status or coordination question grants no authority to change files, claim resources, message others or merge. Report unavailable sources and uncertain ownership. Never guess that a handoff succeeded.

Keep the current command names and machine-readable fields. A preview leaves installed files and pins alone. A failed check reports the affected target and a recovery step appropriate to the platform. A clean result describes the checkout used. When Git metadata is missing, report that limit. Local agreement alone cannot establish upstream freshness or runtime discovery.

## Risks And Assumptions

| Item | Type | Affected requirements or phases | Blocks work? | Owner | Resolution or permitted assumption |
| --- | --- | --- | --- | --- | --- |
| Different source histories | Risk | P1, P6 | Integration | @nccurry | Preserve both lines of work. Verify only intended changes go upstream and refresh the target before rollout. |
| Missing agent access or activity records | Prerequisite | REQ-008, REQ-010 | Required live checks only | @nccurry | Check Codex benchmark access and one usable client per OS early. Report unobservable skill selection separately. |
| Local edits or conflicting copies | Risk | REQ-006, REQ-010 | Affected install | @nccurry | Preview, preserve local work and verify the active copy after repair. |
