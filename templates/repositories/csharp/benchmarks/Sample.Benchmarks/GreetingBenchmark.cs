using BenchmarkDotNet.Attributes;

namespace Sample.Benchmarks;

[InProcess]
[MemoryDiagnoser]
public class GreetingBenchmark
{
    [Params("Ada")]
    public string Name { get; set; } = "";

    [Benchmark]
    public string CreateGreeting() => Greeting.Create(Name);
}
