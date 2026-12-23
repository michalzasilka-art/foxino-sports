#!/bin/bash
# big.sh = build and pack the second kit (big air, finish); then: node kit_sim.cjs
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; K="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp/big"; mkdir -p "$K"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --threads 2 -P "$HERE/kit_big.py" -- "$K" 2>&1 | grep -E "Error|Trace|line|PIECES|ARC" | cut -c1-900
node "$HERE/kit_pack.cjs" "$K" "C:/Users/micha/AppData/Local/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$HERE/../../sports/snow/models/hp3" arena-big 2>&1 | grep PACK
rm -rf "$HERE/__pycache__"
