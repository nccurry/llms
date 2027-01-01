# 5. Rewrite Current Work

Preserve the document's readable structure when updating it. Put new results
in their owning evidence section, retain prior facts and limits, and split
growing explanations into descriptive subsections. Follow the shared
[writing guidance](../../plc-planning/references/writing.md); keep generic
workflow instructions in skills rather than copying them into packets.


If the plan is an active packet in an older shape, convert it first with
`plc-planning`'s [old-packet conversion](../../plc-planning/references/old-packet-migration.md),
then update it. Don't add a second status block beside the old one.

Rewrite the plan's Current Work block in place with the keys of `plc-planning`'s
[shared template](../../plc-planning/references/shared-format.md), in its order:
Status, Owner, "Last updated" (today, the branch, and its commit), then the
other keys and where the work lives (after tidying). Keep Owner, Depends on,
Priority, and any `Replaces:` or `Superseded by:` line unless the evidence or
the user changes them. Replace the old content; history goes to the Log. When
Status changes between Planned and In progress, follow `plc-planning`'s
[lifecycle folders](../../plc-planning/references/shared-format.md#lifecycle-folders) rule. Never
set Status to Complete or move the packet to `completed/`; finishing is
`plc-wrapup`'s job. When the work looks finished, say so and offer it.

Keep any `## Code repositories` section and its URL bullets unchanged when
rewriting Current Work; it stays outside that block and before Log. When work
spans repositories or the plan is stored separately, add known code repository
URLs if the section is missing. Do not guess URLs or use board aliases.

Preserve the selected scope and delivery goals in Current Work. Record the
delivered revision and link to the checks and review evidence that apply to
it. State what is waiting on CI, review, merge, or another named check, and the
next action within the user's authorization. Carry forward the recorded model
and effort when they matter for resuming a named preset.

Grow the plan first, following `plc-planning`'s
[Growing a packet](../../plc-planning/references/packet-files.md#growing-a-packet) rule: when a
trigger in its [Adding files](../../plc-planning/references/packet-files.md#adding-files) rule
holds for a file the plan lacks, including for what this update records as
approved, such as a requirement for a new CLI flag, add that file now,
turning a one-file plan into a folder. Don't leave that information in a
Log line or a README section instead.

Then, in the plan's README:

- Update the affected rows of the `## Phases` table under `plc-planning`'s
  [Phases rules](../../plc-planning/references/shared-format.md#phases). Each changed note names the
  merge request or commit. Mark a phase Verified or Live only with its
  evidence in the note; otherwise give it the word `plc-planning`'s
  [Words](../../plc-planning/references/shared-format.md#words) rules give.
- Update the `## Merge requests` table, if the plan has one, as
  `plc-planning`'s [Merge requests](../../plc-planning/references/shared-format.md#merge-requests)
  rule says. Change only the plan, never the host.
- Add one dated line to `## Log` for each state change, decision, or
  surprise since the last update. A gap (see below) that nobody had named
  before this update counts as a surprise. A line about a merge names its
  merge request or commit. Don't change older Log lines.
- Compare each requirement ID, in `## Done when` or SRD.md, and each planned
  task with what shipped. A gap is a requirement or planned task that the
  shipped code does not meet, although its phase's work has merged, or the
  plan, a report or the user calls it done. Work that the plan, a commit
  message or the user already said is still to be built is not a gap while
  its phase stays In progress: the phase note names it. Record each gap in
  one of two ways:
  - as a new phase row, Planned, or Deferred only with the user's approval.
    Write `moved to P<n>` in the old phase's note, and choose the old
    phase's word from the parts it still holds;
  - or as an `Open question:` line naming what it blocks and whom it waits
    on. The gap then stays a part of its phase.

  Never mark a requirement met without its evidence.
- Record each decision the user approved in this conversation as a dated
  `Decision:` Log line, following `plc-planning`'s
  [open questions](../../plc-planning/references/shared-format.md#open-questions) rule. When it
  adds a requirement, add the requirement where the plan now keeps them,
  with the next ID and a check, as the
  [requirements rules](../../plc-planning/references/shared-format.md#requirements-and-checks)
  say. Record an unapproved one as an `Open question:` line; it adds no
  requirement and no file. Remove blockers the evidence has cleared.
- When an approved decision affects other active plans, link their affected
  checks or next steps to the owning decision where edits are in scope.
  Flag any remaining conflict or out-of-scope update in the handoff. Keep
  historical evidence tied to the revision it describes.

Don't reword existing requirement or design text: when code and a
requirement disagree, add an open question. Moving a requirement into
SRD.md with its ID, text and check unchanged is not a change. Don't mark
the plan Complete while a requirement lacks its evidence.

Then run `python3 <skills-dir>/plc-planning/scripts/format_check.py --packet <packet> --strict`
and fix what it reports in the parts you changed. When a finding needs the
user's decision, such as a status that disagrees with the evidence, ask
instead of guessing.

**Which copy, and where to commit:**

- Update the copy where the work continues: the integration or work branch
  the plan travels with, or `main` when there is none. If the newest copy is
  only on `origin`, don't edit an older local copy; say to pull.
- Skip a copy that has uncommitted changes you didn't make, or where another
  agent is working. Report what you would have changed. An uncommitted diff
  that touches only the Current Work block is usually an earlier checkpoint's
  edit waiting for delivery: rewrite it in place within existing authorization.
- A checkpoint edits only plan files; it does not commit unrelated source.
  Keep related records together for the next authorized delivery with the
  work. If a standalone checkpoint commit is requested or required, batch
  this checkpoint's plan files as `docs(plan): update <plan> status`, after
  `git diff --check`. Do not create one commit per status or validation result.
- On the default branch, commit only when the repo's `AGENTS.md` or the plan
  says plan updates go straight there, or the user authorized it. Otherwise
  leave the edit uncommitted and report where its next delivery belongs.
- A plan in another repo is delivered there, following that repo's rules;
  combine related records for the checkpoint rather than each product MR.
  Push it only when that repo's instructions or the user authorize it.
- Ad-hoc work with no plan: update the session's task list instead.
