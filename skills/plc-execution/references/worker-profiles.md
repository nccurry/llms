# Assignment and review by model

Apply the profile named by the selected wrapper to the shared
[child assignment](child-assignment.md) and [parent review](parent-review.md).
The PLC defines scope, evidence, and the delivery endpoint.

## Bounded workers

For Luna and Haiku, give one bounded behavior change or a set of closely
related edits. Include the relevant source entry points, owned paths, and
checks that will prove the result. Give the worker enough context to follow
usage across file boundaries. For a coupled block, settle the interface or
implementation decision before dispatch and keep the block with one owner.

For review, compare the handoff with every assigned acceptance check, including
behavior the diff may have omitted. For a repair, identify the concrete
finding and the check or observation that will verify the fix. Follow the
preset's model settings during repairs.

## Terra

Give Terra a focused change and the relevant behavior checks. When output is
visual, include the design or current rendering, the target surfaces, and any
relevant viewports or states. Ask for representative before-and-after rendered
evidence where useful. Review the rendered result and its underlying behavior.
For example, check that a button both fits and performs the intended action.

## Coherent phases

For Sol, Sonnet, and Opus, assign a coherent phase or block with clear interface
ownership, consumers, and failure paths. Give the worker room to choose the
implementation within the agreed constraints. Review changes to contracts and
assumptions against connected code and verify the affected integration paths.

## Astra workers

Give one Astra worker ownership of a behavior from investigation through
verification when the cause or best implementation is unclear. Specify the
observable failure or goal, contracts to preserve, and boundaries of the
worker's checkout. Let the worker trace producers and consumers and choose
among local fixes. If a fix needs a new shared contract, bring the evidence,
options, and recommendation to the manager before changing it.

Ask for the observation that distinguishes the chosen explanation from a
plausible alternative. For example, if a retry duplicates a write, test what
happens when the write succeeds but the acknowledgment is lost. The manager
should independently trace the critical assumption in the code.

## Manager review

With a Sol or Opus manager, agree on interfaces before splitting a feature.
Check the combined behavior at the consumer. When the manager and worker
use the same model, try a counterexample the worker did not use.

For a long Opus assignment, check that later edits still respect earlier
decisions.
Keep open design questions with the manager for bounded Luna or Haiku work.

## Astra and Fable managers

Spend manager effort on architecture decisions, cross-repository contracts,
and difficult acceptance calls. Give workers concrete assignments after
settling decisions they depend on. Use handoffs and specific findings to steer
implementation and keep routine choices with the owner.
