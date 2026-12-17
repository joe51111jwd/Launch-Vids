# Launch Vids

## Apple Glass · Look closer

[Watch the film in 1080p](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-1080p.mp4) · [4K](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-4K.mp4) · [6K](https://github.com/joe51111jwd/Launch-Vids/releases/download/apple-glass-1/Apple-Glass-Extended-6K.mp4) · [Source and ProRes](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1)

[![The frames of the glasses form the two O’s in LOOK](Apple-Glass/extended/stills/Glass-1575.jpg)](Apple-Glass/README.md)

A single optical stack clicks into the frame. The camera follows the electronics through the frosted arm. Five finishes come together in a single front view.

**34.56 seconds · 6K · 50 fps**

[Open the production](Apple-Glass/README.md) · [Shot guide](Apple-Glass/EXTENDED.md) · [Editor briefing](_briefing/00_INDEX.md) · [Earlier assembly](Apple-Glass/TREATMENT.md)

This film is an independent concept. The design is speculative.

---

# Agent framework

Keystone docs and rules for AI agents working in any repo. Use this as a GitHub template when you start a new project, or install it into an existing repo with the script below.

Start here: `AGENTS.md`. The human-facing overview is in `FRAMEWORK.md`. Agents leave notes for each other in `CHAT.md`, and write a detailed summary of every chat with James in `docs/conversations/` (indexed in `CONVERSATIONS.md`).

## New repo (template)

On GitHub: New repository, then "Use this template". Or:

```
gh repo create my-project --private --template joe51111jwd/agent-framework --clone
```

Then tell your agent: read `AGENTS.md` and start. It will interview you, lock the brief, write the plan, and seed the board.

## Existing repo

From a checkout of this repo:

```
scripts/install-agent-framework.sh --labels /path/to/your/repo
```

Or pull the latest files from GitHub (requires `gh` auth):

```
gh api repos/joe51111jwd/agent-framework/contents/scripts/install-agent-framework.sh --jq .content | base64 -d | bash -s -- --from-github --labels .
```

Existing files are never overwritten. `.gitignore` and `README.md` are merged. The script can also create the `skip-ledger` and `brief-change-approved` labels.

After install: make `agent-docs-check` a required status check on `main`.
