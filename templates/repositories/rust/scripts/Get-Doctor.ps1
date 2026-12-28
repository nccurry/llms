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
"Cargo cache: $env:CARGO_HOME"
"Rust toolchains: $env:RUSTUP_HOME"
"Workers: BUILD_JOBS=$env:STARTER_BUILD_JOBS TEST_THREADS=$env:STARTER_TEST_THREADS"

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
    task            = '--version'
    cargo           = '--version'
    rustc           = '--version'
    rustfmt         = '--version'
    'clippy-driver' = '--version'
    'cargo-deny'    = '--version'
    pwsh            = '--version'
    shellcheck      = '--version'
    shfmt           = '--version'
    actionlint      = '--version'
    lychee          = '--version'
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
if ($IsLinux -and !(Get-Command gcc -CommandType Application -ErrorAction SilentlyContinue)) {
    $missing += 'gcc (install the C compiler and development headers to link the application)'
}
if ($missing.Count) {
    throw "Missing or unavailable tools: $($missing -join ', '). Run task setup to repair pinned tools."
}
