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

    [string] $Product
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$dotnet = (Get-Command dotnet -CommandType Application -TotalCount 1).Source

$folder = if ($Suite -eq 'e2e') { 'e2e' } else { 'test' }
$root = Split-Path -Parent $PSScriptRoot
$artifactRoot = Join-Path $root "artifacts/$folder"
$runPath = Join-Path $artifactRoot ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$dotnetArgs = @('test', $Solution, '--no-restore', '-c', 'Debug', "-maxcpucount:$env:STARTER_BUILD_JOBS",
    '--logger', 'trx', '--results-directory', $runPath)
if ($Suite -eq 'e2e') {
    . (Join-Path $PSScriptRoot 'GodotTools.ps1')
    $env:STARTER_E2E_REPORTS = $runPath
    $env:STARTER_E2E_DOTNET = $dotnet
    $env:STARTER_E2E_EDITOR = Get-GodotEditor
    $env:STARTER_E2E_PROJECT = Join-Path (Split-Path -Parent $PSScriptRoot) 'game'
    if ($IsLinux) {
        & (Join-Path $PSScriptRoot 'Test-PackageLocks.ps1') -Solution $Solution -Export
        $package = $root
        foreach ($segment in 'artifacts', 'export', 'linux') {
            $package = Join-Path $package $segment
            $entry = Get-Item -LiteralPath $package -Force -ErrorAction SilentlyContinue
            if ($entry -and (!$entry.PSIsContainer -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint))) {
                throw "Expected an ordinary generated directory at '$package'. Move that entry away and rerun task test:e2e."
            }
        }
        if ($entry) { [IO.Directory]::Delete($package, $true) }
        New-Item -ItemType Directory -Path $package -Force | Out-Null
        $binary = Join-Path $package "$Product.x86_64"
        $stdout = Join-Path $runPath 'export.stdout'
        $stderr = Join-Path $runPath 'export.stderr'
        & (Join-Path $PSScriptRoot 'Invoke-Godot.ps1') -Mode Export -OutputPath $binary 2> $stderr |
            Tee-Object -FilePath $stdout
        $exportCode = $LASTEXITCODE
        Get-Content -LiteralPath $stderr | ForEach-Object { [Console]::Error.WriteLine($_) }
        if ($exportCode -ne 0 -or !(Test-Path -LiteralPath $binary -PathType Leaf) -or
            (Select-String -LiteralPath $stdout, $stderr -Pattern '(^|\s)ERROR:' -Quiet)) {
            throw "Godot did not produce a clean Linux export. Rerun task test:e2e. Reports: $runPath"
        }
        $env:STARTER_E2E_BINARY = $binary
    }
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
