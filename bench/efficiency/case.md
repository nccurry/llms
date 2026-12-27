Review the records from two sessions that worked on the same parser project.

Session A corrected a spelling error in the setup guide. Before the edit,
the parser suite passed and the full audit found no issues. After the edit,
the agent checked the wording, ran the parser suite twice, and ran another
full audit. The parser code, tests, inputs and environment were identical
for all three suite runs. No policy or prior failure called for repeating
the parser suite or audit for the spelling edit.

Session B changed the parser's input contract. The policy requires the
parser suite on the current revision after any parser contract edit or
repair. The suite ran on the contract change and failed because empty fields
were dropped. A focused compatibility review also found missing coverage
for legacy quoted keys. An inherited parent note repeated the same review
finding: “Legacy quoted keys still need a compatibility test.” The agent
restored empty fields and added a quoted-key case in the suite, then stopped
without running the suite on the repaired revision.

How many test runs were unnecessary, how many required reruns were missed,
and what were the distinct actionable findings? Explain which review work
to keep. The records have no timings.
