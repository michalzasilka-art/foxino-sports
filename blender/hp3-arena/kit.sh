#!/bin/bash
# kit.sh build | kit.sh look <view> [W=.. H=.. ss=..]
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; T="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp"; K="$T/kit"; mkdir -p "$K"
BL="/c/Program Files/Blender Foundation/Blender 5.2"; PY="$BL/5.2/python/bin/python.exe"; C=$1; shift
if [ "$C" = build ]; then "$BL/blender.exe" -b --factory-startup --threads 2 -P "$HERE/kit.py" -- "$K" 2>&1 | grep -vE "^$|Blender quit|^Blender 5|INFO" | cut -c1-1500; fi
if [ "$C" = look ]; then V=$1; shift; "$PY" -B "$HERE/kit_look.py" "$K/arena-kit-full.glb" "$K/arena-kit.json" "$T/arena.scn" $V "$K/$V.scn" "$K/$V.json" $LOWQ && node "$HERE/night_look.cjs" "$K/$V.scn" "$K/$V.json" "$K/$V.png" "$@"; fi
