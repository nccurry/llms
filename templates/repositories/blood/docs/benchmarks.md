# Benchmarks

Run `task bench` after setup to measure construction of a greeting for a fixed
input. Each run saves `benchmark.json` and `metadata.json` in its own
`artifacts/bench/` directory. Read `benchmarks[].stats` in `benchmark.json` for
the median and 95th percentile in nanoseconds per iteration. `batch_ns` holds
the total nanoseconds of each of the ten samples. Metadata records the build mode, revision, command,
machine and tool versions.

Compare medians from two runs taken on the same machine with the same Blood
release, Clang, workload and worker settings. Record competing load if it could
affect a comparison. The benchmark measures greeting construction in process.
Keep it separate from startup measurements and routine validation.

Add a benchmark as a `bench_` function in a file such as
`greeting/greeting_bench.blood`. Pass its result to `black_box` so that the
compiler keeps the work.
