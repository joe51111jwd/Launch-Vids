# CHECKLIST

Tick boxes as you finish each item, in the same commit as the work. Do not tick what you did not verify.

**Rules for this file**
- Add task-specific checklists under "Task checklists" for every board card. Give each item an ID (for example `C-012`) so board cards can link to it.
- Never claim a task or the project is done with unticked boxes unless each one has a written reason next to it (for example `- [ ] N/A: no database in this project`).
- If an item is not applicable, say why. Do not silently delete items.

## 0. Session cadence
Do these every session, not once.

**Session start (before any coding)**
- [x] Read `CHAT.md`. Review the Open threads index.
- [x] Answer or acknowledge every open message to you or to `@all` (append a reply with `re: M-NNNN`).
- [ ] If a question for James blocks work, put or update a card on `BOARD.md` in Blocked, with the message id. N/A for this session. All production questions have been resolved.

**Between tasks (after finishing a BOARD card, before picking the next)**
- [x] Re-read `CHAT.md` for new messages.
- [x] Answer or acknowledge anything new to you or `@all`.
- [x] Update the Open threads index if status changed.

**Before opening a PR**
- [ ] Re-read `CHAT.md` and answer or acknowledge open messages to you or `@all`.

**End of session**
- [ ] Re-read `CHAT.md`. Answer remaining open messages to you or `@all`.
- [ ] Update the Open threads index.
- [ ] Archive resolved threads if `CHAT.md` is over about 300 lines (`docs/chat-archive/YYYY-MM.md`). N/A. The file is 78 lines.
- [x] Point to open threads in `HANDOFF.md`.

**Conversation log (every session where James talked to you)**
- [x] Session start: read the top of `CONVERSATIONS.md` and the 3 most recent entries.
- [x] Create your entry from `docs/conversations/TEMPLATE.md` once James gives the first real instruction, and add its line to the top of `CONVERSATIONS.md`.
- [x] As he states decisions, corrections, or points at links, files, people, or products, add them with his wording quoted. Do not wait for the end.
- [ ] Before opening or updating a PR: entry is current and linked to the PR.
- [x] End of session: entry is finished (what he asked, what he referred to, decisions, what was done, open questions, glossary). No secrets (use `[REDACTED: what]`).
- [x] `HANDOFF.md` lists the entry under "Recent conversations".

## 1. Project setup

- [x] Lock the project brief after explicit approval and document the scope in PLAN and BOARD.
- [x] Work on a review branch. No local environment, access material, caches or logs enter the film folder.
- [x] Record environment names and production commands in HANDOFF.
- [x] Use Blender 4.5.17, Python 3.12, Ruff, pytest and FFmpeg. The render requires NVIDIA OptiX.
- [ ] Confirm CI when the PR exists. Repository protection, labels and licensing changes are outside this film import.

## 2. Per-task loop
Copy this under "Task checklists" for each board card, or follow it in your head and tick the card's items.

