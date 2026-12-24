<#
.SYNOPSIS
Verifies the selected Go version and module files.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$selected = & go env GOVERSION
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$expected = Select-String -LiteralPath go.mod -Pattern '^go ([0-9.]+)$'
if (!$expected -or $selected -ne "go$($expected.Matches[0].Groups[1].Value)") {
    throw "go.mod must match the pinned Go SDK ($selected). Review mise.toml and run task setup."
}
& go mod tidy -diff
if ($LASTEXITCODE -ne 0) {
    [Console]::Error.WriteLine('Go module files failed validation. Run task deps:check to reproduce, or go mod tidy to apply intentional dependency changes.')
    exit $LASTEXITCODE
}
& go mod verify
exit $LASTEXITCODE
