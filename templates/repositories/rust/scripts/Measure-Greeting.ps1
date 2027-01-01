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
$env:CRITERION_HOME = $runPath
$env:CARGO_CRITERION_PORT = ''
$command = @('bench', '--frozen', '--jobs', $env:STARTER_BUILD_JOBS, '--bench', 'greeting', '--',
    '--noplot')
$log = Join-Path $runPath 'benchmark.txt'
$errors = Join-Path $runPath 'stderr.txt'
& cargo @command 2> $errors | Tee-Object -FilePath $log
$code = $LASTEXITCODE
if ((Get-Item -LiteralPath $errors).Length -gt 0) {
    [Console]::Error.WriteLine([IO.File]::ReadAllText($errors))
}
if ($code -ne 0) {
    [Console]::Error.WriteLine("Benchmark failed. Rerun task bench. Report: $log")
    exit $code
}
$samplePath = Join-Path $runPath 'greeting/new/sample.json'
if (!(Test-Path -LiteralPath $samplePath -PathType Leaf)) {
    throw "Criterion did not produce greeting samples. Rerun task bench. Report: $log"
}
$samples = Get-Content -LiteralPath $samplePath -Raw | ConvertFrom-Json
$invalidSamples = @($samples.times + $samples.iters | Where-Object { $_ -le 0 -or ![double]::IsFinite($_) })
if ($samples.times.Count -ne 10 -or $samples.iters.Count -ne 10 -or $invalidSamples.Count -gt 0) {
    throw "Expected 10 positive Criterion samples. Rerun task bench. Report: $samplePath"
}

$cargoVersion = & cargo --version
if ($LASTEXITCODE -ne 0 -or !$cargoVersion) { throw "Unable to record the Cargo version. Rerun task bench. Report: $log" }
$rustVersion = & rustc --version
if ($LASTEXITCODE -ne 0 -or !$rustVersion) { throw "Unable to record the Rust version. Rerun task bench. Report: $log" }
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
    buildMode           = 'optimized Cargo bench profile'
    command             = @('cargo') + $command
    input               = 'Ada'
    samples             = $samples.times.Count
    units               = 'nanoseconds per sample, paired with iteration counts'
    os                  = [Runtime.InteropServices.RuntimeInformation]::OSDescription
    cpu                 = $cpu
    availableProcessors = [Environment]::ProcessorCount
    tools               = @{ rustc = $rustVersion; cargo = $cargoVersion; task = $taskVersion; powershell = $PSVersionTable.PSVersion.ToString() }
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $runPath 'metadata.json') -Encoding utf8
"Benchmark reports: $runPath"
