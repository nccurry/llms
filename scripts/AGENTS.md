# Setup scripts

Keep single commands in Task. Use scripts for branching, cleanup and
process handling. Resolve checkout paths from the entry point and pass
arguments separately. Preserve exit codes and keep diagnostics out of JSON
output. Keep bootstrap compatible with POSIX sh and Windows PowerShell 5.1.

Run the changed command from a checkout with spaces. Check success, a bad
argument and a repeat run. Use disposable profiles for any writes.
