# Apple Glass handoff

The owner approved a public release and locked the [film brief](PROJECT_BRIEF.md). The owner then requested CR-001. One campaign lives in `Apple-Glass/`. The approved cut runs 34.56 seconds at 6144 × 3456 and 50 fps. The 22.08-second assembly remains available. All sixteen Cycles scene files reopened successfully. Both editing timelines resolve their media entirely through relative paths. T-003 is checking the uploads against the local masters. No open [chat threads](CHAT.md).

## Resume

1. Check [BOARD.md](BOARD.md), [CHAT.md](CHAT.md) and the [review decisions](docs/conversations/2026-12-15-codex-apple-glass.md). Preserve both cuts. See [the extended edit](Apple-Glass/EXTENDED.md) and the short assembly in Apple-Glass/TREATMENT.md.
2. Use Python 3.12 for the geometry and audio, Blender 4.5.17 LTS for scene creation and rendering, and FFmpeg for exports. Work inside `Apple-Glass/`. The optional environment variables are `BLENDER` for the executable and `PASS_NAME` for the sequence name.
3. Use `python -m pytest -q src`, `ruff check src` and `ruff format --check src`. The optical stack, full product and support hull are built by `src/optics.py`, `src/model.py` and `src/preflight.py`. The extended render uses `src/long_direct.py` and `src/long_print.py`. The earlier assembly uses `bash render.sh`.
4. Preserve the current branch and original masters. For a revision, use the approved change process and a separate export path.

The public release will live at [Launch-Vids releases](https://github.com/joe51111jwd/Launch-Vids/releases). No private infrastructure or accounts are needed to inspect the production files. Roll back by checking out a known project commit into a separate directory and opening that version's scene.

## Recent conversations

The [film review](docs/conversations/2026-12-15-codex-apple-glass.md) covers the owner's feedback. D-007 and D-008 replace the entire inlay experiment with a 7.2-second camera track. D-009 ends on the front face of the glasses. Keep the listening version and its music out of the public production.
