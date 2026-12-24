# Shared by script checks and doctor. Importing this file loads no tools.
function Get-ScriptToolManifest {
    param([Parameter(Mandatory)][string] $Name)
    $locked = Import-PowerShellDataFile -LiteralPath (Join-Path $PSScriptRoot 'ScriptTools.psd1')
    return Join-Path $PSScriptRoot "../.tools/powershell/$Name/$($locked[$Name].Version)/$Name.psd1"
}
