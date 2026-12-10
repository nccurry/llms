# Child assignment

Read when assigning implementation or discovery work under PLC execution.

Every assignment includes:

- Absolute checkout, branch, immutable base, PLC files, and selected block.
- Prerequisites, named requirements/design goals, acceptance checks, and exit
  criteria. Discoveries do not expand these without the parent's scope review
  and any required user approval.
- Owned files, APIs, and behavior. State allowed exceptions explicitly; the
  default does not permit fixes outside the assignment.
- Integration route, target, and stopping point. For MR work, carry the
  phase's benefit, proving check, and real prerequisites into the assignment.
  Identify who opens the MR and whether the endpoint is review or merge.
- Focused/project checks, required audit coverage, and reporting requirements.
- Completion-map rows and the proof required for each.
- Absolute paths to plain-english, design-for-change, and verify-before-claiming,
  with instructions to read/apply all three before work.
- Any prescribed model/effort and the parent's decision/escalation rules.
- The final cleanup target and the parent's cleanup ownership. Identify any
  unfinished source or running processes that must survive handoff, with their
  owner and the condition that ends retention.
- Whether the checkout delivers source or is a disposable experiment/review
  copy. For experiments, identify any useful changes or reproducers to keep
  and when the parent can retire the copy, including after a failed attempt.

Tell the child to read local instructions, source, PLC, goals, and prerequisites
before editing and report which skill paths it loaded. It must use only its own
checkout, not the integration checkout, another child's files, or main.
For a named model preset, apply the worker profile linked from that skill to
the assignment and review.

The child runs focused checks during work and the project checks covering its
delivery. After meaningful changes it pauses writers and asks the parent to
coordinate the strict audit, supplying scope, base, current revision/diff, and
existing evidence. It does not spawn implementation or review agents.

After parent-verified findings, the child repairs every actionable in-scope
issue, including P3, and reruns affected checks. An unresolved material choice
goes to the parent; independent work continues.

Update maintained project documentation when behavior changes, and record
completion evidence only in assigned PLC sections. Update current guidance in
place, preserve IDs and rationale, and reconcile conflicting text. Keep status
and evidence concise in the sections the parent assigned; link results instead
of repeating them or restating the skill's general workflow. When the child
finds information that meets a trigger in `plc-planning`'s Adding files rule
for a file the packet lacks, it reports that to the parent, which grows the
packet.
Keep session narration out of requirements and design.
Commit useful implementation notes in the assigned packet before handoff.
Delete temporary notes when no longer useful. Report raw receipts separately;
they may be discarded after merge or checkout closure without an archive.
Report proposed scope additions to the parent without adopting them. Stop at
the assigned exit criteria and required handoff; leave optional discoveries as
outside-scope follow-ups. Do not claim whole-phase completion for a smaller block.

Deliver a clean commit with changed files, tested revision, exact commands and
results, audit scope/verdict/evidence, findings fixed, and open decisions.
Only PASS satisfies strict audit acceptance.

A child may commit its branch but cannot merge/rebase shared branches. Push
or open an MR only as authorized by the assigned integration route. Before
release, include this record in the handoff, even when the commit is clean:

```text
Checkout: <absolute path>, HEAD <commit>
Released: yes / no — <specific active check or recovery dependency>
Processes still using it: <none or specific processes>
Local files still needed: <none or exact paths and purpose>
```

Identify build directories outside the checkout too, including shared targets;
release of a checkout does not release a target another writer still uses.
Report unknown users as unresolved rather than declaring a release.

When the parent accepts the contribution into a retained
branch, obtain the child's release and account for needed local source and
notes. The child stops its own writers; the parent closes the checkout during
that handoff unless a named check or recovery step still needs it. Keep the
branch until its separate deletion checks pass. Pending campaign or final-target
acceptance alone does not keep the donor checkout. The child does not delete
its own checkout.
Do not require preservation of every checkout, executable, or receipt when
handing off to a successor. A fresh checkout does not renew an expired hold.

Keep untracked output in the assigned checkout's ignored build folder or the
campaign output folder named in the assignment; never create folders outside
the campaign folder. Run containers that write into the checkout as the
invoking user, using the repository's wrapper when it has one. Report any
root-owned files they leave.
