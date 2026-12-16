#!/usr/bin/env bash
# Native, scene-linear shading. Files use the display transform specified in direct.py.
set -euo pipefail
cd "$(dirname "$0")"
BLENDER="${BLENDER:-$PWD/blender-4.5.17-linux-x64/blender}"
if [[ ! -x "$BLENDER" ]]; then
    echo "Set BLENDER to the Blender 4.5.17 executable or run setup-linux.sh first." >&2
    exit 2
fi
if [[ ! -s build/verts.bin || ! -s build/optics/verts.bin ]]; then
    echo "Build the model and optical elements first. See README.md." >&2
    exit 3
fi
mkdir -p log raw scenes
"$BLENDER" -b --factory-startup -t 12 --python-exit-code 1 -P src/direct.py -- \
    --frames "${1:-0-1103}" --pass-name "${PASS_NAME:-negative}" --rate 50 \
    --width 6144 --samples 384 --threshold 0.007 --shutter 0.512 \
    --quality master --save --continue-pass
