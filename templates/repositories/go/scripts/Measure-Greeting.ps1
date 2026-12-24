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
$gitPrefix, $insideWorkTree = & git -C $root rev-parse --show-prefix --is-inside-work-tree 2>$null
if ($LASTEXITCODE -ne 0 -or $gitPrefix -or $insideWorkTree -ne 'true') {
    throw 'Benchmark metadata needs a Git checkout. Use the owning Git environment or mount its linked metadata and rerun task bench.'
}
$revision = & git -C $root rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'Commit the project to record a benchmark revision and rerun task bench.' }
$changes = & git -C $root status --porcelain
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$runPath = Join-Path $root "artifacts/bench/$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$command = @('test', '-mod=readonly', '-trimpath', '-run', '^$', '-bench', '^BenchmarkGreeting$', '-benchmem',
    '-count=10', '-benchtime=200ms', '-p', $env:STARTER_BUILD_JOBS, './internal/greeting')
$log = Join-Path $runPath 'benchmark.txt'
& go @command | Tee-Object -FilePath $log
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine("Benchmark failed. Rerun task bench. Report: $log")
    exit $code
}
$samples = @(Select-String -LiteralPath $log -Pattern '^BenchmarkGreeting-?\d*\s+[1-9]\d*\s+\S+\s+ns/op')
if ($samples.Count -ne 10) {
    throw "Expected 10 benchmark samples and found $($samples.Count). Rerun task bench. Report: $log"
}

$goVersion = & go version
if ($LASTEXITCODE -ne 0 -or !$goVersion) { throw "Unable to record the Go version. Rerun task bench. Report: $log" }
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
    buildMode           = 'optimized Go test binary, trimpath'
    command             = @('go') + $command
    input               = 'Ada'
    samples             = $samples.Count
    units               = @('ns/op', 'B/op', 'allocs/op')
    os                  = [Runtime.InteropServices.RuntimeInformation]::OSDescription
    cpu                 = $cpu
    availableProcessors = [Environment]::ProcessorCount
    tools               = @{ go = $goVersion; task = $taskVersion; powershell = $PSVersionTable.PSVersion.ToString() }
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runPath 'metadata.json') -Encoding utf8
"Benchmark reports: $runPath"
