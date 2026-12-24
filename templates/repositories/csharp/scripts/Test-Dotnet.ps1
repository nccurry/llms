<#
.SYNOPSIS
Runs a required xUnit suite and checks its native report for executed tests.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('unit', 'e2e')]
    [string] $Suite,

    [Parameter(Mandatory)]
    [string] $Solution,

    [string] $Binary
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$dotnet = (Get-Command dotnet -CommandType Application -TotalCount 1).Source

$folder = if ($Suite -eq 'e2e') { 'e2e' } else { 'test' }
$artifactRoot = Join-Path (Split-Path -Parent $PSScriptRoot) "artifacts/$folder"
$runPath = Join-Path $artifactRoot ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$dotnetArgs = @('test', $Solution, '--no-restore', '-c', 'Release', "-maxcpucount:$env:STARTER_BUILD_JOBS",
    '--logger', 'trx', '--results-directory', $runPath)
if ($Suite -eq 'e2e') {
    $env:STARTER_E2E_BINARY = (Resolve-Path -LiteralPath $Binary).Path
    $env:STARTER_E2E_REPORTS = $runPath
    $env:STARTER_E2E_DOTNET = $dotnet
    $dotnetArgs += @('--no-build', '--filter', 'Suite=E2E')
    $rerun = 'task test:e2e'
}
else {
    $dotnetArgs += @('--filter', 'Suite!=E2E')
    $rerun = 'task test'
}

$dotnetArgs += @('--', 'RunConfiguration.TreatNoTestsAsError=true',
    "RunConfiguration.MaxCpuCount=$env:STARTER_TEST_HOSTS", "xUnit.MaxParallelThreads=$env:STARTER_TEST_THREADS")
"$Suite workers: BUILD_JOBS=$env:STARTER_BUILD_JOBS TEST_HOSTS=$env:STARTER_TEST_HOSTS TEST_THREADS=$env:STARTER_TEST_THREADS"
& $dotnet @dotnetArgs
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine("The $Suite suite failed. Rerun $rerun. Reports: $runPath")
    exit $code
}

$passed = 0
foreach ($report in Get-ChildItem -LiteralPath $runPath -Filter '*.trx' -File) {
    [xml] $results = Get-Content -LiteralPath $report.FullName -Raw
    $counters = $results.SelectSingleNode("//*[local-name()='ResultSummary']/*[local-name()='Counters']")
    if ($null -eq $counters -or [int] $counters.total -eq 0 -or [int] $counters.passed -ne [int] $counters.total) {
        throw "The $Suite report does not account for a passing suite. Rerun $rerun. Report: $($report.FullName)"
    }
    $passed += [int] $counters.passed
}
if ($passed -eq 0) {
    throw "No $Suite tests passed or no report was written. Rerun $rerun. Reports: $runPath"
}
"$Suite tests passed ($passed cases). Reports: $runPath"
