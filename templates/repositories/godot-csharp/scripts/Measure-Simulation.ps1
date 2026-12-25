<#
.SYNOPSIS
Measures the simulation benchmark and records its environment.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $Project
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$root = Split-Path -Parent $PSScriptRoot
$insideWorkTree, $gitPrefix = & git -C $root rev-parse --is-inside-work-tree --show-prefix 2>$null
if ($LASTEXITCODE -ne 0 -or $gitPrefix -or $insideWorkTree -ne 'true') {
    throw 'Benchmark metadata needs a Git checkout. Use the owning Git environment or mount its linked metadata and rerun task bench.'
}
$revision = & git -C $root rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'Commit the project to record a benchmark revision and rerun task bench.' }
$changes = & git -C $root status --porcelain
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$runPath = Join-Path $root "artifacts/bench/$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$build = @('build', $Project, '--no-restore', '-c', 'Release', "-maxcpucount:$env:STARTER_BUILD_JOBS")
$command = @('run', '--project', $Project, '--no-build', '--no-restore', '-c', 'Release', '--', $runPath)
$log = Join-Path $runPath 'benchmark.txt'
& dotnet @build
if ($LASTEXITCODE -ne 0) { throw 'Benchmark build failed. Review the diagnostic and rerun task bench.' }
& dotnet @command | Tee-Object -FilePath $log
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine("Benchmark failed. Rerun task bench. Report: $log")
    exit $code
}

$reports = @(Get-ChildItem -LiteralPath (Join-Path $runPath 'results') -Filter '*-report-full.json' -File)
if ($reports.Count -ne 1) { throw "Expected one BenchmarkDotNet JSON report. Rerun task bench. Report: $log" }
$report = Get-Content -LiteralPath $reports[0].FullName -Raw | ConvertFrom-Json
$measurements = @($report.Benchmarks.Measurements | Where-Object { $_.IterationStage -eq 'Result' -and $_.IterationMode -eq 'Workload' })
if (!$measurements.Count -or !$report.HostEnvironmentInfo.ProcessorName) {
    throw "Benchmark report is missing workload samples or CPU information. Rerun task bench. Report: $log"
}
$dotnetVersion = & dotnet --version
if ($LASTEXITCODE -ne 0 -or !$dotnetVersion) { throw "Unable to record the .NET SDK version. Rerun task bench. Report: $log" }
$taskVersion = & task --version
if ($LASTEXITCODE -ne 0 -or !$taskVersion) { throw "Unable to record the Task version. Rerun task bench. Report: $log" }
[ordered]@{
    revision  = $revision
    dirty     = [bool] $changes
    buildMode = 'Release, in process'
    build     = @('dotnet') + $build
    command   = @('dotnet') + $command
    input     = 'counter starts at zero, one advance'
    samples   = $measurements.Count
    units     = 'ns/op'
    os        = [Runtime.InteropServices.RuntimeInformation]::OSDescription
    cpu       = $report.HostEnvironmentInfo.ProcessorName
    tools     = @{
        dotnet          = $dotnetVersion
        benchmarkDotNet = $report.HostEnvironmentInfo.BenchmarkDotNetVersion
        task            = $taskVersion
        powershell      = $PSVersionTable.PSVersion.ToString()
    }
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runPath 'metadata.json') -Encoding utf8
"Benchmark reports: $runPath"
