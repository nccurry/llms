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

$editor = Get-GodotEditor
Set-GodotProfile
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

# The Windows console wrapper forwards editor diagnostics for terminal commands.
if ($IsWindows -and $Mode -ne 'Run') {
    $editor = $GodotConsole
}
& $editor @editorArgs
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine("Godot $Mode failed. Review its diagnostic and rerun task ci.")
    exit $code
}
