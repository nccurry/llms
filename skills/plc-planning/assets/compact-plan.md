<!-- Compact plan: the shared PLC template as a single file. Save it as
`plc-<slug>.md` in a lifecycle folder such as `planned/`. When one of the
triggers in plc-planning's "Adding files" rule holds, the plan becomes a
`<slug>/` folder with this file as its `README.md`, as its "Growing a
packet" rule says. Delete this note. -->

# <ID> <Feature name>

<One or two sentences: what this delivers and why. Plan lists and status
boards show this.>

## Current Work

- Status: Planned
- Owner: @<handle>, or a team name with its people's handles
- Last updated: <YYYY-MM-DD>, `<branch>` at `<short commit>`
- Next action: <one concrete step, or None>
- Blocker: <what is needed and who owns it, or None>
- Depends on: <packet IDs or folder names, comma-separated, or None>
- Current state: <one or two lines: what is done, merged, verified or waiting>
- Resume check: <the first command to run and its expected result>

<!-- Remove this guidance after filling in the plan.
If final checks can run, keep Status as In progress and name the check in
Next action, for example `Run final validation`. Keep the phase Merged
until its checks pass on the merged code, then record Verified with evidence.
If a check has to wait after merge, name it in the phase's State cell, for
example `Merged — !12 @ abc1234, final validation waits for the test rig`.
When the phase-state rules make a phase Blocked, record why in its State
cell, for example `Blocked — @alex needs to provide the API fixture`. If
only part of the phase is blocked, name that part and keep the phase state
determined by those rules.
If other useful work can proceed, use Planned or In progress based on whether
work has started. If no useful work can proceed, set Status to Blocked and
record what will unblock the packet and who is responsible in Blocker.
When work can resume, set Blocker to None, update Next action, and restore
Planned or In progress based on whether work has started.
-->

<!-- Optional tags, only when requested or useful in the repository's vocabulary:
- Tags: release: 1.0.0; kind: feature
Omit the line when unused. -->

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | <name> | @<handle> | Planned |

<!-- Optional phase tags: replace the table above only when used.
| Phase | Name | Owner | State | Tags |
| --- | --- | --- | --- | --- |
| P1 | Read metadata | @alex | Planned | area: reader |
Blank cells inherit PLC defaults. Omit the column when unused. -->

## Done when

<!-- When the plan has SRD.md, this section holds only the line
`The requirements and their checks are in [SRD.md](SRD.md).` Delete this note. -->
- REQ-001: <observable behavior>. Check: `<command or test>` → <expected result>

## Open questions

- Open question: <question> (blocks <phase or requirement IDs>; waits on @<handle>)

## Merge requests

<!-- A new plan has no merge requests yet: delete this section, and add it
when the first one opens. It is optional: one row per merge request or pull
request for a phase, closed and replaced ones included; a phase may have
several. Use `!12` or `#34` for requests in the plan’s repository. For a
request in another repository, put its full URL in the table and use a
label such as `service!12` in the phase note. State is `Open`,
`Merged @ <commit>` or `Closed — <reason>`. A Note may say `stacked on !11`.
Delete this note. -->
| Phase | Merge request | State | Note |
| --- | --- | --- | --- |
| P1 | !<number> | Open | |

<!-- Put any extra sections here, after the remaining shared sections above
and before Log. In particular, keep Open questions before design notes.
Delete this note. -->

<!-- Optional when work spans code repositories or this plan is stored separately.
Use known repository-root URLs, one bare HTTP(S) URL per bullet. Do not use a
board alias. Copy the heading and list out of this comment and replace the
invented URL with the real repository URL. Omit the section when it does not apply.
## Code repositories

- https://git.example.test/example/harbor-api
-->

## Log

- <YYYY-MM-DD> Created.
