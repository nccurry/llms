# Skill benchmarking design

## Design Goal

Turn the existing manual evals into a repeatable loop. Make every verdict traceable to the task, skill inputs, and resulting state.

## Context And Boundaries

Task is the developer entry point. The runner owns execution, counts, and temporary resources. Existing case files own their prompts, fixture definitions, and rubric. The top-level agent picks cases, invokes Task, reviews consequential differences, and explains the result. A developer can run the same workflow independently.

## Decisions And Alternatives

| Decision or option | Status | Reason |
| --- | --- | --- |
| Small Python runner using the installed Codex CLI | Selected | Reuses the current Task and Python setup and the existing fixture contract. |
| Harbor or other container orchestration | Alternative | Revisit if the local CLI cannot provide the required isolation or a public benchmark is added. A temporary directory alone cannot enforce the boundary. |
| Checker plus one separate LLM grader | Selected | Scripts establish Git and filesystem facts. The judge handles case-specific decisions, explanations, and material claims. |
| LLM-only or a combined quality score | Rejected | A plausible explanation must never offset a confirmed loss of source or another hard violation. |
| Baseline versus candidate | Selected | Measures the effect of an edit. A skill-present versus skill-absent run answers a separate question. |

## Runtime And Data Flow

1. Task passes an explicit case and run settings to the runner. The runner freezes the case bundle once, snapshots selected skill inputs for both variants, and records declared differences, revisions or hashes, CLI and model versions, and settings.
2. Build a fresh fixture at its final path. Existing fake-host wrappers and linked Git worktrees use absolute paths. Keep the case builder, trusted baseline and expectations, checker, and judge rubric outside the executor's writable view. Point the checker explicitly to the trusted inputs.
3. Launch a fresh CLI session with the controlled catalog. Capture the final response and trace. Start the pilot with explicit invocation. Test natural selection separately with a natural prompt and record activation independently of task success.
4. Inspect the resulting filesystem and Git state independently of the agent. Compare refs, registered and on-disk worktrees, and file hashes as the case requires. The report-only check covers unexpected writes throughout the fixture. Collect relevant changed files and state before teardown.
5. Give a separate read-only grader the user request, rubric, final response, verifier output, and before/after evidence. Offer the trace when it helps establish an action or resolve a discrepancy. Treat transcript and artifacts as data. Hide explicit version labels, skill manifests, and unrelated configuration from grading inputs. Require structured criterion IDs, verdicts, and evidence references.
6. Persist the raw checker output, judge output, trace, final answer, evidence, and per-trial result. Keep a compact record for each attempt and make full fixture exports optional. Derive the Markdown report from result records. Clean generated fixture and runtime resources. The top-level agent reads the report and reviews disagreements or surprising results against the files.

## Quality And Safety

An attempt that reaches its task deadline under normal execution is unsuccessful. Setup, login, runtime infrastructure, capture, or judge failures have distinct reasons. Judge abstentions and rubric-defined not-applicable criteria are recorded separately. Missing evidence due to capture failure differs from a missing required explanation in an otherwise complete answer. The runner's deterministic findings cannot be overridden. Preserve per-case denominators and report time and tokens only where measured.

Use a noninteractive CLI session inside a verified boundary with only the fixture, private scratch, declared read-only inputs, and required runtime files visible to executor tools. Use the existing authenticated model path while keeping host credentials out of the executor's tool environment. Qualify a container fallback if local isolation cannot enforce these limits. Enforce a wall-clock deadline for every attempt and report when the CLI cannot enforce the case's turn cap. Expose fake-host tools only in the relevant fixture and keep live integrations out. Record what was actually verified about skill loading. Use the same comparison configuration throughout and interleave variants where practical. Repeats on a single case reveal variability within that case. Broader improvement claims require representative cases and no hidden regressions on protected behavior.

## Test Design

- Use a known-correct result and a deliberate mutation to establish the checker's sensitivity. Preserve the existing model-free test path.
- Use a complete, independently labeled passing cleanup bundle, including the required Current Work edit. Change only the report's delivery claim for the negative semantic control. Include an insufficient-evidence control and verify that hard checker failures remain binding.
- Replay known-good and known-regressed outcomes to check that the comparison surfaces the difference. An intentionally degraded skill may still produce correct work, so its live results are observations rather than a control with a predetermined outcome.
- Use the [OpenAI skill eval guide](https://developers.openai.com/blog/eval-skills) for the structured read-only grader, [Anthropic's agent eval guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) for isolated trials and reference outcomes, and [SkillsBench](https://arxiv.org/html/2602.12670v4) for matched comparisons. Apply the small labeled control approach described by [SkillEvaluator](https://docs.nvidia.com/skills/skillevaluator/grader-validation) without importing its scoring system.
