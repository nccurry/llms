# PLC-1 Unlock and equip combat actions

Give units a way to learn new combat actions and use a limited chip pool to
choose between equipping more actions and improving one.

## Current Work

- Status: Planned
- Owner: @designer
- Last updated: 2026-12-05
- Next action: Write combat progression and loadout tests.
- Blocker: None
- Depends on: None
- Current state: The team agreed on the behavior and implementation has yet to start.
- Resume check: Compare the requirements and their checks with the planning discussion.

Where the work lives:

| Checkout | Branch | Owner | State |
| --- | --- | --- | --- |
| None | | | |

## Phases

| Phase | Name | Owner | State |
| --- | --- | --- | --- |
| P1 | Combat progression and loadout choices | @designer | Planned |

## Done when

- REQ-001: Units start with Move. Check: create a fresh unit and confirm Move is available in combat.
- REQ-002: Guard and Shot unlock as the unit uses Move in combat. Check: use Move in combat and confirm both actions become available.
- REQ-003: Equipping an unlocked action costs one ability chip. Check: equip an unlocked action with one chip, confirm the chip is spent, and verify that equipping fails when no chip remains.
- REQ-004: Specializing an equipped action costs one chip from the same pool used to equip actions. Check: start with one chip and verify that either choice spends it and prevents the other. Run the test in both orders.

## Log

- 2026-12-05 Created.
