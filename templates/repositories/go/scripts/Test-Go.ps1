<#
.SYNOPSIS
Runs a required test suite and records the native Go test events.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('unit', 'e2e')]
    [string] $Suite,

    [string] $Binary
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
# Run the full required suite even when the calling shell filters Go tests.
$env:GOFLAGS = ''

$folder = if ($Suite -eq 'e2e') { 'e2e' } else { 'test' }
$artifactRoot = Join-Path (Split-Path -Parent $PSScriptRoot) "artifacts/$folder"
$runPath = Join-Path $artifactRoot ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$goArgs = @('test', '-mod=readonly', '-json', '-count=1', '-timeout=2m',
    '-p', $env:STARTER_BUILD_JOBS, '-parallel', $env:STARTER_TEST_THREADS)
if ($Suite -eq 'e2e') {
    $env:STARTER_E2E_BINARY = (Resolve-Path -LiteralPath $Binary).Path
    $env:STARTER_E2E_REPORTS = $runPath
    $goArgs += @('-tags=e2e', './tests/e2e')
    $rerun = 'task test:e2e'
}
else {
    if ($IsLinux) {
        $env:CGO_ENABLED = '1'
        $goArgs += '-race'
    }
    $goArgs += './...'
    $rerun = 'task test'
}

$log = Join-Path $runPath 'test.jsonl'
$errors = Join-Path $runPath 'stderr.txt'
$passed = 0
$skipped = 0
& go @goArgs 2> $errors | ForEach-Object {
    Add-Content -LiteralPath $log -Value $_ -Encoding utf8
    $testEvent = ConvertFrom-Json -InputObject $_
    if ($testEvent.PSObject.Properties['Test']) {
        if ($testEvent.Action -eq 'pass' -and ($Suite -ne 'e2e' -or $testEvent.Test -like '*/*')) { $passed++ }
        if ($testEvent.Action -eq 'skip') { $skipped++ }
    }
    if ($testEvent.PSObject.Properties['Output'] -and $testEvent.Action -in 'output', 'build-output' -and
        $testEvent.Output -notmatch '^(===|--- PASS|PASS|ok[\t ])') {
        Write-Output $testEvent.Output.TrimEnd()
    }
}
$code = $LASTEXITCODE
if ((Test-Path -LiteralPath $errors) -and (Get-Item -LiteralPath $errors).Length -gt 0) {
    [Console]::Error.WriteLine([IO.File]::ReadAllText($errors))
}
if ($code -ne 0 -or $passed -eq 0 -or $skipped -ne 0) {
    [Console]::Error.WriteLine("$Suite tests did not complete successfully ($passed passed, $skipped skipped). Rerun $rerun. Go test log: $log")
    if ($code -ne 0) { exit $code }
    exit 1
}
"$Suite tests passed ($passed test events). Go test log: $log"
