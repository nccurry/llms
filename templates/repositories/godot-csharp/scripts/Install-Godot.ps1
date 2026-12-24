<#
.SYNOPSIS
Installs the verified Godot .NET editor and, on Linux, the matching export template.
#>
[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
. (Join-Path $PSScriptRoot 'GodotTools.ps1')

function Save-VerifiedArchive {
    param(
        [string] $Name,
        [string] $Sha256,
        [string] $Destination
    )
    $uri = "https://github.com/godotengine/godot/releases/download/$($GodotPin.Release)/$Name"
    Invoke-WebRequest -Uri $uri -OutFile $Destination
    $hash = (Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash
    if ($hash -ne $Sha256) {
        throw "Godot checksum mismatch for $Name. Expected $Sha256; got $hash. Rerun task setup."
    }
}

$staging = Join-Path $GodotRoot ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $staging -Force | Out-Null
try {
    if (!(Test-Path -LiteralPath $GodotBundle)) {
        $archive = Join-Path $staging 'editor.zip'
        Save-VerifiedArchive "$GodotArchiveName.zip" $GodotPlatform.Sha256 $archive
        [IO.Compression.ZipFile]::ExtractToDirectory($archive, $staging)
        if ($IsLinux) {
            & chmod +x (Join-Path $staging "$GodotArchiveName/$GodotBinaryName")
            if ($LASTEXITCODE -ne 0) { throw 'Could not make the Godot editor executable. Rerun task setup.' }
        }
        # Windows can briefly hold a newly extracted executable open.
        for ($attempt = 1; ; $attempt++) {
            try {
                [IO.Directory]::Move((Join-Path $staging $GodotArchiveName), $GodotBundle)
                break
            }
            catch [UnauthorizedAccessException], [IO.IOException] {
                if (!$IsWindows -or $attempt -ge 4) { throw }
                Start-Sleep -Milliseconds 500
            }
        }
    }
    if ($IsLinux -and !(Test-Path -LiteralPath $GodotTemplate -PathType Leaf)) {
        $archive = Join-Path $staging 'templates.tpz'
        Save-VerifiedArchive "Godot_v$($GodotPin.Release)_mono_export_templates.tpz" $GodotPin.Linux.TemplateSha256 $archive

        $templateName = Split-Path -Leaf $GodotTemplate
        $template = Join-Path $staging $templateName
        $zip = [IO.Compression.ZipFile]::OpenRead($archive)
        try {
            $entry = $zip.GetEntry("templates/$templateName")
            if ($null -eq $entry) { throw "Missing $templateName in the verified release." }
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $template)
        }
        finally {
            $zip.Dispose()
        }
        & chmod +x $template
        if ($LASTEXITCODE -ne 0) { throw 'Could not make the export template executable. Rerun task setup.' }
        New-Item -ItemType Directory -Path (Split-Path -Parent $GodotTemplate) -Force | Out-Null
        [IO.File]::Move($template, $GodotTemplate)
    }
    "Godot editor: $(Get-GodotEditor)"
}
finally {
    Remove-Item -LiteralPath $staging -Recurse -Force
}
