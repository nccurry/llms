<#
.SYNOPSIS
Requires a committed package lock beside each project in the solution.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $Solution
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$solutionPath = (Resolve-Path -LiteralPath $Solution).Path
$solutionRoot = Split-Path -Parent $solutionPath
[xml] $solutionFile = Get-Content -LiteralPath $solutionPath -Raw
foreach ($project in $solutionFile.SelectNodes('//Project[@Path]')) {
    $projectPath = Join-Path $solutionRoot $project.GetAttribute('Path')
    $lock = Join-Path (Split-Path -Parent $projectPath) 'packages.lock.json'
    if (!(Test-Path -LiteralPath $lock -PathType Leaf)) {
        throw "Package lock is missing: $lock. Restore the committed file or follow docs/setup.md to record the new lock."
    }
}
