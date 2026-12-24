# Benchmarks

Run `task bench` after setup to measure construction of a greeting for a fixed
input. Each run saves `benchmark.txt`, `metadata.json` and the native Criterion
report in its own `artifacts/bench/` directory. Read `greeting/new/sample.json`
for the ten sample times in nanoseconds and their iteration counts. Metadata
records the build mode, revision, command, machine and tool versions.

Compare Criterion estimates in two runs taken on the same machine with the
same toolchain, workload and worker settings. Record competing load if it
could affect a comparison. The benchmark measures greeting construction in
process. Keep it separate from startup measurements and routine validation.