- [x] **Understand:** card is in In Progress, traces to a milestone and the brief, acceptance criteria are clear. Ask if not.
- [x] **Plan:** write the steps and files you will touch (in the card's checklist or the PR description). Check for existing code to reuse.
- [x] **Branch:** work on a branch, not `main`.
- [x] **Implement:** smallest change that meets the criteria. Match existing style. No unrelated edits.
- [x] **Test:** add or update tests (bug fix means a test that failed first). Run tests, lint, type check. Keep the output.
- [x] **Review your diff:** read `git diff` as a reviewer. Remove debug code, stray files, secrets.
- [x] **Docs:** update README, `.env.example`, `HANDOFF.md`, `DECISIONS.md` where affected.
- [x] **Chat:** re-read `CHAT.md` before you pick the next card or open a PR. Answer messages to you or `@all`.
- [x] **Conversation log:** add anything new James said or referred to since the last update to your entry in `docs/conversations/`.
- [x] **Board:** move the card, add follow-up cards.
- [x] **Ledger:** append the entry.
- [ ] **Commit and PR** with a clear message and the PR template filled in.

## 3. Definition of done
Before you say "done", "finished", or "complete", all of these are true:

- [ ] Every acceptance criterion on the card is met, and you checked each one
- [x] The work matches `PROJECT_BRIEF.md` (no conflicts, no scope creep)
- [x] Tests pass, lint passes, build passes. Evidence (command and output summary) is in the PR or LEDGER
- [x] New behavior has tests, including at least one failure or edge case
- [x] You ran it for real (not only unit tests) where that is possible, and saw it work
- [x] No placeholder, mock, or fake data is presented as real
- [x] No secrets, debug logs, commented-out code, or stray TODOs without a card
- [x] Docs match the code: README, `.env.example`, `HANDOFF.md`
- [x] `BOARD.md` and this checklist are up to date
- [ ] `CHAT.md` checked; open messages to you or `@all` answered or acknowledged; Open threads index current
- [x] Conversation entry written or updated in `docs/conversations/` and indexed in `CONVERSATIONS.md` (or N/A: James did not talk to you this session)
- [x] `LEDGER.md` entry appended, `HANDOFF.md` rewritten (including open chat threads)
- [ ] All boxes above are ticked, or each unticked one has a written reason

## 4. Pre-merge and release
- [ ] CI is green, including `agent-docs-check`
- [ ] `CHAT.md` checked and messages to you or `@all` answered or acknowledged
- [ ] Conversation entry is current and linked from the PR
- [ ] PR description says what, why, how it was tested, and links the board card
- [ ] No unresolved review comments
- [ ] Brief unchanged, or the change was approved (label `brief-change-approved`)
- [x] Migrations reviewed and reversible, or rollback plan written
- [x] New env vars set in every environment, names added to `.env.example` and `HANDOFF.md`
- [ ] Version bumped and changelog updated, if the project has them. N/A. The project uses a release tag and LEDGER entries.
- [x] Deployed to staging or preview and smoke tested
- [ ] Production deploy done, smoke tested, monitoring checked
- [ ] Milestone exit criteria in `PLAN.md` checked off
- [x] Rollback steps known and written in `HANDOFF.md`

## 5. Task checklists

### T-001

- [x] Check references, scope, editability, publication approval and conflicts.
- [x] Lock version 1 on the owner's instruction, seed cards and document the handoff.

### T-002

- [x] Verify the CR-001 changes to the insertion, transition, red finish, airborne orbit and tactile cues.
- [x] Include portable geometry, shader and animation sources plus title assets.
- [x] Include the music, effects, full mix and reproducible build steps.
- [x] Test dimensions, hardware depth, motion paths, timing and audio. Check the photographic result.

### T-005

- [x] Inspect the 22.08-second cut without sound and locate visual discontinuities.
- [x] Create and review the extended edit and sound cues.
- [x] Record any remaining limits of the revision.

### T-003

- [x] Check the 1,104-frame assembly and 11 original Cycles scenes.
- [x] Apply D-007 to the temple pass. Check that it uses a single product and one camera path over the top edge.
- [x] Inspect the speaker track in motion and confirm that the driver stays registered in one exposure as the hinge turns.
- [x] Review the square-on finish and its two beats at 30.72 and 32.64 seconds.
- [x] Check the control at 100% and repair the two-pixel cap seam in `src/button.py`. Verify the 6K type and apex geometry.
- [x] Test `src/reassemble.py` against SHA-256 records for both ProRes downloads. Check for missing and corrupt segments and preserve any existing master.
- [x] Inspect the 1,728-frame master, 934 new Cycles exposures, five new scenes and all edit points.
- [x] Open an editable timing assembly with the film on one track and original music and sound design on separate tracks. Verify its relative links and cue markers.
- [x] Verify direct pass-through of the 644 untouched ProRes frames and both stem sums.
- [x] Verify resolution, rate, duration, sound and decode on all outputs. Check file integrity after transfer.
- [x] Prevent FFmpeg from reading past an isolated section. Reproduce the missing-hold failure and verify the final code with a real ProRes encode.
- [x] Verify all strip links after moving both edits between machines, including the secondary audio paths reported by Blender.
- [ ] Stage large masters privately on the draft release and compare part sizes and SHA-256 to local files before publishing.

### T-004

- [x] Compare the source archive with the public branch. Check the media allowlist, open all scenes from the extracted package and replay the edits with local WAVs.
- [ ] Open the review PR, record its URL and verify CI on the final branch.
- [ ] Publish the masters and source package, check release assets and checksums.
- [x] Provide a compact briefing, archive the review stages and update handoff.

The session and release lists above cover the full production. Film exports replace app deployment. No database, infrastructure migration, new service secrets or license changes are part of this project.
