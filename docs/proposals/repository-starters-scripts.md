# Script conventions for the starter repositories

[Back to the proposal](repository-starters.md). These conventions adapt the scoped shell instructions found in the local review and the PowerShell bootstrap, CI selection and CLI fixture patterns. Put the short rules in scripts/AGENTS.template.md and link to examples. Apply the same checks to root bootstrap files.

## Decide where a command belongs

- Keep a single tool invocation in Task. Move branching, retries, argument parsing, process capture or cleanup to a named script. Use a language-native test when assertions concern application behavior.
- Keep bootstrap portable. Provide Bash or POSIX sh for Unix and a PowerShell entry point for Windows. After setup, select one implementation for each operation. Use pinned pwsh across platforms when the task already needs PowerShell. Avoid maintaining two copies of the same business logic.
- Share code inside a starter when two callers need the same behavior. Use a narrowly named library such as scripts/lib/process.sh or scripts/lib/Process.psm1. Export only the operations callers need. No network calls, PATH edits, directory changes or shell option changes on import.
- Resolve paths from the script file. Let the caller choose output directories. Create a unique temporary directory per run. Remove only resources created by that invocation, including when interrupted. Keep failure evidence outside temporary paths. Never delete from a path supplied by an unchecked environment variable.
- Reserve stdout for results, stderr for diagnostics. Document exit codes, required tools, environment, side effects and examples. Never print tokens or enable tracing around secrets. Use explicit timeouts. Retry only bounded, transient, safe operations. Preserve the first actionable failure.

## Bash and POSIX sh

Use Bash for scripts that need arrays or pipelines. Follow the [Google shell guide](https://google.github.io/styleguide/shellguide) for quoting, functions and readability. Use two spaces and a main function. Start Bash executables with an env bash shebang and `set -euo pipefail`. Handle expected nonzero results explicitly. Strict mode has exceptions inside conditions and lists.

```bash
#!/usr/bin/env bash
set -euo pipefail

usage() {
  printf '%s\n' 'Usage: show-file [--] PATH' >&2
}

main() {
  case "${1-}" in
    -h | --help) usage; return 0 ;;
    --) shift ;;
    -*) usage; return 2 ;;
  esac
  if (( $# != 1 )); then
    usage
    return 2
  fi
  cat -- "$1"
}

main "$@"
```

- Use one while/case loop for multiple flags. Validate the value before shifting. Support -- to separate flags from operands. Simple positional scripts can validate arity and print usage. Environment-only entry points reject unexpected arguments.
- Quote expansions. Use arrays and `"${args[@]}"` to preserve boundaries. Avoid eval. Separate declaration and command substitution so local does not hide a command failure. Use -- before paths where supported.
- Use `#!/bin/sh` and `set -eu` for POSIX bootstrap when Bash is unavailable. Avoid arrays, Bash tests and assumptions about pipefail. Download to a file, verify the pinned checksum, then execute. A failed download must stop setup.
- Sourced files omit the shebang and declare the dialect with `# shellcheck shell=bash` or `# shellcheck shell=sh`. Leave strict mode and traps to the caller.
- Run ShellCheck and shfmt in diff mode with matching dialects. Include extensionless entry points and sourced files. Validate POSIX scripts with a POSIX shell. Scope any suppression to the relevant line and explain why.

## PowerShell

Use PowerShell 7 for installed tools. If bootstrap promises Windows PowerShell 5.1 support, parse and run that one file under 5.1 before depending on pwsh. Use four spaces, approved Verb-Noun names, full cmdlets and comment-based help. Prefer mandatory typed parameters and validation attributes over a handwritten switch parser. For unattended scripts use -NonInteractive to prevent prompts.

```powershell
<#
.SYNOPSIS
Checks a tracked path without changing the caller's location.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateNotNullOrEmpty()]
    [string] $Path
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$gitArgs = @('-C', $root, 'ls-files', '--error-unmatch', '--', $Path)
& git @gitArgs
$code = $LASTEXITCODE
if ($code -ne 0) {
    exit $code
}
```

This example lives directly under scripts/. Git interprets its final argument as a pathspec. Add Git's global --literal-pathspecs option when only literal filenames are valid.

- Prefer Join-Path, -LiteralPath and absolute paths. If location must change, pair Push-Location and Pop-Location in try/finally. Library functions throw on failure. Only an executable entry point exits the process.
- Use the call operator and splat an argument array. Check LASTEXITCODE immediately after a native process. ErrorActionPreference alone is insufficient across hosts. Preserve a native failure before cleanup invokes another command. Keep expected negative test cases distinct from unexpected tool failures.
- Invoke files with `pwsh -NoProfile -NonInteractive -File`. Keep arguments as data through Task and mise. If the wrapper loses quoting, pass a JSON array through a scoped environment variable, decode once and test exact arguments at the child. Never concatenate user input into a command string.
- Return objects from helpers. Capture streams separately for process assertions. Use Write-Verbose for progress and suppress incidental cmdlet output. Specify UTF-8 and line endings for generated files.
- Pin [PSScriptAnalyzer](https://learn.microsoft.com/en-us/powershell/module/psscriptanalyzer/invoke-scriptanalyzer) and store rules in a settings file. Fail required diagnostics explicitly. Compare Invoke-Formatter output without writing in check mode. Exercise process behavior with [Pester](https://github.com/pester/Pester).

## Minimum fixture matrix

| Probe | Expected result |
| --- | --- |
| Help, invalid flag, missing value, unexpected argument | Help succeeds before tool discovery. Invalid calls fail before writes. |
| Alternate working directory, spaces, Unicode, leading dash, empty argument, Windows drive path | Child receives exact intended arguments. Caller location survives. |
| Missing tool, bad checksum, unavailable network | Actionable failure with no unverified execution and no partial success stamp |
| Child prints both streams then exits 7 | Captured streams remain distinct and wrapper reports failure |
| Repeated setup and two concurrent runs | Stable tracked files, distinct output directories and no cross-run cleanup |
| Interrupted process | Bounded shutdown and preserved diagnostics |

Keep the examples small. Test public behavior through Task as well as direct invocation when a wrapper changes the argument path.
