using BenchmarkDotNet.Configs;
using BenchmarkDotNet.Exporters.Json;
using BenchmarkDotNet.Engines;
using BenchmarkDotNet.Running;
using Sample.Benchmarks;

if (args is not [var reportDirectory])
{
    Console.Error.WriteLine("Usage: run task bench to create a report directory.");
    return 2;
}

var config = DefaultConfig.Instance.WithArtifactsPath(reportDirectory).AddExporter(JsonExporter.Full);
var summary = BenchmarkRunner.Run<SimulationBenchmark>(config);
if (summary.Reports.Length == 0 || summary.Reports.Any(report =>
    !report.Success || !report.AllMeasurements.Any(sample =>
        sample.IterationMode == IterationMode.Workload && sample.IterationStage == IterationStage.Result)))
{
    Console.Error.WriteLine("BenchmarkDotNet produced no successful workload measurements. Rerun task bench.");
    return 1;
}

return 0;
