# LEDGER

Append-only session log. This is the project's memory.

**Rules**
- Add a new entry at the **bottom** at the end of every session. Newest last.
- Never edit, reorder, or delete an old entry. If an old entry was wrong, add a new entry that corrects it and references the old one by number.
- One entry per session. Be specific: file paths, command names, error messages. No vague summaries.
- Never put secrets or real personal data here.

## Entry template (copy this, do not edit this block)

```
### Entry NNN
- Date: YYYY-MM-DD HH:MM TZ
- Agent: tool and name (for example "Claude Code", "Cursor agent", "Codex")
- Goal: one line, plus board card IDs
- What changed:
  - path/to/file: what and why
- Decisions (and why):
  - decision, reason, alternatives rejected (also add to DECISIONS.md if lasting)
- Problems:
  - what went wrong, what you tried, current state (or "none")
- Brief conflicts or change requests: none, or reference to BRIEF_CHANGES.md item
- Next step: the single most useful thing the next session should do
```

## Entries

### Entry 001
- Date: <!-- FILL -->
- Agent: <!-- FILL -->
- Goal: Bootstrap agent framework
- What changed:
  - Framework docs added (AGENTS.md, HANDOFF.md, LEDGER.md, CHECKLIST.md, RULES.md, BOARD.md, PLAN.md, PROJECT_BRIEF.md, DECISIONS.md, BRIEF_CHANGES.md, CHAT.md).
- Decisions (and why):
  - none yet
- Problems:
  - none
- Brief conflicts or change requests: none
- Next step: run the first-run bootstrap in AGENTS.md and lock the brief with the user.

### Entry 002
- Date: 2026-12-15
- Agent: Codex
- Goal: Set up the public Apple Glass project under the approved version 1 scope.
- What changed: Resolved the framework sample, recorded creative decisions, locked the project brief on explicit approval and seeded film milestones, cards and handoff.
- Decisions (and why): Isolate the production in Apple-Glass and keep large deliverables on the release so a source checkout is usable.
- Problems: The starting checkout contained templates only. The production in progress is being imported from its working directory.
- Brief conflicts or change requests: Resolved in the version 1 conflict check. Future direction follows BRIEF_CHANGES.
- Next step: Transfer the portable production sources and verify the inboard hardware, shot motion and audio.

### Entry 003
- Date: 2026-12-15
- Agent: Codex
- Goal: Apply the owner’s picture notes after the first lock.
- What changed: Recorded the directed revision as CR-001 and kept the original scope accessible at 3c971a6. Updated the shot plan and T-002.
- Decisions (and why): The reveal will remain airborne. The imager and socket need to share the same three-dimensional space through the snap.
- Problems: The first preview cut from the optical stack to an already assembled front.
- Brief conflicts or change requests: CR-001 from the owner replaces the landing direction.
- Next step: Check the actual transition through contact, then the airborne orbit.

### Entry 004
- Date: 2026-12-16
- Agent: Codex
- Goal: Preserve the complete editable Cycles assembly and soundtrack with the transfer receipts.
- What changed: Imported Apple-Glass geometry tables, 11 animated scenes, lights, procedural rigs, original audio stems, small film, rendering and validation scripts. Added the shot table, review statistics and stills.
- Decisions (and why): D-003 and D-004 separate private listening media and preserve the short edit. The new timing will be reversible.
- Problems: The speaker-to-hinge change was too abrupt. Frame timing was intact. Source and exports matched the transferred SHA-256 values.
- Checks: 27 passed with python -m pytest -q src in Apple-Glass. Ruff check and format check passed. The 11 scenes opened in Blender, and FFmpeg decoded all four masters.
- Brief conflicts or change requests: The owner requested a longer edit within version 2.
- Next step: T-005, then recheck the exports and publish the handoff.

### Entry 005
- Date: 2026-12-16
- Agent: Codex
- Goal: Keep the original product and repair the changes in viewpoint within the approved timeline.
- What changed: The new edit lasts 34.56 seconds. Seven supplementary Cycles setups cover the floating entrance, isolated sapphire, reflective mark, die, speaker, longer lineup and the transmission at the end. The public score and tactile cues follow a 125 BPM clock.
- Decisions (and why): D-005 and D-006. A cut inside the metal replaces the initial logo dissolve. The grip of the folded speaker stays in the same position while the camera moves around it.
- Problems: A small color shift appeared when the transparent frames merged. Rebuilding the scene data for overlapping models and carrying the colored glass through the orbit fixed the transient in the proof.
- Checks: 45 pytest checks, Ruff and formatting passed. The 1152 × 648 review decoded and had 1,728 consecutive timestamps exactly 20 ms apart. The revised logo clip was checked separately with sound. The master is still rendering.
- Brief conflicts or change requests: The owner requested a change at the logo within the current brief. No brief edit.
- Next step: Verify the master conform, read back the Blender camera files and inspect the exports on T-003.

