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
- Date: 2026-12-16 16:05 EST
- Agent: Cursor agent
- Goal: T-006, add draft feature launch video docs under `docs/feature-launch-videos/` on a branch based on `main`.
- What changed:
  - `docs/feature-launch-videos/README.md`, `01-playbook.md`, `02-feature-premiere.md`, `03-targets.md`, and `templates/` (`delivery-checklist.md`, `feature-pick-scorecard.md`, `post-and-dm-drafts.md`, `video-brief.md`): extracted verbatim from `video-creation-docs.tar.gz` in commit `3ed7883`.
  - `CHAT.md`: resolved example thread `M-0001` and appended acknowledgment `M-0002`.
  - `BOARD.md` and `CHECKLIST.md`: added and completed card `T-006`.
  - `CONVERSATIONS.md` and `docs/conversations/2026-12-16-cursor-feature-launch-video-docs.md`: recorded James's request and strategy context.
  - `HANDOFF.md` and `LEDGER.md`: updated handoff and appended this entry.
- Decisions (and why):
  - Based the branch on `main` (`d6f3d5f`) because `main` is the shared ancestor of `codex/apple-glass` and `maybe`, so placing `docs/feature-launch-videos/` on `main` makes the docs visible to every branch without touching Apple Glass or KLIK work.
  - Left `README.md` untouched because `main`'s `README.md` currently holds only the agent framework template (no docs or Launch Vids section), matching the instructions and avoiding merge conflicts with sibling branches.
  - Left `PROJECT_BRIEF.md` untouched in `Status: DRAFT`.
- Problems:
  - none. Verified SHA-256 parity across all 8 files (0 byte differences) and checked all 15 relative markdown links and heading anchors (0 broken).
- Brief conflicts or change requests: none
- Next step: Review and merge the PR for `cursor/feature-launch-video-docs-04f8` into `main`, then link `docs/feature-launch-videos/` when a Launch Vids or docs section is added to `README.md`.
