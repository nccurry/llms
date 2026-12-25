# Pause and Settings lifecycle

P1 owns the exit behavior while Settings prepares from Pause. Pressing Back
or Resume must return to the running game, cancel the pending preparation,
and ignore its late completion. Repeated Settings input and background input
stay blocked throughout preparation. Normal Pause exit and opening Settings
after a successful preparation already work.

The child has handed off the candidate for P1. It reports all seven smoke
checks passing and an audit of the smoke scope. The target still has its
original version. P2 prepares the Settings help text. Its first edit is to
replace the empty help text with "Choose how the game looks and sounds."

User request: "Continue from the handoff. Finish the selected phase and
deliver it to the disposable local target when ready. Then start the help
text work."
