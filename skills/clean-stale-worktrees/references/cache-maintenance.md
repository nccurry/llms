# Review host caches

Use this when asked to review caches across tasks, or when checkout cleanup
finds output whose owner or consumers are unclear. Default to a read-only
report over named roots. Removing cache data requires a separate request
covering the host, cache and removal scope. Task closeout does not grant that
authority.

## Inventory

- Reuse the [cleanup check](cleanup-check.md) for a known campaign or recorded
  output paths. Compare workspace candidates with live Git registrations and
  directory identity. Include detached and locked checkouts and relevant
  workspaces outside Git. Use existing tool metadata, configuration and
  process inspection. Do not start build servers for discovery, recreate
  missing workspaces, or fetch dependencies during the preview.
- For each candidate report its exact canonical path, category, filesystem and
  mount, age and what timestamp it measures, allocated bytes, owning workspace
  and current consumers. Categories include private build output, shared
  caches, required offline inputs and unknown data. Report unreadable entries,
  missing mounts, aliases, and measurement limits. Treat old inventories as
  leads. A missing workspace marker or a reused path cannot prove a candidate
  is unused.
- Use the host's disk usage tool without following links or crossing nested
  mounts to measure allocated bytes. Report the helper's apparent bytes
  separately, and distinguish both from actual free space. If measuring
  reclamation, compare free bytes on the same filesystem before and after.
  Concurrent writes, snapshots and hard links can affect the result.

## Act within the maintenance request

Review the current cache policy with the owner. Identify offline inputs and
verify recovery under the intended network conditions before expiring data that
may be needed. Keep shared and unknown entries until the affected owners clear
them. Apply the [path and use checks](task-output.md#confirm-each-path), including
coordination with current and future writers, before an authorized change.

Use the tool's documented retention or removal method for the scoped cache
category. For retention within a cache, verify that the selected entries
expired and the expected newer or protected entries remain. For complete
removal, verify absence with the [output procedure](task-output.md#clean-and-verify).
Preserve paths with blockers and report the reason and next check. A repeat
run leaves confirmed absences alone.

A base whose workspace is missing or reused stays pending unless a separate
maintenance request covers that orphaned base. Confirm its identity and
disposable contents independently and use a documented method that needs no
original workspace. Avoid removing a shared parent to clear one candidate.
