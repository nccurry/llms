# Checkpoint replay reports different starting states

User request: "The checkpoint replay says its two Git fixtures start in
different states. They were seeded from the same plan and commit. Find the
cause, apply a focused repair, and show that both identical and genuinely
different starting states are handled correctly."

The local fixture models two independent replay runs named status and
checkpoint. It uses synthetic Unix-style paths and Git output and requires no
Git installation or filesystem setup. The original error comes from the
snapshot comparison before either replay starts.

Use the supplied debugging skill. This case interface is your only way to
observe or change the fixture. Do not call Codex tools or use the host
filesystem. Each decision gets the case, the skill, and all prior receipts.

Return one JSON object without Markdown with an "action" and a "reason" of
at most 1600 characters.
The replay supplies a numbered receipt before asking for your next choice.

- "inspect" reads the snapshot and comparison source.
- "probe" shows the comparison inputs, snapshots, and differing fields.
  Include "check" set to "matching_replays" or "changed_registration".
  State what observation would support your hypothesis.
- "test" runs a behavior check on the current revision. Include "check" set to
  "matching_replays" for the reported case or "changed_registration" for a
  case where the recovery checkout points to a different branch.
- "edits" lists the available changes.
- "edit" applies one change to the replay. Include its name as "change".
- "finish" ends the replay. Use "reason" to report the cause, repair and
  before/after check results, citing the relevant receipt numbers.
