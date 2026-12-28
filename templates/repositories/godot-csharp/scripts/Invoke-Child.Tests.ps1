Describe 'Invoke-Child' {
    It 'preserves argument boundaries and exit status' {
        $fixture = Join-Path $TestDrive 'child with spaces.ps1'
        @'
[Console]::Out.Write($args[0] + '|' + $args[1])
[Console]::Error.Write('fixture error')
exit 7
'@ | Set-Content -LiteralPath $fixture

        $helper = Join-Path $PSScriptRoot 'Invoke-Child.ps1'
        $pwsh = (Get-Process -Id $PID).Path
        $childArgs = @('-NoProfile', '-NonInteractive', '-File', $fixture, 'a path', '-option')
        $stdout = & $helper -Command $pwsh -Arguments $childArgs 2> (Join-Path $TestDrive 'stderr.txt')
        $code = $LASTEXITCODE

        $stdout | Should -BeExactly 'a path|-option'
        Get-Content -LiteralPath (Join-Path $TestDrive 'stderr.txt') -Raw | Should -Match 'fixture error'
        $code | Should -Be 7
    }

    It 'fails for an invalid executable' {
        $helper = Join-Path $PSScriptRoot 'Invoke-Child.ps1'
        { & $helper -Command (Join-Path $TestDrive 'missing') } | Should -Throw
    }
}

Describe 'Background work' {
    It 'passes native options to the tool and returns its exit code' {
        $probe = '[Environment]::GetCommandLineArgs()[-3..-1] -join "|"; exit 7'
        $output = & task --silent --exit-code test:adhoc -- pwsh -NoProfile -CommandWithArgs $probe 'a path' '-jobs:2' '-?' 2>$null
        $code = $LASTEXITCODE
        $output | Should -BeExactly 'a path|-jobs:2|-?'
        $code | Should -Be 7
    }

    It 'applies local CPU limits and leaves CI alone' -Skip:(!$IsLinux -and !$IsWindows) {
        $probe = {
            if ($IsWindows) {
                $process = Get-Process -Id $PID
                $process.ProcessorAffinity.ToInt64() -band [bigint][uint64]::MaxValue
                $process.PriorityClass.ToString()
            }
            else {
                $mask = (taskset -p $PID).Split()[-1]
                [bigint]::Parse("0$mask", 'HexNumber')
                nice
            }
        }
        $mask, $priority = & $probe
        $childMask, $childPriority = & task --silent test:adhoc -- pwsh -NoProfile -Command "$probe"
        $LASTEXITCODE | Should -Be 0
        if ($env:CI -notin 'true', '1') {
            $keep = [Math]::Max(1, [Math]::Floor([double][bigint]::PopCount($mask) * 2 / 3))
            while ([bigint]::PopCount($mask) -gt $keep) {
                $mask = [bigint]$mask -bxor ([bigint]1 -shl [int][bigint]::Log2($mask))
            }
            if ($IsLinux) { $priority = [Math]::Min(19, [int]$priority + 5) }
            elseif ($priority -ne 'Idle') { $priority = 'BelowNormal' }
        }
        $childMask | Should -BeExactly "$mask"
        $childPriority | Should -BeExactly "$priority"
    }
}
