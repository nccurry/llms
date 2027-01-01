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
                $policy | Should -Match 'single group unconfirmed'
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

Describe 'Windows processor groups' -Skip:(!$IsWindows -or $env:CI -in 'true', '1') {
    It 'keeps inherited affinity when group detection reports <result>' -ForEach @(
        @{ result = 'multiple groups'; body = 'return 2;' }
        @{ result = 'an error'; body = 'throw new System.Exception();' }
    ) {
        foreach ($file in 'Invoke-Background.ps1', 'Invoke-Child.ps1', 'Select-BackgroundCpu.ps1') {
            Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination $TestDrive
        }
        "public class WindowsCpuSets { public static int GetActiveProcessorGroupCount() { $body } }" |
            Set-Content -LiteralPath (Join-Path $TestDrive 'WindowsCpuSets.cs')
        $launcher = Join-Path $TestDrive 'Invoke-Background.ps1'
        $probe = '$p = Get-Process -Id $PID; $p.ProcessorAffinity.ToInt64(); $p.PriorityClass.ToString()'
        $mask, $priority = & pwsh -NoProfile -CommandWithArgs '& $args[0] -Run; exit $LASTEXITCODE' $launcher -- pwsh -NoProfile -Command $probe
        $LASTEXITCODE | Should -Be 0
        $parent = Get-Process -Id $PID
        $mask | Should -BeExactly "$($parent.ProcessorAffinity.ToInt64())"
        $priority | Should -Be $(if ($parent.PriorityClass -eq 'Idle') { 'Idle' } else { 'BelowNormal' })
    }
}

Describe 'Linux CPU capacity' -Skip:(!$IsLinux -or $env:CI -in 'true', '1') {
    It 'ranks sparse inherited IDs by numeric kernel capacity' {
        Mock Select-String { @{ Matches = @([regex]::Match('Cpus_allowed_list: 2,5,8-9', $Pattern[0])) } }
        Mock Get-Content {
            if ($LiteralPath[0] -match '/cpu(\d+)/cpu_capacity$') {
                return @{ '2' = '1024'; '5' = '810'; '8' = '700'; '9' = '810' }[$Matches[1]]
            }
        }
        & "$PSScriptRoot/Invoke-Background.ps1" | Should -BeExactly 'Background: CPUs 8,5, nice +5'
    }
}
