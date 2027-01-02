<#
.SYNOPSIS
Measures the greeting benchmark and records its environment.
#>
[CmdletBinding()]
param()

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
$samples = 10
$command = @('--json', 'bench', '--samples', $samples, '--min-ms', 2000)
$log = Join-Path $runPath 'benchmark.json'
$errors = Join-Path $runPath 'stderr.txt'
# Blood writes UTF-8, which the Windows console would otherwise decode as something else.
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
& blood @command > $log 2> $errors
$code = $LASTEXITCODE
if ((Get-Item -LiteralPath $errors).Length -gt 0) {
    [Console]::Error.WriteLine([IO.File]::ReadAllText($errors))
}

try { $report = Get-Content -LiteralPath $log -Raw | ConvertFrom-Json -AsHashtable }
catch { $report = $null }
if ($code -ne 0 -or !$report -or !$report['ok']) {
    if ($report) {
        foreach ($message in @($report['diagnostics']) + $report['message']) {
            if ($message) { [Console]::Error.WriteLine($message) }
        }
    }
    [Console]::Error.WriteLine("Benchmark failed. Rerun task bench. Report: $log")
    exit ($code ? $code : 1)
}

$benchmarks = @($report['benchmarks'])
$invalid = @($benchmarks | Where-Object { $_.stats.samples -ne $samples -or !($_.stats.median_ns_per_iter -gt 0) })
if (!$benchmarks.Count -or $invalid.Count) {
    throw "Expected a benchmark with $samples samples and a positive median. Rerun task bench. Report: $log"
}
foreach ($benchmark in $benchmarks) {
    $stats = $benchmark.stats
    '{0}: median {1:N2} ns, range {2:N2} to {3:N2} ns' -f $benchmark.name, $stats.median_ns_per_iter, $stats.min_ns_per_iter, $stats.max_ns_per_iter
}

$bloodVersion = & blood --version
if ($LASTEXITCODE -ne 0 -or !$bloodVersion) { throw "Unable to record the Blood version. Rerun task bench. Report: $log" }
$clang = if ($env:BLOOD_CC) { $env:BLOOD_CC } else { 'clang' }
$clangVersion = @(& $clang --version)[0]
if ($LASTEXITCODE -ne 0 -or !$clangVersion) { throw "Unable to record the Clang version. Rerun task bench. Report: $log" }
$taskVersion = & task --version
if ($LASTEXITCODE -ne 0 -or !$taskVersion) { throw "Unable to record the Task version. Rerun task bench. Report: $log" }
$cpu = if ($IsWindows) {
    (Get-CimInstance -ClassName Win32_Processor).Name -join ', '
}
else {
    (Select-String -LiteralPath /proc/cpuinfo -Pattern '^model name\s*:\s*(.*)$' | Select-Object -First 1).Matches[0].Groups[1].Value
}
[ordered]@{
    revision            = $revision
    dirty               = [bool] $changes
    buildMode           = 'optimized Blood bench build'
    command             = @('blood') + $command
    samples             = $samples
    units               = 'nanoseconds per iteration'
    os                  = [Runtime.InteropServices.RuntimeInformation]::OSDescription
    cpu                 = $cpu
    availableProcessors = [Environment]::ProcessorCount
    tools               = @{ blood = $bloodVersion; clang = $clangVersion; task = $taskVersion; powershell = $PSVersionTable.PSVersion.ToString() }
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runPath 'metadata.json') -Encoding utf8
"Benchmark reports: $runPath"
