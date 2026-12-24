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

$outputDirectory = Split-Path -Parent $Binary
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$messagesPath = Join-Path $outputDirectory "build-$([guid]::NewGuid().ToString('N')).jsonl"
try {
    # Native redirection preserves Cargo's UTF-8 paths independently of the console code page.
    & cargo build --locked --jobs $env:STARTER_BUILD_JOBS --bin $Product --message-format=json-render-diagnostics > $messagesPath
    $code = $LASTEXITCODE
    if ($code -ne 0) { exit $code }
    $executables = @(Get-Content -LiteralPath $messagesPath -Encoding utf8 | ForEach-Object {
            $message = ConvertFrom-Json -InputObject $_
            if ($message.reason -ceq 'compiler-artifact' -and $message.executable -and $message.target.name -ceq $Product) {
                $message.executable
            }
        })
    if ($executables.Count -ne 1 -or !(Test-Path -LiteralPath $executables[0] -PathType Leaf)) {
        throw "Cargo did not report one executable for $Product. Rerun task build."
    }
    Copy-Item -LiteralPath $executables[0] -Destination $Binary -Force
}
finally {
    if (Test-Path -LiteralPath $messagesPath) {
        Remove-Item -LiteralPath $messagesPath
    }
}
