#!/bin/bash
# qa_all.sh <tmp_dir> <params.json>: fit -> build -> decode -> mesh QA (qa_ride.py, every 2nd frame) + contact table vs hare
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$1"; PAR="$2"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; PY="C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
REPO="$S/../../.."; TW="$(cd "$T" && pwd -W)"
"$B" -b --factory-startup -P "$S/fit.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/out/rig.json" "$PAR" "$T/out/anim.json" > "$T/fit.log" 2>&1
"$PY" "$S/fitsum.py" "$T/fit.log" | cut -c1-80
node "$S/build_glb.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out" "$T/out/panda-ride.glb" --plain "$T/out/panda-plain.glb" | tail -1
node "$S/../../mtb-ready/decode.mjs" "$T/out/panda-ride.glb" "$T/out/panda_dec.glb" > /dev/null
node "$S/contact_table.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out/panda-ride.glb" "$T/qa1/contact.json" > "$T/qa1/contact.txt" 2>&1 &
"$B" -b --factory-startup -P "$S/qa_ride.py" -- "$TW/out/panda_dec.glb" "$TW/hare_points.json" "$TW/qa1/qa_panda.json" 2 > "$T/qa1/qa_panda.log" 2>&1
wait
"$PY" "$S/qa_view.py" "$T/qa1/qa_panda.json"
tail -9 "$T/qa1/contact.txt"
