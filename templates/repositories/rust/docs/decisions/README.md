# Decisions

Keep Task as the entry point for required checks on developer machines and in
CI. This keeps the command and its dependencies visible in one place when the
checks change.

Use Rust's standard library for parsing the command and testing the greeting.
Keep process management and Criterion dependencies in the test and benchmark
targets. Revisit argument parsing when the command needs shared conventions
or more options.

Add a decision here when a change has a lasting trade-off. Record the choice,
the reason and when to revisit it.
