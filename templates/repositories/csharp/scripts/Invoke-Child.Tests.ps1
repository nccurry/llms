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

Describe 'Background tool arguments' {
    It 'preserves native options containing colons and the exit code' {
        $fixture = Join-Path $TestDrive 'print arguments.ps1'
        '[Environment]::GetCommandLineArgs()[-2..-1] -join "|"; exit 7' | Set-Content -LiteralPath $fixture
        $helper = Join-Path $PSScriptRoot 'Invoke-Background.ps1'
        $pwsh = (Get-Process -Id $PID).Path
        $output = & $pwsh -NoProfile -File $helper -- $pwsh -NoProfile -File $fixture 'a path' '-jobs:2'
        $code = $LASTEXITCODE
        $output | Should -BeExactly 'a path|-jobs:2'
        $code | Should -Be 7
    }
}
