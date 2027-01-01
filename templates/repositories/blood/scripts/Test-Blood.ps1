<#
.SYNOPSIS
Runs the Blood unit tests and keeps their report.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$runPath = Join-Path (Split-Path -Parent $PSScriptRoot) "artifacts/test/$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$log = Join-Path $runPath 'unit.json'
$errors = Join-Path $runPath 'stderr.txt'

# Blood writes UTF-8, which the Windows console would otherwise decode as something else.
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
& blood --json test > $log 2> $errors
$code = $LASTEXITCODE
if ((Get-Item -LiteralPath $errors).Length -gt 0) {
    [Console]::Error.WriteLine([IO.File]::ReadAllText($errors))
}

try { $report = Get-Content -LiteralPath $log -Raw | ConvertFrom-Json -AsHashtable }
catch { $report = $null }
if (!$report) {
    [Console]::Error.WriteLine("Blood wrote no test report. Rerun task test. Output: $runPath")
    exit ($code ? $code : 1)
}

# Blood lists compile errors and a run without tests under refusals.
foreach ($refusal in $report['refusals']) { [Console]::Error.WriteLine($refusal.why) }
foreach ($test in $report['choices']) {
    if ($test.observation -and $test.observation.detail) { [Console]::Error.WriteLine("$($test.name): $($test.observation.detail)") }
}

# A test for another system cannot run here. Any other skipped test fails the run.
$elsewhere = 0
foreach ($test in $report['exclusions']) {
    if ($test.why -like 'target os mismatch*') { $elsewhere++ }
    else { [Console]::Error.WriteLine("$($test.name) was skipped: $($test.why)") }
}
if ($code -ne 0 -or !$report['ok'] -or !$report['passed'] -or $report['skipped'] -ne $elsewhere) {
    [Console]::Error.WriteLine("Unit tests failed or did not all run. Rerun task test. Blood report: $log")
    exit ($code ? $code : 1)
}
"Unit tests passed ($($report['passed']) tests, $($report['cached']) unchanged since they last passed). Blood report: $log"
