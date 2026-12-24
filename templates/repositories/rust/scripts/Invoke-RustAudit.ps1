<#
.SYNOPSIS
Refreshes the advisory database and checks the locked dependencies.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

& cargo-deny --locked fetch db
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine('The audit database could not be refreshed. Check the database diagnostic and rerun task deps:audit.')
    exit $code
}
& cargo-deny --frozen check advisories
$code = $LASTEXITCODE
if ($code -ne 0) {
    [Console]::Error.WriteLine('The advisory check failed. Review the diagnostic and rerun task deps:audit.')
}
exit $code
