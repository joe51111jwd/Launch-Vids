#!/usr/bin/env bash
# Match the two registered hinge exposures, measure the frames and make the four prints.
set -euo pipefail
cd "$(dirname "$0")"
BLENDER="${BLENDER:-$PWD/blender-4.5.17-linux-x64/blender}"
"$BLENDER" -b --factory-startup -t 12 --python-exit-code 1 -P src/direct.py -- \
  --frames 264 --light-tail --rate 50 --width 6144 --samples 384 \
  --threshold 0.007 --shutter 0.512 --pass-name negative-out --quality master --continue-pass
python src/light_match.py
python src/quality.py --folder negative --rate 50
python src/delivery.py --force "$@"
"$BLENDER" -b --factory-startup -t 8 --python-exit-code 1 -P src/check_scenes.py
