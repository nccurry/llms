# Benchmarks

Run `task bench` after setup to measure one counter advance from a fixed
starting count. Each run saves `benchmark.txt`, a native BenchmarkDotNet
report and `metadata.json` in a new directory under `artifacts/bench/`.
Read the reports for samples, units, allocations, tool versions, command,
build mode and revision.

Compare runs from the same machine with the same toolchain, workload and
worker settings. Record competing load if it could affect the comparison.
The benchmark measures the pure simulation in process in a Release build.
Keep it separate from game startup, rendering and routine validation.
