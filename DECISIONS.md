# DECISIONS

Lightweight decision log (ADR style). Add an entry when you choose a library, pattern, schema, or approach that someone could reasonably question later. Newest at the bottom. Do not rewrite old entries: supersede them with a new one.

A decision may never contradict the locked `PROJECT_BRIEF.md`. If it needs to, raise a change request in `BRIEF_CHANGES.md` instead.

## Template

```
### D-NNN: short title
- Date: YYYY-MM-DD
- Status: Proposed | Accepted | Superseded by D-NNN
- Decided by: agent or human name
- Context: what forced a choice
- Decision: what we chose
- Why: the reasons
- Alternatives rejected: and why
- Consequences: what gets easier, what gets harder, what to revisit
```

## Log

### D-001: Use the agent framework docs for session continuity
- Date: <!-- FILL -->
- Status: Accepted
- Decided by: James Camarota
- Context: AI agents lose context between sessions.
- Decision: Keep state in repo docs (HANDOFF, LEDGER, BOARD, CHECKLIST, PLAN) and a locked PROJECT_BRIEF.
- Why: Docs in git survive any tool or session. Locking the brief prevents drift.
- Alternatives rejected: relying on chat history or tool memory.
- Consequences: every session must update the docs. CI enforces it.

### D-002 • Preserve editable 3D, picture and sound separately
- Date: 2026-12-15
- Status: Accepted
- Context: The owner expects to revise the film after the first public version.
- Decision: Store native Cycles scenes and code in the project. Keep a picture master, portable playback copies and two additive stems. Package large deliverables on the release.
- Why: Each shot can be relit or retimed independently. Dropping both stems into an edit at zero recovers the mix.
- Alternatives rejected: A single flattened video would make further lighting and music changes expensive.
- Consequences: Check frame ranges, audio length, packed assets and hashes before handoff.

### D-003 • Separate the screening music and the public master
- Date: 2026-12-16
- Status: Accepted
- Context: The owner supplied a track for a private audition of the edit.
- Decision: Keep a clean public score and mechanical stem. Provide a conform tool that accepts a locally supplied music file.
- Why: Future editors can rebuild picture and sound using only project assets. The source recording and the listening copy stay private.

### D-004 • Preserve the short assembly and repair the camera continuity
- Date: 2026-12-16
- Status: Accepted
- Context: The owner requested fewer apparent cuts after seeing the 22.08-second assembly.
- Decision: Keep the original render and an independent edit timeline. Check source frame intervals separately from the apparent velocity at each transition.
- Why: The short assembly has 1,104 consecutive frames. The discontinuity comes from changes in viewpoint and subject scale.

### D-005 • Match the marks and follow the folded temple
- Date: 2026-12-16
- Status: Accepted
- Context: The outside face and inside of the processor are physically different surfaces. The speaker sits on an arm that starts folded in the next view.
- Decision: Align both marks in projection and dissolve the lighting for 24 frames. Track the speaker around its hinge before pulling back to see the rim. Start with the whole frame in flight and make space for the finishes.
- Why: The viewer can follow one detail through the changes of scale. Five new camera moves add 26 beats at 125 BPM. The prior negative stays intact.

### D-006 • Replace the two-logo dissolve from D-005
- Date: 2026-12-16
- Status: Accepted
- Context: The owner could see two sets of details during the matched logo transition.
- Decision: Test a physical occlusion at the polished inlay before printing the new chip view. Preserve the music and the rest of the approved movement.
- Why: A single surface should be visible at a time, even when stepping through the sequence frame by frame.
