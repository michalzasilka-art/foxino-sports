#!/bin/bash
# go_hc.sh <work folder>: builds planet 2 HOT & COLD, checks it, packs it into tinyteam2/models/hotcold.glb + hotcold.json, writes HOTCOLD.md
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; O="$1"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; set -e; mkdir -p "$O"
"$PY" "$D/build_hc.py" "$O/hc.glb" "$O/hc.json" | head -1
"$PY" "$D/check_hc.py" "$O/hc.glb" | grep -v "FIT ok"
node "$D/../pack.cjs" "$O/hc.glb" "$O/hc.json" "$LOCALAPPDATA/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$D/../../../tinyteam2/models" hotcold | grep PACK
"$PY" "$D/../notes.py" "$O/hc.json" "$D/HOTCOLD.md"
