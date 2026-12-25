# Setup tooling hardening

Keep the generated setup preview stable while moving tool definitions into a
manifest.

## Current Work

- Status: In progress
- Owner: @fixture-owner
- Last updated: 2026-11-06, `main` at `a3167b2` (P5 merge)
- Selected work: P5. Verify the merged manifest change and finish setup on this machine.
- Next action: Run the post-P5 REQ-020 preview comparison from `main`, then reconfigure and run Doctor.
- Blocker: None
- Depends on: None
- Current state: P4 verified. P5 merged. The post-P5 comparison and final setup checks are pending.
- Resume check: The P4 comparison matched the saved pre-P4 preview.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P4 | Split the setup path | @fixture-owner | Verified — the P4 comparison matched the saved pre-P4 preview |
| P5 | Move tool definitions to the manifest | @fixture-owner | Merged — post-P5 comparison and final setup checks pending |

## Done when

- REQ-020: The preview stays stable after the manifest change. Check: compare the preview generated from `main` after P5 with the saved pre-P4 preview.

## Log

- 2026-11-06 Verified the P4 preview against the pre-P4 capture.
- 2026-11-06 Merged P5 and left its preview comparison for the next session.
