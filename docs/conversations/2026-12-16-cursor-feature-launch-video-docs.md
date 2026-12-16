# Feature launch video docs on main

## Header
- Date and time: 2026-12-16 16:00-16:06 America/New_York
- Agent: Cursor agent
- Session or chat link: none available
- Related PRs, issues, commits: commit `3ed7883` on branch `cursor/feature-launch-video-docs-04f8` (PR targeting `main`)
- Board cards touched: T-006
- Status when this was written: finished

## What James asked
1. James asked to write docs and put them in the video creation / Launch Vids repository (`joe51111jwd/Launch-Vids`). The request provided a draft archive (`uploads/video-creation-docs.tar.gz`) to extract and commit under `docs/feature-launch-videos/`, keeping the same filenames and relative links (`README.md`, `01-playbook.md`, `02-feature-premiere.md`, `03-targets.md`, and `templates/`).
2. He asked to put the docs where every branch can see them, noting: "main currently holds the agent framework; if main is the right shared place, base the branch on main. Do not change the Apple Glass or KLIK film work on other branches."
3. He specified: "Keep the draft content. You may fix broken relative links, and add a short link to the new docs from the repo README if that README has a docs or Launch Vids section. Do not rewrite the strategy."
4. He asked to open a pull request, not merge it, and report the PR URL, the branch, the files added, and anything changed from the drafts.

## What James referred to
- **Repos and projects:** `joe51111jwd/Launch-Vids` ("the launch vids repo", "the repo for video creation"): shared repo where `main` holds the agent framework and individual films live on separate branches (`codex/apple-glass` for Apple Glass, `maybe` for KLIK).
- **Files and code:** `docs/feature-launch-videos/` (`README.md`, `01-playbook.md`, `02-feature-premiere.md`, `03-targets.md`, `templates/delivery-checklist.md`, `templates/feature-pick-scorecard.md`, `templates/post-and-dm-drafts.md`, `templates/video-brief.md`): the draft startup feature launch video playbook, Feature Premiere proposal, target list, and fill-in templates.
- **Attachments:** `uploads/video-creation-docs.tar.gz` (saved on the VM as `uploads/video-creation-docs.tar_c6a2.gz`): tarball containing the 8 draft markdown files under `video-creation-docs/`.
- **Products, tools, accounts:** James's Google Search launch video caption on X, used as the reference pattern for launch post captions.

## Decisions and preferences stated
- Decision: Build feature launch videos, not filmed founder stories.
- Decision: Target smaller startups that might pay $5K-$10K, targeting about $10K.
- Decision: The hook built for each startup is called "Feature Premiere" in the draft, and that name is a proposal (not locked yet).
- Preference: Captions should read like James's Google caption: "This is a launch video for Search. We're relaunching Search." plus tags for the brand's accounts and CEO. Do not turn captions into a recap of the video.
- Decision: Keep the draft content verbatim (no strategy rewrites), base the PR on `main` as the shared branch, leave Apple Glass (`codex/apple-glass`) and KLIK (`maybe`) untouched, and do not merge the PR.

## What was done
- Branch `cursor/feature-launch-video-docs-04f8` created from `main` (`d6f3d5f`).
- Commit `3ed7883`: added all 8 files from `video-creation-docs.tar.gz` verbatim under `docs/feature-launch-videos/`. Verified byte-for-byte SHA-256 parity with the archive and verified all relative links and heading anchors resolve with 0 broken links.
- Updated repo agent framework docs (`CHAT.md`, `BOARD.md`, `CHECKLIST.md`, `CONVERSATIONS.md`, `docs/conversations/2026-12-16-cursor-feature-launch-video-docs.md`, `LEDGER.md`, `HANDOFF.md`) for card `T-006`.
- Not done on purpose: did not edit `README.md` because `main`'s `README.md` only contains the agent framework template and does not have a docs or Launch Vids section yet (and leaving it untouched avoids merge conflicts with `codex/apple-glass` and `maybe`). Did not edit `PROJECT_BRIEF.md` (remains `Status: DRAFT`). Did not touch `codex/apple-glass` or `maybe`. Did not merge the PR.

## Open questions and next steps
- [ ] Question for James: Confirm whether to adopt the working name "Feature Premiere" (or an alternative listed in `02-feature-premiere.md`) and approve the draft strategy before posting or sending DMs. Blocks: publishing startup remakes under that name.
- [ ] Next step: Review and merge the PR into `main`, then link `docs/feature-launch-videos/` from the repo `README.md` once a Launch Vids or docs section is added on `main`.

## Glossary of James's shorthand
- "the launch vids repo" / "the repo for video creation": `joe51111jwd/Launch-Vids`.
- "Feature Premiere": proposed working name for the ready-to-post feature launch video package built for each target startup.

## Update log
- none
