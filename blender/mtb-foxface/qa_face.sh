#!/bin/bash
# qa_face.sh <qa.blend> <qa dir> : vis (mouth inside) + eyevis (painted eye) through the clips, one line per test in <qa dir>/face_qa.txt
D=$(cd "$(dirname "$0")" && pwd); QB=$(cygpath -m "$1"); Q=$(cygpath -m "$2"); B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
export VC=0,-0.12,0.655
run() {   # clip frame
  local P="$1@$2"; local o="$Q/r_$1_$2"
  { VIS_RED=1 POSE=$P "$B" -b "$QB" -P "$D/vis.py" -- "$Q/mouth_cls.json" "$o.v1.json" MouthClosed=1 EyesClosed=0.15 2>&1 | grep -E "VIS total" | sed "s/^/$P closed VIS_RED /"
    POSE=$P "$B" -b "$QB" -P "$D/vis.py" -- "$Q/mouth_cls.json" "$o.v0.json" MouthClosed=1 EyesClosed=0.15 2>&1 | grep -E "VIS total" | sed "s/^/$P closed all-inside /"
    VIS_RED=1 POSE=$P "$B" -b "$QB" -P "$D/vis.py" -- "$Q/mouth_cls.json" "$o.v2.json" MouthClosed=1 MouthSmile=1 EyesClosed=0.15 2>&1 | grep -E "VIS total" | sed "s/^/$P smile VIS_RED /"
    for k in EyesClosed=1 EyeClosedL=1 EyeClosedR=1 EyesClosed=0.15; do POSE=$P "$B" -b "$QB" -P "$D/eyevis.py" -- "$Q/eyes_rep.json" "$o.e.json" MouthClosed=1 $k 2>&1 | grep -E "EYEVIS"; done; } > "$o.txt"
}
export -f run; export D QB Q B
printf "%s\n" stand:0 stand:30 stand:60 pedal:0 pedal:12 pedal:24 ready:0 ready:15 ready:30 ready:45 tuck:0 tuck:15 tuck:30 air:0 air:15 air:30 cheer:0 cheer:22 cheer:45 trick_superman:0 trick_superman:20 trick_superman:40 | \
  xargs -P 4 -I{} bash -c 'c={}; run ${c%%:*} ${c##*:}'
cat "$Q"/r_*.txt > "$Q/face_qa.txt"; wc -l "$Q/face_qa.txt"
