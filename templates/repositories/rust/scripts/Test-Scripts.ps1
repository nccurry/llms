<#
.SYNOPSIS
Checks or formats PowerShell source, or runs analysis and script tests.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('format', 'format-check', 'lint')]
    [string] $Mode
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'ScriptTools.ps1')
$env:PSModulePath = Join-Path $PSHOME 'Modules'
if ($Mode -eq 'lint') {
    Import-Module -Name (Get-ScriptToolManifest Pester)
}
Import-Module -Name (Get-ScriptToolManifest PSScriptAnalyzer)

$files = @(
    Join-Path $PSScriptRoot '../bootstrap.ps1'
    Get-ChildItem -LiteralPath $PSScriptRoot -File | Where-Object Extension -In '.ps1', '.psd1' | ForEach-Object FullName
)
if ($Mode -ne 'lint') {
    $changed = @(
        foreach ($path in $files) {
            $source = [IO.File]::ReadAllText($path)
            $formatted = Invoke-Formatter -ScriptDefinition $source
            if ($source -cne $formatted) {
                if ($Mode -eq 'format') { [IO.File]::WriteAllText($path, $formatted) }
                $path
            }
        }
    )
    if ($Mode -eq 'format-check' -and $changed.Count) {
        $changed | ForEach-Object { [Console]::Error.WriteLine($_) }
        throw 'PowerShell formatting differs. Run task format, then task format:check.'
    }
    exit 0
}

$settings = Join-Path $PSScriptRoot 'PSScriptAnalyzerSettings.psd1'
$findings = @($files | ForEach-Object { Invoke-ScriptAnalyzer -Path $_ -Settings $settings })
if ($findings.Count) {
    $findings | Format-List RuleName, ScriptName, Line, Message
    throw 'PowerShell analysis failed. Fix the listed diagnostics and rerun task lint.'
}
$run = Invoke-Pester -Path $PSScriptRoot -PassThru
if ($run.Result -ne 'Passed' -or !$run.PassedCount) {
    throw 'Script helper tests failed or found no tests. Rerun task lint.'
}
