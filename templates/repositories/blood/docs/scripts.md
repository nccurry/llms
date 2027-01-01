# Scripts

Use Task for single tool calls and scripts for operations that need branching,
process handling or cleanup. The bootstrap scripts resolve the repository from
their own location. After setup, share one implementation for any operation
that runs on both platforms.

Use the file-display examples to check quoting. From the repository root on
Linux, run:

```sh
./scripts/show-file.sh -- "docs/README.md"
```

After setup, the PowerShell example can run a native child with an array of
arguments. For example, list the tracked README from the repository root:

```powershell
.\scripts\Invoke-Child.ps1 -Command git -Arguments @('ls-files', '--', 'docs/README.md')
```

Pass paths and other arguments as separate values. In Bash, start with
`set -euo pipefail`, quote expansions and use arrays when collecting
arguments. In PowerShell, use `-LiteralPath` for file operations and pass
native arguments with an array. Check `$LASTEXITCODE` immediately after a
native command.

Keep stdout for the result and stderr for usage and errors. Give each process
a bounded deadline when automating a child invocation. Run `task lint` and
exercise the real entry point with an invalid call and a valid path containing
spaces before committing a script change.
