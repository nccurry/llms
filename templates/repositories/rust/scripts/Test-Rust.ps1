<#
.SYNOPSIS
Runs a required test suite and keeps its Cargo reports.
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

$folder = if ($Suite -eq 'e2e') { 'e2e' } else { 'test' }
$root = Split-Path -Parent $PSScriptRoot
$runPath = Join-Path $root "artifacts/$folder/$([guid]::NewGuid().ToString('N'))"
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$cargoArgs = @('test', '--frozen', '--color', 'never', '--jobs', $env:STARTER_BUILD_JOBS)
$testArgs = @('--', '--test-threads', $env:STARTER_TEST_THREADS, '--format', 'pretty')
if ($Suite -eq 'e2e') {
    $env:STARTER_E2E_BINARY = (Resolve-Path -LiteralPath $Binary).Path
    $env:STARTER_E2E_REPORTS = $runPath
    $selections = @{ e2e = @('--test', 'e2e', '--features', 'e2e') }
    $rerun = 'task test:e2e'
}
else {
    $selections = [ordered]@{ unit = @('--tests'); doctest = @('--doc') }
    $rerun = 'task test'
}

foreach ($name in $selections.Keys) {
    $log = Join-Path $runPath "$name.txt"
    $errors = Join-Path $runPath "$name.stderr"
    $selection = $selections[$name]
    & cargo @cargoArgs @selection @testArgs 2> $errors | Tee-Object -FilePath $log
    $code = $LASTEXITCODE
    if ((Get-Item -LiteralPath $errors).Length -gt 0) {
        [Console]::Error.WriteLine([IO.File]::ReadAllText($errors))
    }
    $results = @(Select-String -LiteralPath $log -Pattern '^test result:' -ErrorAction SilentlyContinue)
    if ($code -ne 0 -or $results.Count -eq 0 -or
        ($results.Line -cnotmatch '^test result: ok\. \d+ passed; 0 failed; 0 ignored; \d+ measured; 0 filtered out;') -or
        !($results.Line -cmatch '^test result: ok\. [1-9]\d* passed;')) {
        [Console]::Error.WriteLine("$name suite failed or did not run all required tests. Rerun $rerun. Cargo reports: $runPath")
        if ($code -ne 0) { exit $code }
        exit 1
    }
}
"$Suite tests passed. Cargo reports: $runPath"
