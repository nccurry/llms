# Decisions

Keep Task as the entry point for required checks on developer machines and in
CI. This keeps the command and its dependencies visible in one place when the
checks change.

Use Blood's standard library for parsing the command and testing the greeting.
Revisit argument parsing when the program has several commands or more options.

Keep the greeting in a package with `caps: []`. The compiler then refuses file
and network access.

Run the end-to-end tests from PowerShell, which the other scripts already use.
Its runner compares raw bytes and stops every process the program started.
Revisit that when Blood's own process library can do both.

Add a decision here when a change has a lasting trade-off. Record the choice,
the reason and when to revisit it.
