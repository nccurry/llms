<#
.SYNOPSIS
Scans dependencies against the Go vulnerability database.
.DESCRIPTION
Set GOVULNDB to a compatible database URL to use a mirror or a fixture.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$goArgs = @('tool', 'govulncheck')
if ($env:GOVULNDB) { $goArgs += @('-db', $env:GOVULNDB) }
& go @goArgs ./...
$code = $LASTEXITCODE
if ($code -eq 3) {
    [Console]::Error.WriteLine('The audit found a reachable vulnerability. Review the advisory and rerun task deps:audit.')
}
elseif ($code -ne 0) {
    [Console]::Error.WriteLine('The audit could not complete. Check database access and the diagnostic above, then rerun task deps:audit.')
}
exit $code
