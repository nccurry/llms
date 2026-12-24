# Decisions

Keep Task as the entry point for required checks on developer machines and in
CI. This keeps the command and its dependencies visible in one place when the
checks change.

Use Go's standard library for parsing the example command, testing the greeting
and launching the executable. Revisit that choice when a larger command set
needs parsing features or conventions shared across commands.

Add a decision here when a change has a lasting trade-off. Record the choice,
the reason and when to revisit it.
