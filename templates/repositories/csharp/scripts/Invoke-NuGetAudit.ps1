<#
.SYNOPSIS
Checks the locked dependencies against live NuGet advisory data.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $Solution
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$dotnetArgs = @('restore', $Solution, '--configfile', 'NuGet.Config', '--locked-mode',
    '--force-evaluate', '--no-http-cache', "-maxcpucount:$env:STARTER_BUILD_JOBS",
    '-p:NuGetAudit=true', '-p:NuGetAuditMode=all', '-p:NuGetAuditLevel=low')
$diagnostics = & dotnet @dotnetArgs 2>&1
$code = $LASTEXITCODE
$diagnostics | ForEach-Object { "$_" }
if ($diagnostics -match '\bNU190[05]\b') {
    [Console]::Error.WriteLine('NuGet advisory data is unavailable. Check the audit sources in NuGet.Config and rerun task deps:audit.')
    exit 1
}
if ($diagnostics -match '\bNU190[1-4]\b') {
    [Console]::Error.WriteLine('NuGet reported vulnerable packages. Review the advisories and rerun task deps:audit.')
    exit 1
}
if ($code -ne 0) {
    [Console]::Error.WriteLine('NuGet audit did not complete. Review the restore diagnostic and rerun task deps:audit.')
    exit $code
}
'NuGet audit found no known vulnerabilities.'
