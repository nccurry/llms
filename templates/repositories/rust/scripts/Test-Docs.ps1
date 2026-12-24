<#
.SYNOPSIS
Checks local links and references to Task commands.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$linkArgs = @('--offline', '--no-progress', '--include-fragments=anchor-only')
& lychee @linkArgs '*.md' 'docs/**/*.md' 'scripts/*.md'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$maps = @(Get-ChildItem -LiteralPath llms.txt, llms.template.txt -File -ErrorAction SilentlyContinue)
$base = (Get-Location).Path + '/'
foreach ($map in $maps) {
    Get-Content -LiteralPath $map.FullName -Raw | & lychee @linkArgs --default-extension md --base-url $base -
    if ($LASTEXITCODE -ne 0) {
        [Console]::Error.WriteLine("Fix the links in $($map.Name) and rerun task docs:check.")
        exit $LASTEXITCODE
    }
}

$catalog = & task --list-all --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$taskNames = ($catalog -join "`n" | ConvertFrom-Json).tasks.name
$files = @(
    Get-ChildItem -Path . -Filter '*.md' -File
    Get-ChildItem -Path docs -Filter '*.md' -File -Recurse
    Get-ChildItem -Path scripts -Filter '*.md' -File
    $maps
)
$unknown = foreach ($file in $files) {
    $commandMatches = Select-String -LiteralPath $file.FullName -AllMatches -Pattern '(?:`|^\s*|\bmise(?:\.exe)? exec -- )task +([a-z][a-z0-9_:.-]*)(?=[\s`]|$)'
    foreach ($line in $commandMatches) {
        foreach ($match in $line.Matches) {
            $name = $match.Groups[1].Value
            if ($name -cnotin $taskNames) { "$($file.Name):$($line.LineNumber): Unknown command 'task $name'." }
        }
    }
}
if ($unknown) {
    $unknown | ForEach-Object { [Console]::Error.WriteLine($_) }
    throw 'Update the documented commands and rerun task docs:check.'
}
'Documented Task commands resolve.'
