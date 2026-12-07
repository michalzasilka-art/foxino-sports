#!/bin/bash
# qa_all.sh <tmp_dir> <params.json>: fit -> build -> decode -> mesh QA (qa_ride.py, every 2nd frame), surface contact table vs hare
# (surf_qa.py, every frame at 30/s), the joint contact table vs hare (contact_table.mjs) and hip pops (hips_jump.py).
# QA_CLIPS=a,b: refit only those clips into a copy of <tmp_dir>/anim_base.json (a full earlier fit) and check only them.
set -e
S="$(cd "$(dirname "$0")" && pwd)"; T="$1"; PAR="$2"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; PY="C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
REPO="$S/../../.."; TW="$(cd "$T" && pwd -W)"
DROPS=$("$PY" -c "import json,sys; p=json.load(open(sys.argv[1])); print('%s,%s' % (p.get('bar_drop', 0), p.get('saddle_drop', 0)))" "$PAR")
if [ -n "$QA_CLIPS" ]; then
  FIT_ONLY="$QA_CLIPS" "$B" -b --factory-startup -P "$S/fit.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/out/rig.json" "$PAR" "$T/out/anim_part.json" > "$T/fit.log" 2>&1
  "$PY" -c "
import json,sys; b=json.load(open(sys.argv[1])); p=json.load(open(sys.argv[2]))
for k in p['clips']: b['clips'][k]=p['clips'][k]; b['summary'][k]=p['summary'][k]
json.dump(b,open(sys.argv[3],'w'))" "$T/anim_base.json" "$T/out/anim_part.json" "$T/out/anim.json"
else
  "$B" -b --factory-startup -P "$S/fit.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/out/rig.json" "$PAR" "$T/out/anim.json" > "$T/fit.log" 2>&1
fi
"$PY" "$S/fitsum.py" "$T/fit.log" | cut -c1-80
node "$S/build_glb.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out" "$T/out/panda-ride.glb" --plain "$T/out/panda-plain.glb" | tail -1
node "$S/../../mtb-ready/decode.mjs" "$T/out/panda-ride.glb" "$T/out/panda_dec.glb" > /dev/null
node "$S/contact_table.mjs" "$REPO/sports/snow/models/mtb/hare-ride.glb" "$T/out/panda-ride.glb" "$T/qa1/contact.json" > "$T/qa1/contact.txt" 2>&1 &
SQ_ONLY="$QA_CLIPS" "$B" -b --factory-startup -P "$S/surf_qa.py" -- "$TW/hare_dec.glb" "$TW/out/panda_dec.glb" "$TW/hare_points.json" "$DROPS" "$TW/qa1/surf.json" > "$T/qa1/surf.log" 2>&1 &
QA_ONLY="$QA_CLIPS" QA_SDROP="${DROPS#*,}" "$B" -b --factory-startup -P "$S/qa_ride.py" -- "$TW/out/panda_dec.glb" "$TW/hare_points.json" "$TW/qa1/qa_panda.json" 2 > "$T/qa1/qa_panda.log" 2>&1
wait
"$PY" "$S/qa_view.py" "$T/qa1/qa_panda.json"
tail -9 "$T/qa1/contact.txt"
"$PY" "$S/surf_table.py" "$T/qa1/surf.json"
"$B" -b --factory-startup -P "$S/hips_jump.py" -- "$TW/hare_dec.glb" "$TW/out/panda_dec.glb" 2>&1 | grep "^HJ"
