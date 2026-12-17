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

### D-007 • Move around the actual frame
- Date: 2026-12-16
- Status: Accepted
- Context: The owner wants a continuous product view and rejected the inlay-to-insignia device itself.
- Decision: A single camera travels over the physical control on the top of the temple and into the space between the arms. Keep the exterior mark off the optical axis as the camera rises. Keep the rest of the film at its established timecodes.
- Why: The long edge, button, hinge and flex traces establish which side the viewer is seeing. The inside hardware is visible as part of the same frame. This supersedes D-006.

### D-008 • Track the driver
- Status: Accepted
- Context: The owner still perceived a cut at the speaker after D-007.
- Decision: Extend the single camera in 03_Tracking from frame 576 to frame 935. Guide the eye down the flex cable and keep the driver in place as the hinge turns. Change the lights in the 3D set. Shorten the shutter to 0.18944 of a frame and stop down for the details.
- Why: The old pan crossed almost the whole module before the viewer could read it. The old transition also combined views of the hinge at different angles. One camera can now show both details in the same shot.

### D-009 • Finish the word with the product
- Status: Accepted
- Context: The owner asked for a stronger ending after the five finishes.
- Decision: Let the last part of the fan complete the orbit into the front view. Keep the rest of the camera move axial. Pull back to reveal an L and a K built in the same scene. The rims form the two O shapes. End on the product name.
- Why: LOOK picks up the invitation in the first frame. The actual shape of the glasses carries the thought. A final sound cue separates the hero from the signature at frame 1632.

### D-010 • Preserve the approved motion
- Status: Accepted
- Context: The owner approved the LOOK review for full-quality rendering.
- Decision: Preserve every timing cue and the geometry of the two letters. Repair the fine seam revealed in the macro control by rebuilding its beveled end loops with a single apex at each end. Keep the original model tables for the first assembly.
- Why: At 6K the original cap had almost coincident vertices. At the overhead angle they produced a dark, two-pixel center line. The replacement shares the perimeter between the metal face and its rounded wall.

### D-011 • Preserve the editing master during delivery
- Status: Accepted
- Context: Each ProRes master exceeds the size limit for a single release asset.
- Decision: Store consecutive byte ranges and SHA-256 checksums for each range and the complete movie. Provide a standard-library Python tool that verifies each part before it publishes the movie to a new file.
- Why: A second video encoding would change the image. The original file can be recovered exactly on any editing workstation with enough free space.

### D-012 • Bound the image sequence to the shot
- Status: Accepted
- Context: At the end of the LOOK move, FFmpeg probed an unbuilt hold frame beyond the 85 requested pictures. An older file later in the directory made the directory look like a longer sequence.
- Decision: Build the 47 hold frames before printing the last two sections. For future edits, give each encode a temporary directory containing hard links only to the requested PNGs. Remove the links on success or failure. Keep the original files untouched. Give timeline reports a unique name so a case-insensitive volume can also retain the ProRes report.
- Why: The renderer can now finish a single section in isolation. Each output frame has a defined source and the closing beat remains on frame 1632.

### D-013 • Check the edit on a second machine
- Status: Accepted
- Context: Opening the edit on a Mac confirmed that the soundtrack resolved. Blender's missing-file check also found two extra absolute paths in the sound strips left by the Linux importer.
- Decision: Resolve both audio data blocks and strip paths relative to the saved project. Check Blender's full list of external references and reopen the result after moving it.
- Why: Editors should be able to move an entire folder and play the movie with both audio stems without relinking media.
