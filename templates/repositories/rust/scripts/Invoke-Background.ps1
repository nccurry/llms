<#
.SYNOPSIS
Run a tool with local background limits, or report the policy with no arguments.
#>
$ErrorActionPreference = 'Stop'
$apply = $env:CI -notin 'true', '1' -and ($IsWindows -or $IsLinux)
if ($apply) {
    if ($IsLinux) {
        $line = Select-String -Path /proc/self/status -Pattern '^Cpus_allowed_list:\s*(.+)$'
        $allowed = @(foreach ($range in $line.Matches[0].Groups[1].Value.Split(',')) {
                $first, $last = $range.Split('-')
                [int]$first..[int]($last ?? $first)
            })
        $priority = 'nice +5'
    }
    else {
        $process = Get-Process -Id $PID
        $mask = $process.ProcessorAffinity.ToInt64()
        $allowed = @(for ($i = 0; $i -lt 64; $i++) {
                if ($mask -band (1L -shl $i)) { $i }
            })
        $priority = 'BelowNormal'
    }
    # Copies with the same inherited CPU set select the same CPUs.
    $keep = [Math]::Max(1, [Math]::Floor($allowed.Count * 2 / 3))
    $selected = @($allowed | Select-Object -First $keep)
}

if (!$args.Count) {
    if ($apply) { "Background: CPUs $($selected -join ','), $priority" }
    else { 'Background: inherited CPU affinity and priority' }
    return
}

# pwsh -File splits arguments such as -maxcpucount:2. Read the original tokens.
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
    $target = 0L
    foreach ($id in $selected) { $target = $target -bor (1L -shl $id) }
    $process.ProcessorAffinity = [IntPtr]::new($target)
    if ($process.PriorityClass -notin 'Idle', 'BelowNormal') {
        $process.PriorityClass = 'BelowNormal'
    }
}
$arguments = @($command | Select-Object -Skip 1)
& "$PSScriptRoot/Invoke-Child.ps1" -Command $command[0] -Arguments $arguments
exit $LASTEXITCODE
