# BRIEF CHANGES

The only way to change a LOCKED `PROJECT_BRIEF.md`.

## Process
1. Agent (or human) adds a Change Request below using the template. Status starts as `PROPOSED`.
2. Agent stops work that depends on the change and tells the user.
3. **Only the human approves.** The human sets Status to `APPROVED` or `REJECTED` and fills in "Decided by" and the date. An agent must never mark its own request approved.
4. After approval: edit `PROJECT_BRIEF.md`, bump `Version`, add a row to its version history, and open a PR with the label `brief-change-approved`. CI fails brief edits without that label.
5. Add a LEDGER entry. Update `PLAN.md` and `BOARD.md` to match.

Never delete or rewrite old requests.

## Template

```
### CR-NNN: short title
- Status: PROPOSED | APPROVED | REJECTED
- Requested by: name, date
- Brief version affected: N
- Section(s): which part of the brief
- Current text: quote it
- Proposed text: exact replacement
- Why: the problem this solves
- Impact: plan, board, code, and cost effects
- Conflicts checked: does the change contradict anything else in the brief? (yes/no, details)
- Decided by: name, date (human only)
- Resulting version: N+1 (when applied)
```

## Requests

### CR-001 • Keep the final reveal airborne
- Status: APPROVED
- Requested by: James, 2026-12-15
- Brief version affected: 1
- Sections: Scope 2 and 3. Owner-directed amendment to the original dry landing.
- Current text: “Fan five finishes apart, return to one frosted pair, land on a dry studio surface, square up to camera and finish with the name.”
- Proposed text: “Seat the optical stack in the camera opening in a continuous view, with a slight recoil. Simplify the camera path to the five-color fan and deepen the red. Return to one floating pair, orbit to a head-on view and finish with the name. No floor contact.”
- Why: The owner saw an abrupt cut to the camera, extra changes of direction and an unwanted landing.
- Impact: Rebuild the seating rig, approach to the color fan and final orbit. Revise the sound cues and motion tests. Retain the frosted component design and production quality.
- Conflicts checked: Replaces only the prior landing direction. The title, through-lens detail, original sound and five-finish scope stay in effect.
- Decided by: James, 2026-12-15, direct instruction after picture review. “For the movement don't have them sit on something. Just have the camera move around. They're just floating in midair”
- Resulting version: 2
