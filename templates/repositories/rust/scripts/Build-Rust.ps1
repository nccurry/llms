<#
.SYNOPSIS
Builds the command and copies the executable reported by Cargo.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $Product,

    [Parameter(Mandatory)]
    [string] $Binary
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$executables = @(& cargo build --locked --jobs $env:STARTER_BUILD_JOBS --bin $Product --message-format=json-render-diagnostics |
        ForEach-Object {
            $message = ConvertFrom-Json -InputObject $_
            if ($message.reason -ceq 'compiler-artifact' -and $message.executable -and $message.target.name -ceq $Product) {
                $message.executable
            }
        })
$code = $LASTEXITCODE
if ($code -ne 0) { exit $code }
if ($executables.Count -ne 1 -or !(Test-Path -LiteralPath $executables[0] -PathType Leaf)) {
    throw "Cargo did not report one executable for $Product. Rerun task build."
}
New-Item -ItemType Directory -Path (Split-Path -Parent $Binary) -Force | Out-Null
Copy-Item -LiteralPath $executables[0] -Destination $Binary -Force
