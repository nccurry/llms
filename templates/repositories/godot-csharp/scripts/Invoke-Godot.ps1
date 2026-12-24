<#
.SYNOPSIS
Imports and runs the project or exports it with the checkout's pinned Godot editor.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Import', 'Run', 'Export')]
    [string] $Mode,

    [string] $OutputPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
. (Join-Path $PSScriptRoot 'GodotTools.ps1')

Get-GodotEditor | Out-Null
$env:XDG_DATA_HOME = $GodotProfile
$env:XDG_CONFIG_HOME = $GodotProfile
$env:XDG_CACHE_HOME = $GodotProfile
if ($IsWindows) {
    $env:APPDATA = $GodotProfile
    $env:LOCALAPPDATA = $GodotProfile
}
$project = Join-Path (Split-Path -Parent $PSScriptRoot) 'game'
$editorArgs = @('--path', $project)
switch ($Mode) {
    'Import' { $editorArgs += @('--headless', '--import') }
    'Export' {
        if (!$IsLinux -or ![IO.Path]::IsPathFullyQualified($OutputPath)) {
            throw 'Linux export requires a Linux host and an absolute output path.'
        }
        $editorArgs += @('--headless', '--export-release', 'Linux', $OutputPath)
    }
}

# The Windows console wrapper waits for Godot and forwards its diagnostics.
& $GodotConsole @editorArgs
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine("Godot $Mode failed. Review its diagnostic and rerun task ci.")
    exit $code
}
