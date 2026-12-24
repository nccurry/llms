<#
.SYNOPSIS
Installs or repairs the checksum-pinned PowerShell modules in this checkout.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Test-InstalledModule {
    param([string] $Directory, [string] $Checksum)

    $archive = Join-Path $Directory '.package.zip'
    if (!(Test-Path -LiteralPath $archive -PathType Leaf) -or (Get-FileHash -LiteralPath $archive).Hash -ne $Checksum) {
        return $false
    }

    $package = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        foreach ($entry in $package.Entries) {
            if (!$entry.Name) { continue }

            $path = Join-Path $Directory $entry.FullName
            if (!(Test-Path -LiteralPath $path -PathType Leaf)) { return $false }

            $stream = $entry.Open()
            try {
                if ((Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -InputStream $stream).Hash) {
                    return $false
                }
            }
            finally {
                $stream.Dispose()
            }
        }
        return $true
    }
    finally {
        $package.Dispose()
    }
}

$root = Join-Path (Split-Path -Parent $PSScriptRoot) '.tools/powershell'
$modules = Import-PowerShellDataFile -LiteralPath (Join-Path $PSScriptRoot 'ScriptTools.psd1')
foreach ($name in $modules.Keys) {
    $locked = $modules[$name]
    $parent = Join-Path $root $name
    $install = Join-Path $parent $locked.Version
    if (Test-InstalledModule -Directory $install -Checksum $locked.SHA256) { continue }

    New-Item -ItemType Directory -Path $parent -Force | Out-Null
    $scratch = Join-Path $parent ('.install-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $scratch | Out-Null
    try {
        $packageName = "$($name.ToLowerInvariant()).$($locked.Version).nupkg"
        $archive = Join-Path $scratch 'package.zip'
        Invoke-WebRequest -Uri "https://cdn.powershellgallery.com/packages/$packageName" -OutFile $archive -TimeoutSec 120
        if ((Get-FileHash -LiteralPath $archive).Hash -ne $locked.SHA256) {
            throw "$name $($locked.Version) failed SHA-256 verification. Rerun task setup to retry."
        }
        $content = Join-Path $scratch 'content'
        Expand-Archive -LiteralPath $archive -DestinationPath $content
        Move-Item -LiteralPath $archive -Destination (Join-Path $content '.package.zip')
        if (!(Test-InstalledModule -Directory $content -Checksum $locked.SHA256)) {
            throw "The installed $name files differ from the verified package. Rerun task setup to retry."
        }

        $retired = Join-Path $scratch 'retired'
        if (Test-Path -LiteralPath $install) {
            Move-Item -LiteralPath $install -Destination $retired
        }
        try {
            [IO.Directory]::Move($content, $install)
        }
        catch {
            if (!(Test-Path -LiteralPath $install) -and (Test-Path -LiteralPath $retired)) {
                Move-Item -LiteralPath $retired -Destination $install
            }
            throw
        }
    }
    finally {
        Remove-Item -LiteralPath $scratch -Recurse -Force
    }
}
