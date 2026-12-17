# Apple Glass handoff

Open the [19-file briefing](_briefing/00_INDEX.md) for an overview. The approved film is **Look closer**, 34.56 seconds at 6144 × 3456 and 50 fps. The [production](Apple-Glass/README.md) at `0a42f3b` includes the approved edit and its earlier 22.08-second assembly. The [brief](PROJECT_BRIEF.md) is locked at version 2 under [CR-001](BRIEF_CHANGES.md). There are no open [chat threads](CHAT.md).

## Release status

The public production files are on `codex/apple-glass`. The [release](https://github.com/joe51111jwd/Launch-Vids/releases/tag/apple-glass-1) remains in draft while the last large files transfer. T-003 needs the remaining GitHub SHA-256 values. T-004 covers publication, the review PR and final download checks. The render machine is stopped. No compute instance is needed to watch, inspect or edit the film.

## Resume in two minutes

1. Play [the included cut](Apple-Glass/extended/masters/Apple-Glass-Extended-1080p.mp4). Open `Apple-Glass/extended/Edit.blend` in Blender 4.5.17 LTS. The picture and two stems use paths relative to the edit. Keep `masters/` and `mix/` together.
2. For 6K, follow [the download instructions](Apple-Glass/EXTENDED.md#download-the-editing-master). Use the eight **Extended** parts and `SHA256SUMS.txt`. Install the assembled movie in `extended/masters/`. Open `Edit-6K.blend`. The five short-cut parts are needed only to rebuild footage that came from the earlier assembly.
3. For camera or material changes, open one of the [five new shots](Apple-Glass/extended/scenes/) or [eleven original shots](Apple-Glass/scenes/). Work in a separate copy. The [shot guide](Apple-Glass/EXTENDED.md) maps scene ranges, beats and commands. Count from zero in the source and one in Blender.
4. Keep the speaker in one camera move from frames 576 through 935. Complete the turn during the color merge. The camera stays square to the product through LOOK at 1536. The Glass wordmark arrives at 1632. Keep music and effects at unity on separate tracks.

## Build and verify

Use Python 3.12, Blender 4.5.17 LTS and FFmpeg with zscale, x264, x265 and ProRes support. Full rendering uses Cycles and OptiX. Follow [setup](Apple-Glass/README.md#rebuild-the-short-assembly) in a fresh Linux working directory. Run the following from `Apple-Glass/` in the project environment.

```bash
python -m pytest -q src
ruff check src
ruff format --check src
python -m compileall -q src
"$BLENDER" -b --factory-startup --app-template Video_Editing \
    --python-exit-code 1 -P src/edit_timeline.py -- --check
```

For a full timeline check, add `--edit` after installing its XQ movie. Render the extended cut with `src/long_direct.py`, assemble with `src/long_print.py` and verify with `src/verify_extended.py`. The original short cut uses `render.sh` and `finish.sh`. Use a fresh negative folder when changing a shot. The render tools skip existing frames.

The extracted production passed 69 tests, Ruff and compilation. Both edit files and all 16 shots reopened in Blender. [Delivery checks](Apple-Glass/extended/review/delivery.json) include output hashes, cadence and audio readings. [Picture checks](Apple-Glass/extended/review/quality.json) compare encoded pictures to the render at full size.

## Environment variables

- `BLENDER` points to the Blender executable.
- `PASS_NAME` names the original negative folder. It defaults to `negative`.

No service credentials are required. The public version includes the original music and sound design. Keep supplied recordings, private listening prints and machine details outside the public tree.

## Rollback

Retain the original masters and release checksums. To recover the approved source, extract the source ZIP or check out the production at `0a42f3b` in a separate directory. Verify the relevant release files before changing a timeline. For an approved revision, use another branch and a new output name. Preserve the prior release and avoid overwriting an editor's working file.

## Recent conversations

The [creative review](docs/conversations/2026-12-15-codex-apple-glass.md) includes the latest approval and the [decision log](DECISIONS.md) records the technical choices. D-007 and D-008 supersede the inlay trial. D-009 defines the final head-on shot. D-012 and D-013 cover reproducible exports and portable audio links.
