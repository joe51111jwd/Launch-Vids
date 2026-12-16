# HANDOFF

Read this when you come back. Rewrite it fully at the end of every session. Keep it under one screen where possible. Facts only, no history (history lives in `LEDGER.md`).

## Current status
Branch `cursor/feature-launch-video-docs-04f8` (based on `main`) adds the draft startup feature launch video documentation under `docs/feature-launch-videos/` (card `T-006`, M0, PR open for review against `main`). The 8 draft files match `video-creation-docs.tar.gz` byte-for-byte with all relative links verified. Individual film branches (`codex/apple-glass` for Apple Glass, `maybe` for KLIK) were not modified. `PROJECT_BRIEF.md` on `main` remains in `Status: DRAFT`.

## What's next (ordered)
1. Review and merge the PR for `cursor/feature-launch-video-docs-04f8` into `main` so every branch can pull `docs/feature-launch-videos/`.
2. When `main` gets a Launch Vids or docs section in `README.md`, add a link to `docs/feature-launch-videos/README.md`.
3. Complete `T-001` (first-run bootstrap and project brief lock on `main`) when James is ready.

## Key facts

**Brief status:** DRAFT, version 0

**Stack:** Markdown documentation and agent framework scripts on `main` (film production branches use Blender, Remotion, Python, and FFmpeg on their own branches).

**Commands**
| Task | Command |
| --- | --- |
| Check git status | `git status` |
| Verify docs links | Run a relative-link check over `docs/feature-launch-videos/**/*.md` |

**Environment variables (names only, never values)**
| Name | Purpose | Where it is set |
| --- | --- | --- |
| none | No runtime env vars required on `main` | n/a |

**URLs**
| What | URL |
| --- | --- |
| Repo | `https://github.com/joe51111jwd/Launch-Vids` |
| Feature launch video docs | `docs/feature-launch-videos/README.md` |

## Open chat threads
- Open threads: none (example `M-0001` resolved in `M-0002`).

## Recent conversations
- 2026-12-16, Cursor agent: Feature launch video docs, [docs/conversations/2026-12-16-cursor-feature-launch-video-docs.md](docs/conversations/2026-12-16-cursor-feature-launch-video-docs.md)

## Open questions
- [ ] James to confirm the working name "Feature Premiere" (proposal in `docs/feature-launch-videos/02-feature-premiere.md`) and approve drafts before any public post or DM is sent.
- [ ] James to run first-run bootstrap if `PROJECT_BRIEF.md` on `main` should be locked.

## Gotchas and landmines
- Do not modify `codex/apple-glass` (Apple Glass film) or `maybe` (KLIK film) when making shared docs changes on `main`.
- `README.md` on `main` currently holds only the agent framework template (no Launch Vids or docs section). Sibling branches prepend their own headings to `README.md`, so edit `README.md` on `main` carefully to avoid merge conflicts.
- Nothing in `docs/feature-launch-videos/` has been posted or sent; James approves all public posts and founder DMs.

## Last updated
- By: Cursor agent
- Date: 2026-12-16 16:05 EST
- Last commit: 3ed7883
