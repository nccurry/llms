$script:GodotPin = Import-PowerShellDataFile (Join-Path $PSScriptRoot 'GodotTools.psd1')
$script:GodotRoot = Join-Path (Split-Path -Parent $PSScriptRoot) ('.tools/godot/' + $GodotPin.Release)
$script:GodotPlatform = if ($IsWindows) { $GodotPin.Windows } elseif ($IsLinux) { $GodotPin.Linux }
$script:GodotArchiveName = "Godot_v$($GodotPin.Release)_mono_$($GodotPlatform.Suffix)"
$script:GodotBinaryName = if ($IsWindows) { "$GodotArchiveName.exe" } else { $GodotArchiveName.Replace('linux_x86_64', 'linux.x86_64') }
$script:GodotExecutable = Join-Path $GodotRoot "$GodotArchiveName/$GodotBinaryName"
$script:GodotConsole = if ($IsWindows) { Join-Path $GodotRoot "$GodotArchiveName/${GodotArchiveName}_console.exe" } else { $GodotExecutable }
$script:GodotProfile = Join-Path $GodotRoot 'profile'
$script:GodotTemplate = Join-Path $GodotProfile "godot/export_templates/$($GodotPin.Version)/linux_release.x86_64"

function Set-GodotProfile {
    $env:XDG_DATA_HOME = $GodotProfile
    $env:XDG_CONFIG_HOME = $GodotProfile
    $env:XDG_CACHE_HOME = $GodotProfile
    if ($IsWindows) {
        $env:APPDATA = $GodotProfile
        $env:LOCALAPPDATA = $GodotProfile
    }
}

function Get-GodotEditor {
    if (!(Test-Path -LiteralPath $GodotExecutable -PathType Leaf)) {
        throw "Godot .NET editor missing: $GodotExecutable. Run task setup."
    }
    $version = & $GodotConsole --version
    if ($LASTEXITCODE -ne 0 -or $version -notlike "$($GodotPin.Version).*") {
        throw "Expected Godot $($GodotPin.Version) at '$GodotExecutable', got '$version'. Remove this checkout's Godot install under .tools/godot and run task setup."
    }
    $managedApi = Join-Path (Split-Path -Parent $GodotExecutable) 'GodotSharp/Api/Debug/GodotSharp.dll'
    if (!(Test-Path -LiteralPath $managedApi -PathType Leaf)) {
        throw "Godot's managed API is missing: $managedApi. Remove this checkout's Godot install under .tools/godot and run task setup."
    }
    if ($IsLinux -and !(Test-Path -LiteralPath $GodotTemplate -PathType Leaf)) {
        throw "Linux export template missing: $GodotTemplate. Run task setup."
    }
    $GodotExecutable
}
