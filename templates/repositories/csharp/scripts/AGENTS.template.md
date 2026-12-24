# Script agent instructions

- Keep simple invocations in Task. Use scripts for branching, process handling
  and cleanup.
- Resolve project paths from the entry point. Pass child arguments as separate
  values and preserve their exit status. Keep machine-readable output and
  diagnostics on separate streams.
- Give each invocation its own temporary files. Keep failure reports available
  and remove only temporary paths created by that invocation.
- See [script conventions](../docs/scripts.md) for examples. Run `task lint`
  and exercise the changed entry point from a path containing spaces.
