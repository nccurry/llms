# Dependency check (one other repository)

Use this as the prompt for a subagent, or follow it yourself, for each
repository the PLC waits on. Fill in the placeholders.

---

Check whether a dependency is already delivered. Read the available
evidence and leave files, refs, and checkouts untouched. Fetch only if the
calling workflow allows ref updates and needs the source.

- Repository: `<path or remote URL>`
- Target branch: `<usually main>`
- What the plan waits for: `<feature, function, API, or ticket ID>`
- How the plan describes it: `<quote from the packet>`

Steps:

1. Find the current target commit with `git ls-remote` or the host's tools.
2. Inspect that commit locally if available or use the host's files and
   PR/MR tools. Label evidence from a cached ref with the commit it covers.
3. If the target lacks the dependency, look for an open branch or PR/MR
   that adds it.

Reply in this form:

```text
Dependency: <name>
State: delivered | in review | in progress | not started | unknown
Evidence: <commit, PR/MR, or file and line on origin/<target>, with the commit checked>
Local checkout behind origin: <yes, N commits | no | not checked>
Unknown: <anything you could not check, and why>
```

Report what you found, not what the plan expects. Say "unknown" rather than
guessing.
