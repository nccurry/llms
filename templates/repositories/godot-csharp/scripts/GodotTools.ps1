if ((!$IsWindows -and !$IsLinux) -or [Runtime.InteropServices.RuntimeInformation]::OSArchitecture -ne 'X64') {
    throw 'The pinned Godot .NET bundle supports Linux x64 and Windows x64.'
}

$script:GodotPin = Import-PowerShellDataFile (Join-Path $PSScriptRoot 'GodotTools.psd1')
$script:GodotRoot = Join-Path (Split-Path -Parent $PSScriptRoot) ('.tools/godot/' + $GodotPin.Release)
$script:GodotPlatform = if ($IsWindows) { $GodotPin.Windows } elseif ($IsLinux) { $GodotPin.Linux }
$script:GodotArchiveName = "Godot_v$($GodotPin.Release)_mono_$($GodotPlatform.Suffix)"
$script:GodotBinaryName = if ($IsWindows) { "$GodotArchiveName.exe" } else { $GodotArchiveName.Replace('linux_x86_64', 'linux.x86_64') }
$script:GodotBundle = Join-Path $GodotRoot $GodotArchiveName
$script:GodotExecutable = Join-Path $GodotBundle $GodotBinaryName
$script:GodotConsole = if ($IsWindows) { Join-Path $GodotBundle "${GodotArchiveName}_console.exe" } else { $GodotExecutable }
$script:GodotProfile = Join-Path $GodotRoot 'profile'
$script:GodotTemplate = Join-Path $GodotProfile "godot/export_templates/$($GodotPin.Version)/linux_release.x86_64"

function Get-GodotEditor {
    if (!(Test-Path -LiteralPath $GodotBundle)) {
        throw "Godot .NET editor is missing: $GodotBundle. Run task setup."
    }

    $managedApi = Join-Path $GodotBundle 'GodotSharp/Api/Debug/GodotSharp.dll'
    foreach ($file in $GodotExecutable, $GodotConsole, $managedApi) {
        if (!(Test-Path -LiteralPath $file -PathType Leaf)) {
            throw "Incomplete Godot .NET bundle. Missing $file. Remove the editor bundle at '$GodotBundle' and run task setup."
        }
    }
    $version = & $GodotConsole --version
    if ($LASTEXITCODE -ne 0 -or $version -notlike "$($GodotPin.Version).*") {
        throw "Expected Godot $($GodotPin.Version) at '$GodotExecutable', got '$version'. Remove the editor bundle at '$GodotBundle' and run task setup."
    }
    if ($IsLinux -and !(Test-Path -LiteralPath $GodotTemplate -PathType Leaf)) {
        throw "Linux export template missing: $GodotTemplate. Run task setup."
    }
    $GodotExecutable
}
