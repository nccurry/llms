# Skill workflow design

## Design Goal

Make the usual request short. Put each decision in the skill that already has the evidence to make it.

## Decisions And Alternatives

| Decision or option | Status | Reason |
| --- | --- | --- |
| Add one skill for coordination across independent conversations | Accepted | A single plan or review rarely shows who else is working on the same change. |
| Keep execution, status, merge order and cleanup with their current owners | Accepted | A second set of delivery rules would drift. |
| Reuse installer reports and local comparisons | Accepted | They already cover supporting files, target differences and recovery. |
| Add a background coordinator, installation database or session collector | Rejected | On-demand inspection answers the questions without persistent access or new state. |
| Add separate skills for every writing sequence or dependency update | Rejected | Keep project decisions in the active plan. Use existing research, dependency review and repository update commands. |

## Building Blocks

### Choose the right owner

Follow [Agent Skills authoring guidance](https://agentskills.io/skill-creation/best-practices) on keeping each skill focused. Use a descriptive name and short selection guidance. [Codex discovery](https://learn.chatgpt.com/docs/build-skills) varies by client version, so test the name as well as the description.

| Question | Where the answer belongs |
| --- | --- |
| Who is working on related changes? | `coordinate-workstreams` reads relevant plans, Git worktrees, reviews and available assignment records. It labels unconfirmed ownership and recommends an order. |
| Which review can merge first? | `plc-mr-review` checks current revisions, targets, dependencies and combined behavior. Coordination links to that assessment. |
| How far may the agent proceed? | `plc-execution` uses the existing work list and Current Work. Preserve selected presets and per-item delivery goals across a resume. |
| Should the plan change? | `plc-checkpoint` compares demonstrated behavior to the original goal at meaningful milestones. Routine progress questions stay brief. |
| What can be removed? | `plc-wrapup` uses existing cleanup rules for its own work. Reserve `clean-stale-worktrees` as a separate request for broader housekeeping. |
| Why did a task take so long? | `review-agent-session` compares a named set of sessions. Use observed waits, repeated checks, interventions and defects found when available. |

Use one integration owner for shared changes. Parallel work helps most when assignments can proceed independently, as discussed in [Anthropic’s scaling study](https://www.anthropic.com/institute/scaling-agents). Sequence only the steps that compete for a file, interface or test environment.

Limit discovery to the requested work. Treat notes and transcripts as evidence, never as permission. Before relaying a dependency, verify the recipient and share only what that owner needs. Follow [OpenAI’s handoff guidance](https://developers.openai.com/api/docs/guides/agent-builder-safety/) when testing this boundary.

### Make maintenance predictable

Keep [Task](../../../../Taskfile.yml) as the entry point. Summarize each target from the installer’s existing action records. Collapse unchanged entries and retain individual changes, warnings and recovery details. Follow the [CLI Guidelines](https://clig.dev/) on concise output and useful errors.

Show the source revision and local modifications when known. Use the existing installation record for ownership. Compare actual contents with the checkout, including referenced files. Avoid treating the checkout revision as proof of what was last installed. An unavailable external source or shadowing copy needs its own explanation.

### Write for someone with a task

Let the README answer “How do I start?” and “What should I ask next?” Give each longer explanation one home. Use [GitHub’s README guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) for navigation and [Google’s style guide](https://developers.google.com/style/highlights) for voice and structure.

## Test Design

Keep deterministic checks for file changes, ordering, permissions and failure recovery. Use a human reader for clarity. [Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills) recommends realistic prompts and clean contexts. [Anthropic’s evaluation guide](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) distinguishes what an agent says from the state it actually leaves behind.

Use existing replays for behavior and a small live comparison for discovery. Include [similar requests that need different skills](https://agentskills.io/skill-creation/optimizing-descriptions). Keep inputs stable between versions. A single comparison can expose a regression. It cannot establish a general productivity gain.

For a requested session review, use the available evidence to answer one specific question. For example, compare time spent implementing a change with time waiting for delivery. Where relevant, count agent assignments per delivered change, repeated checks, actionable findings per pass or user interventions per phase. Exclude inherited messages and separate exploration from delivery. Report missing data instead of estimating savings.
