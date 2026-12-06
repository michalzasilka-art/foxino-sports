#!/bin/bash
# iter.sh <tmp_dir> <params.json> <tag> [prev mode]: fit -> build GLB -> decode -> preview sheet (quick look loop)
set -e
S="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
T="$1"; PAR="$2"; TAG="$3"; MODE="${4:-sheet}"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
REPO="$S/../../.."
"$B" -b --factory-startup -P "$S/fit.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/out/rig.json" "$PAR" "$T/out/anim.json" 2>&1 | grep -E "^FIT_DONE|Error|rror" || true
node "$S/build_glb.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out" "$T/out/panda-ride.glb" --plain "$T/out/panda-plain.glb"
node "$S/../../mtb-ready/decode.mjs" "$T/out/panda-ride.glb" "$T/out/panda_dec.glb" > /dev/null
"$B" -b --factory-startup -P "$S/prev.py" -- "$T/out/panda_dec.glb" "$T/prev" "$TAG" "$MODE" 2>&1 | grep -E "PREV_DONE|Error|rror" || true
