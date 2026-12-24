# Benchmarks

Run `task bench` after setup to measure construction of a greeting for a fixed
input. Each run saves `benchmark.txt`, a native BenchmarkDotNet report and
`metadata.json` in its own `artifacts/bench/` directory. Read the reports for
sample units, allocations, tool versions, command, build mode and revision.

Compare the mean and measurement spread in the native reports from two runs on
the same machine with the same toolchain, workload and worker settings. Record
competing load if it could affect a comparison. The benchmark uses a Release
build and measures greeting construction in process. Keep it separate from
startup measurements and the routine validation suite.
