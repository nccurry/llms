# Benchmarks

Run `task bench` after setup to measure construction of a greeting for a fixed
input. Each run saves `benchmark.txt` and `metadata.json` in its own
`artifacts/bench/` directory. Read both files for sample units, allocation
counts, tool versions, command, build mode and revision.

Compare runs on the same machine with the same toolchain, workload and worker
settings. Run the pinned benchstat with the actual paths from two runs. For
example, with the pinned tools on PATH:

```sh
go tool benchstat "artifacts/bench/before/benchmark.txt" "artifacts/bench/after/benchmark.txt"
```

Record competing load if it could affect a comparison. The benchmark measures
greeting construction in process. Keep it separate from startup measurements
and the routine validation suite.
