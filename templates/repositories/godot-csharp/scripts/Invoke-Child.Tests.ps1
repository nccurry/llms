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
            $policy = & "$PSScriptRoot/Invoke-Background.ps1"
            if ($policy -match '^Background: CPUs ([0-9,]+), ') {
                $ids = $Matches[1].Split(',')
                $ids.Count | Should -Be $keep
                $expected = [bigint]0
                foreach ($id in $ids) { $expected = $expected -bor ([bigint]1 -shl [int]$id) }
                ($expected -band $mask) | Should -Be $expected
                $mask = $expected
            }
            else {
                $policy | Should -Match 'inherited CPU groups'
            }
            if ($IsLinux) { $priority = [Math]::Min(19, [int]$priority + 5) }
            elseif ($priority -ne 'Idle') { $priority = 'BelowNormal' }
        }
        $childMask | Should -BeExactly "$mask"
        $childPriority | Should -BeExactly "$priority"
    }
}

Describe 'Background CPU selection' {
    It 'prefers lower ranks within the inherited set and breaks ties by ID' {
        $ranks = @{ 0 = 0; 2 = 3; 5 = 2; 8 = 1; 10 = 2 }
        $ids = & "$PSScriptRoot/Select-BackgroundCpu.ps1" -Allowed 2, 5, 8, 10 -Ranks $ranks
        ($ids -join ',') | Should -Be '8,5'
    }

    It 'uses ascending IDs for uniform, partial or missing data and keeps a single CPU' {
        $selectCpu = Join-Path $PSScriptRoot 'Select-BackgroundCpu.ps1'
        foreach ($ranks in @(@{ 1 = 0; 4 = 0; 9 = 0 }, @{ 1 = 2; 9 = 1 }, @{})) {
            $ids = & $selectCpu -Allowed 1, 4, 9 -Ranks $ranks
            ($ids -join ',') | Should -Be '1,4'
        }
        & $selectCpu -Allowed 7 -Ranks @{} | Should -Be 7
    }
}
