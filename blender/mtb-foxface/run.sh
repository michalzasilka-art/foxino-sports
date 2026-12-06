#!/bin/bash
# run.sh <shipped foxino-ride.glb> <workdir> : the whole MTB Foxino face + "ready" job, start to end
#  needs node_modules/meshoptimizer (npm i meshoptimizer@0.22) next to this folder's parent, or NM=<path to node_modules>
#  1 face keys   : face.sh (decode, prep, mouth_cls, mouth, eyes; settings face_mtb.env)
#  2 ready clip  : ready.py with renv.sh (glTF-space FK + two-bone IK back onto stand's grips and pedals)
#  3 harvest     : the face blend -> face.json (sparse deltas, new mouth-line + lid verts, weight changes)
#  4 inject      : face.json + ready.json into the shipped GLB (all other views byte-identical, meshopt lossless)
#  5 checks      : cmpclips (decoded old vs new), contact.py, pen.py, qa blend + qa_face.sh, mkmix2 + asset-qa, prev.sh
set -e
D=$(cd "$(dirname "$0")" && pwd); IN=$(cygpath -m "$1"); mkdir -p "$2"; W=$(cygpath -m "$(cd "$2" && pwd)")
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
bash "$D/face.sh" "$1" "$2"
source "$D/renv.sh"; "$PY" "$D/ready.py" "$W/dec.glb" "$W/ready.json"
"$B" -b "$W/anim_face.blend" -P "$D/harvest.py" -- "$W/dec.glb" "$W/map.json" "$W/face.json" | grep HARVEST
node "$D/inject.cjs" "$IN" "$W/dec.glb" "$W/face.json" "$W/ready.json" "$W/out.glb"
node "$D/decode.cjs" "$W/out.glb" "$W/out_dec.glb"
node "$D/cmpclips.cjs" "$W/dec.glb" "$W/out_dec.glb"
"$PY" "$D/contact.py" "$W/out_dec.glb" "$W/contact.json"
NOMERGE=1 "$B" -b --factory-startup -P "$D/prep.py" -- "$W/out_dec.glb" "$W/qa.blend" "$W/qa_map.json" | grep PREP
"$B" -b "$W/qa.blend" -P "$D/pen.py" -- "$W/pen.json" stand,pedal,tuck,ready | grep -i pen
"$PY" "$D/qamap.py" "$W" "$W/qa"
echo "next: bash qa_face.sh $W/qa.blend $W/qa ; mkmix2.py + asset-qa qa_check.py per state ; bash prev.sh $W/qa.blend <preview dir>"
