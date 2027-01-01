<#
.SYNOPSIS
Runs the built executable in an isolated directory and checks its output bytes and exit status.
#>
[CmdletBinding()]
param([Parameter(Mandatory)][string] $Binary)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Add-Type -LiteralPath "$PSScriptRoot/ProductRunner.cs"

$executable = (Resolve-Path -LiteralPath $Binary).Path
$usage = "Usage: $([IO.Path]::GetFileNameWithoutExtension($executable)) greet NAME`n"
$cases = @(
    @{ Name = 'ada'; Arguments = @('greet', 'Ada'); Code = 0; Stdout = "Hello, Ada!`n"; Stderr = '' }
    @{ Name = 'unicode'; Arguments = @('greet', "Zo`u{eb} Lee"); Code = 0; Stdout = "Hello, Zo`u{eb} Lee!`n"; Stderr = '' }
    @{ Name = 'blank'; Arguments = @('greet', '   '); Code = 2; Stdout = ''; Stderr = $usage }
    @{ Name = 'wide-blank'; Arguments = @('greet', "`u{3000}"); Code = 2; Stdout = ''; Stderr = $usage }
    @{ Name = 'missing'; Arguments = @('greet'); Code = 2; Stdout = ''; Stderr = $usage }
    @{ Name = 'unknown'; Arguments = @('unknown', 'Ada'); Code = 2; Stdout = ''; Stderr = $usage }
    @{ Name = 'extra'; Arguments = @('greet', 'Ada', 'extra'); Code = 2; Stdout = ''; Stderr = $usage }
)

$reports = Join-Path (Split-Path -Parent $PSScriptRoot) "artifacts/e2e/$([guid]::NewGuid().ToString('N'))"
$userProfile = Join-Path $reports 'profile'
$workspace = Join-Path $userProfile 'empty workspace'
New-Item -ItemType Directory -Path $workspace -Force | Out-Null
$utf8 = [Text.UTF8Encoding]::new($false)

$failures = @(
    foreach ($case in $cases) {
        $start = [Diagnostics.ProcessStartInfo]::new($executable)
        $case.Arguments | ForEach-Object { $start.ArgumentList.Add($_) }
        $start.WorkingDirectory = $workspace
        $start.Environment.Clear()
        foreach ($key in 'HOME', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA', 'TMPDIR', 'TEMP', 'TMP') {
            $start.Environment[$key] = $userProfile
        }
        if ($IsWindows) { $start.Environment['SystemRoot'] = $env:SystemRoot }

        $result = [ProductRunner]::Run($start)
        [IO.File]::WriteAllBytes((Join-Path $reports "$($case.Name).stdout"), $result.Stdout)
        [IO.File]::WriteAllBytes((Join-Path $reports "$($case.Name).stderr"), $result.Stderr)
        [IO.File]::WriteAllText((Join-Path $reports "$($case.Name).status"), "$($result.Status)`n")

        # PowerShell ignores some characters when it compares text, so compare the bytes.
        $got = @($result.Status, [Convert]::ToHexString($result.Stdout), [Convert]::ToHexString($result.Stderr)) -join '|'
        $want = @(
            "exit $($case.Code)"
            [Convert]::ToHexString($utf8.GetBytes($case.Stdout))
            [Convert]::ToHexString($utf8.GetBytes($case.Stderr))
        ) -join '|'
        if ($got -ne $want) {
            $shown = [ordered]@{
                status = $result.Status; stdout = $utf8.GetString($result.Stdout); stderr = $utf8.GetString($result.Stderr)
            }
            $expected = [ordered]@{ status = "exit $($case.Code)"; stdout = $case.Stdout; stderr = $case.Stderr }
            "$($case.Name): got $(ConvertTo-Json -Compress -EscapeHandling EscapeNonAscii $shown), " +
            "want $(ConvertTo-Json -Compress -EscapeHandling EscapeNonAscii $expected)"
        }
        if ($result.Interrupted) { break }
    }
)
Remove-Item -LiteralPath $userProfile -Recurse -Force
if ($failures.Count) {
    $failures | ForEach-Object { [Console]::Error.WriteLine($_) }
    [Console]::Error.WriteLine("The executable failed $($failures.Count) of $($cases.Count) cases. Rerun task test:e2e. Reports: $reports")
    exit 1
}
"The executable passed $($cases.Count) cases. Reports: $reports"
