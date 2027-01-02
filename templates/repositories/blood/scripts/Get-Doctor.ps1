<#
.SYNOPSIS
Reports the selected checkout, tools and command limits.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
. (Join-Path $PSScriptRoot 'ScriptTools.ps1')

$root = Split-Path -Parent $PSScriptRoot
"Checkout: $root"
"Outputs: $(Join-Path $root 'artifacts')"
"Workers: BUILD_JOBS=$env:BLOOD_JOBS"

& "$PSScriptRoot/Invoke-Background.ps1"

$missing = @()
if (Get-Command git -CommandType Application -ErrorAction SilentlyContinue) {
    $insideWorkTree, $gitPrefix = & git -C $root rev-parse --is-inside-work-tree --show-prefix 2>$null
    if ($LASTEXITCODE -eq 0 -and !$gitPrefix -and $insideWorkTree -eq 'true') {
        $branch = & git -C $root symbolic-ref --quiet --short HEAD
        $branchStatus = $LASTEXITCODE
        if ($branchStatus -gt 1) { throw 'Unable to read the Git branch. Run git status to inspect this checkout.' }

        $revision = & git -C $root rev-parse --verify --quiet --short HEAD
        $revisionStatus = $LASTEXITCODE
        if ($revisionStatus -ne 0 -and ($revisionStatus -ne 1 -or $branchStatus -ne 0)) {
            throw 'Unable to read the Git revision. Run git status to inspect this checkout.'
        }
        "Git: $(if ($branchStatus -eq 0) { $branch } else { 'detached' }) $(if ($revisionStatus -eq 0) { $revision } else { '(no commit)' })"
    }
    else {
        Write-Warning 'Git metadata is unavailable here. Build and test can run from source alone. For Git commands, use the owning Git environment or mount the workspace and its linked Git metadata.'
    }
}
else {
    $missing += 'git (install Git on PATH)'
}

$mise = Join-Path $root ".tools/bin/mise$(if ($IsWindows) { '.exe' })"
$version = & $mise --version
if ($LASTEXITCODE -ne 0 -or !$version) { throw 'Unable to read the mise version. Rerun bootstrap to repair mise.' }
"mise: $version"
$tools = [ordered]@{
    task       = '--version'
    blood      = '--version'
    pwsh       = '--version'
    shellcheck = '--version'
    shfmt      = '--version'
    actionlint = '--version'
    lychee     = '--version'
}
foreach ($tool in $tools.Keys) {
    $path = & $mise which $tool 2>$null
    if ($LASTEXITCODE -ne 0 -or !$path) {
        $missing += $tool
        continue
    }
    $version = & $path $tools[$tool]
    if ($LASTEXITCODE -ne 0) {
        $missing += $tool
        continue
    }
    "$tool : $($version -join ' ') [$path]"
}
foreach ($name in 'PSScriptAnalyzer', 'Pester') {
    $manifest = Get-ScriptToolManifest $name
    if (!(Test-Path -LiteralPath $manifest -PathType Leaf)) {
        $missing += $name
        continue
    }
    "$name : $((Import-PowerShellDataFile -LiteralPath $manifest).ModuleVersion) [$manifest]"
}
$clang = if ($env:BLOOD_CC) { $env:BLOOD_CC } else { 'clang' }
$clangPath = (Get-Command $clang -CommandType Application -TotalCount 1 -ErrorAction SilentlyContinue)?.Source
$version = if ($clangPath) { & $clangPath --version | Select-Object -First 1 }
if ($version -match 'version (\d+)' -and [int] $Matches[1] -ge 16) {
    "clang : $version [$clangPath]"
}
else {
    $missing += 'clang (install version 16 or newer, or set BLOOD_CC to the path of one)'
}
if ($missing.Count) {
    throw "Missing or unavailable tools: $($missing -join ', '). Run task setup to repair pinned tools."
}
