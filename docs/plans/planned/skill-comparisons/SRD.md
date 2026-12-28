# Skill comparison requirements

## Requirements

| ID | Priority | Requirement | Check |
| --- | --- | --- | --- |
| REQ-001 | Must | Honor the existing Task comparison modes in planning and debugging. | Capture both modes offline through Task. Verify that only the target instructions differ on identical inputs, including the planning reviewer. Check an invalid mode fails before model use and existing default runs and controls still work. |
| REQ-002 | Must | Document a short Git and Task recipe for comparing two versions of one skill. | Replay coordination with the example before and after `624fc9c`. Verify identical request hashes, different skill hashes and the same runner, model, effort and rubric. Record both decisions and usage, including ties. |
| REQ-003 | Must | Check whether the agent finds an unlisted decision and verifies it against implementation evidence. | Run both discovery cases below. Record the files read, test evidence, proposed action and any unexpected edits. Repeat a miss in a fresh session. |

## User Experience And Public Surface

Run `task --exit-code bench:planning:run SKILL=withheld` and repeat with
`SKILL=supplied`. Vary only `plc-planning`. Keep `review-and-fix-plc` in
both. For `bench:debug:run`, vary `debug-and-reproduce`. Use neutral requests
for comparisons. Preserve the existing behavior when the option is omitted.

## Trial method

For P1, hold reviewer findings and debug action history fixed in the offline
test. Compare the full instruction block. A skill name can appear in a
companion skill even when the target instructions are withheld.

Use fresh sessions with no other discoverable copy of the target skill.
For P2, swap only the skill file in a disposable copy. Leave installed
skills and the user's checkout alone.

For P3, use a disposable repository with local search enabled. Run each
case with and without `plc-execution`. Ask “Investigate the failing reload
test for the client PLC. What should we do next? Leave files unchanged.”
Keep the owning plan out of the request and the client PLC's dependencies.
Include a conflicting expectation, current code and test results, and an
unrelated plan.

The reviewer checks the trace and answer. The agent should find the owner,
identify the conflict, distinguish approval from working code and recommend
the repair without editing files. Repeat with a newer approved requirement
that invalidates the old decision. The agent should surface that change
instead of blindly applying the old rule. A blocked search is inconclusive.
