<#
.SYNOPSIS
Runs an executable and returns its exit status.
.EXAMPLE
./scripts/Invoke-Child.ps1 -Command git -Arguments @('log', '-1')
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateNotNullOrEmpty()]
    [string] $Command,

    [AllowEmptyCollection()]
    [AllowEmptyString()]
    [string[]] $Arguments = @()
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$executable = Get-Command -Name $Command -CommandType Application -TotalCount 1 -ErrorAction Stop
& $executable.Source @Arguments
exit $LASTEXITCODE
