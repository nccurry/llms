<#
.SYNOPSIS
Run a tool with local background limits, or report the policy with no arguments.
#>
param([switch] $Run)

$ErrorActionPreference = 'Stop'
$apply = $env:CI -notin 'true', '1' -and ($IsWindows -or $IsLinux)
if ($apply) {
    $ranks = @{}
    $useAffinity = $IsLinux
    if ($IsLinux) {
        $line = Select-String -LiteralPath /proc/self/status -Pattern '^Cpus_allowed_list:\s*(.+)$'
        $allowed = @(foreach ($range in $line.Matches[0].Groups[1].Value.Split(',')) {
                $bounds = $range.Split('-')
                [int]$bounds[0]..[int]$bounds[-1]
            })
        foreach ($id in $allowed) {
            $path = "/sys/devices/system/cpu/cpu$id/cpu_capacity"
            $capacity = Get-Content -LiteralPath $path -ErrorAction SilentlyContinue
            if ($capacity -notmatch '^[0-9]+$') { break }
            $ranks[$id] = [int]$capacity
        }
        $priority = 'nice +5'
    }
    else {
        $process = Get-Process -Id $PID
        try {
            Add-Type -LiteralPath "$PSScriptRoot/WindowsCpuSets.cs"
            $useAffinity = [WindowsCpuSets]::GetActiveProcessorGroupCount() -eq 1
            if ($useAffinity) {
                foreach ($cpu in [WindowsCpuSets]::Read()) { $ranks[[int]$cpu.Index] = $cpu.EfficiencyClass }
            }
        }
        catch { Write-Verbose "CPU topology unavailable: $_" }
        if ($useAffinity) {
            $mask = $process.ProcessorAffinity.ToInt64()
            $allowed = @(for ($i = 0; $i -lt [IntPtr]::Size * 8; $i++) {
                    if ($mask -band (1L -shl $i)) { $i }
                })
        }
        $priority = 'BelowNormal'
    }
    if ($useAffinity) {
        $selected = @(& "$PSScriptRoot/Select-BackgroundCpu.ps1" -Allowed $allowed -Ranks $ranks)
    }
}

if (!$Run) {
    if ($apply -and !$useAffinity) { "Background: inherited CPU affinity (single group unconfirmed), $priority" }
    elseif ($apply) { "Background: CPUs $($selected -join ','), $priority" }
    else { 'Background: inherited CPU affinity and priority' }
    return
}

# -CommandWithArgs keeps -? away from script help. Read raw tokens to preserve -maxcpucount:2.
$tokens = [Environment]::GetCommandLineArgs()
$separator = [Array]::IndexOf($tokens, '--')
if ($separator -lt 0 -or $separator + 1 -ge $tokens.Length) { throw 'Pass -- followed by an executable.' }
$command = $tokens[($separator + 1)..($tokens.Length - 1)]

if ($apply -and $IsLinux) {
    # Linux affinity and niceness apply to threads. Set both on the child itself.
    & nice -n 5 taskset -c ($selected -join ',') @command
    exit $LASTEXITCODE
}
if ($apply -and $IsWindows) {
    if ($useAffinity) {
        $target = 0L
        foreach ($id in $selected) { $target = $target -bor (1L -shl $id) }
        $process.ProcessorAffinity = [IntPtr]::new($target)
    }
    if ($process.PriorityClass -notin 'Idle', 'BelowNormal') {
        $process.PriorityClass = 'BelowNormal'
    }
}
$arguments = @($command | Select-Object -Skip 1)
& "$PSScriptRoot/Invoke-Child.ps1" -Command $command[0] -Arguments $arguments
exit $LASTEXITCODE
