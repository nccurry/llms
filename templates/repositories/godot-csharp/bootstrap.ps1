<#
.SYNOPSIS
Installs the pinned mise and Task, then runs setup for this checkout.
.DESCRIPTION
Review mise.toml, mise.lock, Taskfile.yml and scripts/ before running this script.
#>
param()

if ($args.Count -gt 0) {
    if ($args.Count -eq 1 -and $args[0] -in '-h', '--help') {
        'Usage: bootstrap.ps1'
        'Review mise.toml, mise.lock, Taskfile.yml and scripts/ before running setup.'
        exit 0
    }
    [Console]::Error.WriteLine('Usage: bootstrap.ps1')
    exit 2
}

& {
    Set-StrictMode -Version Latest
    $ErrorActionPreference = 'Stop'
    if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') {
        throw 'bootstrap.ps1 requires Windows x64. On Linux x64, use bootstrap.sh.'
    }

    $oldCeiling = $env:MISE_CEILING_PATHS
    $oldAutoInstall = $env:MISE_AUTO_INSTALL
    $oldExecAutoInstall = $env:MISE_EXEC_AUTO_INSTALL
    Push-Location -LiteralPath $PSScriptRoot
    try {
        $env:MISE_CEILING_PATHS = Split-Path -Parent $PSScriptRoot
        $env:MISE_AUTO_INSTALL = 'false'
        $env:MISE_EXEC_AUTO_INSTALL = 'false'
        $config = Get-Content -LiteralPath mise.toml -Raw
        $version = [regex]::Match($config, '(?m)^mise_version = "([0-9.]+)"\r?$').Groups[1].Value
        $checksum = [regex]::Match($config, '(?m)^mise_sha256_windows_x64 = "([0-9a-f]{64})"\r?$').Groups[1].Value
        $exeHash = [regex]::Match($config, '(?m)^mise_sha256_windows_exe = "([0-9a-f]{64})"\r?$').Groups[1].Value
        $shimHash = [regex]::Match($config, '(?m)^mise_sha256_windows_shim = "([0-9a-f]{64})"\r?$').Groups[1].Value
        if (!$version -or !$checksum -or !$exeHash -or !$shimHash) {
            throw 'Set an exact mise version and Windows checksums in mise.toml.'
        }

        $bin = Join-Path $PSScriptRoot '.tools/bin'
        $mise = Join-Path $bin 'mise.exe'
        $installedShim = Join-Path $bin 'mise-shim.exe'
        # Checkouts that pin the same mise share one copy, beside the tools that mise installs.
        $miseData = if ($env:MISE_DATA_DIR) { $env:MISE_DATA_DIR } else { Join-Path $env:LOCALAPPDATA 'mise' }
        $shared = Join-Path $miseData "bootstrap/$version"
        $sharedMise = Join-Path $shared 'mise.exe'
        $sharedShim = Join-Path $shared 'mise-shim.exe'
        New-Item -ItemType Directory -Force -Path $bin, $shared | Out-Null
        if (!(Test-Path -LiteralPath $sharedMise -PathType Leaf) -or !(Test-Path -LiteralPath $sharedShim -PathType Leaf) -or
            (Get-FileHash -LiteralPath $sharedMise).Hash -ne $exeHash -or (Get-FileHash -LiteralPath $sharedShim).Hash -ne $shimHash) {
            $scratch = Join-Path $shared ("download." + [guid]::NewGuid().ToString('N'))
            New-Item -ItemType Directory -Path $scratch | Out-Null
            try {
                $asset = "mise-v$version-windows-x64.zip"
                $archive = Join-Path $scratch $asset
                $curl = Join-Path $env:SystemRoot 'System32/curl.exe'
                $curlArgs = @('--fail', '--silent', '--show-error', '--location', '--retry', '2', '--max-time', '180',
                    "https://github.com/jdx/mise/releases/download/v$version/$asset", '--output', $archive)
                & $curl @curlArgs
                if ($LASTEXITCODE -ne 0) { throw "mise download failed (curl exit $LASTEXITCODE)." }
                if ((Get-FileHash -LiteralPath $archive).Hash -ne $checksum) {
                    throw 'mise download failed SHA-256 verification.'
                }

                Expand-Archive -LiteralPath $archive -DestinationPath $scratch
                $executable = Get-ChildItem -LiteralPath $scratch -Filter mise.exe -Recurse -File | Select-Object -First 1
                if ($null -eq $executable) { throw 'The verified archive is missing mise.exe.' }
                $shim = Join-Path $executable.DirectoryName 'mise-shim.exe'
                if ((Get-FileHash -LiteralPath $executable.FullName).Hash -ne $exeHash -or (Get-FileHash -LiteralPath $shim).Hash -ne $shimHash) {
                    throw 'The mise executable or shim failed SHA-256 verification.'
                }
                Move-Item -LiteralPath $shim -Destination $sharedShim -Force
                Move-Item -LiteralPath $executable.FullName -Destination $sharedMise -Force
            }
            finally {
                Remove-Item -LiteralPath $scratch -Recurse -Force
            }
        }
        foreach ($pair in @(@($sharedMise, $mise, $exeHash), @($sharedShim, $installedShim, $shimHash))) {
            $source, $link, $hash = $pair
            if ((Test-Path -LiteralPath $link -PathType Leaf) -and (Get-FileHash -LiteralPath $link).Hash -eq $hash) { continue }
            if (Test-Path -LiteralPath $link) { Remove-Item -LiteralPath $link -Force }
            # Another drive cannot take a hard link.
            try { New-Item -ItemType HardLink -Path $link -Value $source | Out-Null }
            catch { Copy-Item -LiteralPath $source -Destination $link }
        }

        & $mise trust --quiet mise.toml
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & $mise install --locked task
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & $mise exec -- task setup
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        'From this checkout, run .\.tools\bin\mise.exe exec -- task check.'
    }
    finally {
        Pop-Location
        $env:MISE_CEILING_PATHS = $oldCeiling
        $env:MISE_AUTO_INSTALL = $oldAutoInstall
        $env:MISE_EXEC_AUTO_INSTALL = $oldExecAutoInstall
    }
}
