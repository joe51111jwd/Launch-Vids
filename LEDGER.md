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
- Date: 2026-12-16 15:00 EST
- Agent: Codex
- Goal: T-003, preserve KLIK-04 on the requested branch.
- What changed:
  - Imported all 62 files under `KLIK/` in `94c5655` and linked the previews, treatment and production guide from the branch README.
  - Verified all 62 Git blob hashes against the production archive. Python compilation passed. FFmpeg decoded both movies with no errors. FFprobe counted 1,728 and 576 frames.
- Decisions (and why):
  - Keep the editable kit unpacked for direct use. Ignore generated plates and Blender backups to avoid duplicate data.
- Problems: None during import. The final GPU render remains pending.
- Brief conflicts or change requests: None. The existing project was archived with the repository brief still in draft.
- Next step: Run the two GPU frame tests described in `KLIK/README.md` when hardware is available.
