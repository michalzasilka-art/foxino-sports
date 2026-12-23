#!/bin/bash
# go.sh <view> [build] [W=.. H=.. ss=..]   build = the geometry again (Blender, no window); then one picture
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; T="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp"
BL="/c/Program Files/Blender Foundation/Blender 5.2"; PY="$BL/5.2/python/bin/python.exe"; V=$1; shift
if [ "$1" = build ]; then shift; "$BL/blender.exe" -b --factory-startup --threads 2 -P "$HERE/arena.py" -- "$T/arena.scn" "$T/fox.npz" ${POSE:-grab_tail:.5} 2>&1 | grep -vE "^$|Blender quit|^Blender 5" | cut -c1-700; fi
"$PY" -B "$HERE/shot.py" "$T/arena.scn" $V "$T/$V.scn" "$T/$V.json" && node "$HERE/night_look.cjs" "$T/$V.scn" "$T/$V.json" "$T/$V.png" "$@"
