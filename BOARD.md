# BOARD

Kanban board. The work queue for every agent.

**Card format (one line each)**

`- T-NNN | P0-P3 | owner | CHECKLIST ref | title (milestone)`

- **ID:** `T-NNN`, never reused.
- **Priority:** P0 drop everything, P1 must have for the milestone, P2 should have, P3 nice to have.
- **Owner:** agent or person name, or `unassigned`.
- **CHECKLIST ref:** the task checklist in `CHECKLIST.md` (for example `CHECKLIST.md#t-001`) or item IDs (`C-001..C-004`).
- **Milestone:** the `PLAN.md` milestone it belongs to (`M1`).

**Rules**
1. Take the **top card in Next**. Move it to In Progress and set yourself as owner before you start.
2. Never work on something that is not on the board. Add a card (and a checklist item) first.
3. Every card must trace to a milestone in `PLAN.md`. If it cannot, it is scope creep: park it in Backlog and tell the user.
4. Blocked cards get a reason and what unblocks them on an indented line below. If the blocker is a question for James in `CHAT.md`, include the message id.
5. Done cards get the commit or PR reference. Do not move a card to Done until the definition of done in `CHECKLIST.md` is met.
6. Keep Next ordered by priority, then by dependency. Limit Next to about 5 cards and In Progress to one per agent.
7. Never delete cards. Done cards stay, so the history survives. Archive to `LEDGER.md` if the list gets long.

## Backlog

## Next

## In Progress

- T-004 | P1 | Codex | CHECKLIST.md#t-004 | Publish, verify and hand off the project (M2)

## Blocked

- T-003 | P1 | Codex | CHECKLIST.md#t-003 | Verify 6K film, smaller copies and Blender scenes (M1)
  - The local masters and the two editing timelines passed. The last check needs GitHub’s SHA-256 values for the remaining upload parts. The release stays in draft until all match.

## Done

- T-005 | P1 | Codex | CHECKLIST.md#t-005 | Give the camera a continuous path through the hardware and finish a longer music edit (M1) | b1f8105, 2026-12-16

- T-002 | P1 | Codex | CHECKLIST.md#t-002 | Build the continuous snap and floating orbit, package editable film and sound under CR-001 (M1) | cdee857, 2026-12-16
- T-001 | P1 | Codex | CHECKLIST.md#t-001 | Document the approved concept and the production folder (M0) | 3c971a6, 2026-12-15