### Entry 006
- Date: 2026-12-16
- Agent: Codex
- Goal: Address the owner's speaker, focus and final-shot notes during T-003.
- What changed: Frames 576–935 are a single 3D take. The metal control leads into the flex cable. The speaker stays in view as the camera backs away. The square-on closing shot reveals LOOK with two physical letterforms. The public score and foley mark the new beats.
- Decisions (and why): D-007, D-008 and D-009. Preserve physical continuity at the speaker and give the front view a reason to hold.
- Problems: The previous proof still included the folded speaker transition. The new camera tracks the actual hinge transform. A separate light flag removes the gold reflection from the final camera glass.
- Checks: The local source passed 51 tests, Ruff and formatting. The motion proof decoded all 1,728 pictures. The 480-frame speaker inspection had no isolated jumps. The last wordmark begins at 32.64 seconds.
- Brief conflicts or change requests: The turn into the front view now completes as the colors converge. The requested ending preserves the product name and locked format.
- Next step: Complete the 6K master and verify all five new scenes, the timing assembly and the publication assets.

### Entry 007
- Date: 2026-12-16
- Agent: Codex
- Goal: Print the approved camera move and ending at native 6K, preserve the moving type, and verify the transfer on T-003.
- What changed: The control now has continuous beveled ends. The first three scene files are ready. The split ProRes tool verifies both the parts and the resulting movie. The existing machine-independent model data remains intact.
- Decisions (and why): D-010 protects the approved performance. D-011 preserves the entire editing master through transfer.
- Problems: A narrow dark line appeared in the overhead button shot. The corrected render resolves the two-pixel seam. The independent 6K readback of the title masks found at least 259 pixels of clearance from the frame edge throughout the three moving titles.
- Checks: `python -m pytest -q src` passed 65 tests locally and on the render host. `ruff check src`, `ruff format --check src` and Python compilation passed. Blender 4.5.17 read back the descent, optical elements and five finishes at full resolution. The short master matched all five individual SHA-256 values and its whole-file checksum. A test transfer of the 176-picture ProRes optics section matched byte for byte.
- Brief conflicts or change requests: The owner approved the edit and asked for a clean, high-resolution render. No change to the locked brief.
- Next step: Verify the remaining tracking and front-facing shots, all deliveries and both edit timelines. Public exports carry the original score.

### Entry 008
- Date: 2026-12-16
- Agent: Codex
- Goal: Verify the approved 34.56-second film at delivery size and make the edit portable across workstations.
- What changed: T-003 reached the 6K print at 0a42f3b. All 1,728 frames are present at 20 ms intervals. The edit includes 934 new 6K Cycles exposures and 644 unchanged ProRes pictures copied byte for byte. The remaining frames cover titles, the clean plate and the LOOK hold. Both timelines have 12 picture sections, 14 cues and two WAV tracks.
- Decisions (and why): D-012 isolates the frame range given to each encoder. D-013 makes the media references relative when the strips are created. The two edits now move with their media between workstations.
- Problems: FFmpeg probed past the final image of a section before the hold was ready. The isolated frame test and a real five-frame encode passed after the fix. Blender reported two secondary sound paths when the original edits moved to a Mac. Rebuilding both projects and reopening each from a different directory returned no missing files. The default standalone Blender mixdown adds a final audio buffer. The included mixes contain exactly 1,658,880 stereo samples. The timing guide shows how to trim a future mixdown.
- Checks: Python compilation, Ruff lint and format checks and all 69 pytest cases passed from a new extraction of the source archive. Pyright passed on the delivery and reassembly modules and their tests. All 169 archived files matched their Git objects. Blender 4.5.17 reopened all 16 Cycles scenes and both timelines after installing the XQ movie. Title, speaker and LOOK frames decoded in the editor. Both sets of stems summed within one 24-bit code of the mix. FFmpeg decoded all four releases of each cut. The long print passed 57 reference comparisons across 19 positions plus luma checks against all seven 16-bit stills. See Apple-Glass/extended/review/quality.json.
- Brief conflicts or change requests: None. The final timing and typography remain as approved. The render instance was stopped after download and verification.
- Next step: T-003 awaits GitHub's remaining file digests. Prepare the independent T-004 handoff now. Publish only after checking all release bytes.
