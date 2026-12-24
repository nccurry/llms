using BenchmarkDotNet.Attributes;
using Sample.Core;

namespace Sample.Benchmarks;

[InProcess]
[MemoryDiagnoser]
public class SimulationBenchmark
{
    [Params(0)]
    public int StartingCount { get; set; }

    [Benchmark]
    public int AdvanceCounter() => Counter.Advance(StartingCount);
}
