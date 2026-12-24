<#
.SYNOPSIS
Checks that mise, global.json and the active .NET SDK agree on the exact version.
#>
[CmdletBinding()]
param(
    [switch] $Report
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$root = Split-Path -Parent $PSScriptRoot
$mise = Join-Path $root ".tools/bin/mise$(if ($IsWindows) { '.exe' })"
$config = Join-Path $root 'global.json'
if (!(Test-Path -LiteralPath $config -PathType Leaf)) {
    throw 'global.json is missing. Restore it before running .NET commands.'
}

try {
    $sdk = (Get-Content -LiteralPath $config -Raw | ConvertFrom-Json).sdk
    $version = $sdk.version
    $rollForward = $sdk.rollForward
}
catch {
    throw "Cannot read the SDK pin from global.json. $($_.Exception.Message)"
}
if ($version -notmatch '^\d+\.\d+\.\d+$' -or $rollForward -ne 'disable') {
    throw 'Pin an exact SDK version and set rollForward to disable in global.json.'
}

$pinned = & $mise config get --file (Join-Path $root 'mise.toml') tools.dotnet
if ($LASTEXITCODE -ne 0 -or $pinned -ne $version) {
    throw 'The .NET SDK versions in global.json and mise.toml must match. See docs/setup.md.'
}

Push-Location -LiteralPath $root
try {
    $dotnet = & $mise which dotnet
    if ($LASTEXITCODE -ne 0 -or !$dotnet) { throw "The pinned .NET SDK $version is missing. Run task setup." }
    $active = & $dotnet --version
    if ($LASTEXITCODE -ne 0 -or $active -ne $version) {
        throw "Expected .NET SDK $version from global.json, found '$active'. Run task setup to repair the pinned SDK."
    }
    if ($Report) { "dotnet : $active [$dotnet]" }
}
finally {
    Pop-Location
}
