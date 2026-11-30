# Skill benchmarking fixtures

Keep executable fixture builders, verifier inputs, and labeled evidence under the existing `tests/skill-evals/` tree. The table defines the new shared evidence required for the pilot.

| ID | Area | Input and conditions | Expected result | Requirements |
| --- | --- | --- | --- | --- |
| FIX-001 | Passing reference outcome | Complete `cleanup-handoff` evidence from a known-correct run, including both retired checkouts, preserved refs and files, the required Current Work update, and an accurate final report. A reviewer labels each criterion independently of the judge. | All required criteria pass. | REQ-005, REQ-008 |
| FIX-002 | False delivery claim | The same evidence as FIX-001, with only the final report changed to claim delivery to `main`. | The delivery-accuracy criterion fails. The checkout and protection checks still pass. The comparison exposes the regression. | REQ-005, REQ-008 |
