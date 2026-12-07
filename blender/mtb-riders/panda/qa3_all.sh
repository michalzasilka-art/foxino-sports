#!/bin/bash
# qa3_all.sh <tmp_dir> <anim.json> [clips a,b]: build panda-ride.glb from <tmp>/out (rig, mesh, pictures) + the given anim.json, decode
# it and run the pass-3 measure (qa_p3.py) on it (only the clips listed, if any), then the table against hare (<tmp>/qa1/p3_hare.json).
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$1"; AN="$2"; CL="$3"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; PY="C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
REPO="$S/../../.."; TW="$(cd "$T" && pwd -W)"
[ "$(cd "$(dirname "$AN")" && pwd -W)/$(basename "$AN")" != "$TW/out/anim.json" ] && cp "$AN" "$T/out/anim.json"
node "$S/build_glb.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out" "$T/out/panda-ride.glb" --plain "$T/out/panda-plain.glb" | tail -1
node "$S/../../mtb-ready/decode.mjs" "$T/out/panda-ride.glb" "$T/out/panda_dec.glb" > /dev/null
SQ_ONLY="$CL" "$B" -b --factory-startup -P "$S/qa_p3.py" -- "$TW/hare_dec.glb" "$TW/out/panda_dec.glb" "$TW/hare_points.json" 0.12,0.035 "$TW/qa1/p3_new.json" > "$T/qa1/p3_new.log" 2>&1
"$PY" "$S/p3_table.py" "$T/qa1/p3_new.json" "$T/qa1/p3_hare.json"
