<#
.SYNOPSIS
Requires a committed package lock beside each project in the solution.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $Solution,

    [switch] $Export
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$solutionPath = (Resolve-Path -LiteralPath $Solution).Path
$solutionRoot = Split-Path -Parent $solutionPath
[xml] $solutionFile = Get-Content -LiteralPath $solutionPath -Raw
foreach ($project in $solutionFile.SelectNodes('//Project[@Path]')) {
    $projectPath = Join-Path $solutionRoot $project.GetAttribute('Path')
    $folder = Split-Path -Parent $projectPath
    if ($Export -and ($project.GetAttribute('Path') -notmatch '^(game|src)/')) {
        continue
    }
    $lockName = if ($Export) { 'packages.export.lock.json' } else { 'packages.lock.json' }
    $lock = Join-Path $folder $lockName
    if (!(Test-Path -LiteralPath $lock -PathType Leaf)) {
        throw "Package lock is missing: $lock. Restore the committed file or follow docs/setup.md to record the new lock."
    }
}
