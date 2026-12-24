using BenchmarkDotNet.Attributes;

namespace Sample.Benchmarks;

[InProcess]
[MemoryDiagnoser]
public class GreetingBenchmark
{
    [Params("Ada")]
    public string Name { get; set; } = "";

    [Benchmark]
    public GreetingResult CreateGreeting() => Greeting.Create(Name);
}
