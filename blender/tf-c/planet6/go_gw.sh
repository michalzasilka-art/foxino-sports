#!/bin/bash
# go_gw.sh <work folder>: builds the giant and his workshop, checks them, packs them into shared/future/models/giant.glb + giant.json (moved there on 24 Dec 2026, no longer tinyteam2/models), writes GIANT.md; afterwards: node shared/future/pack.cjs
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; O="$1"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; set -e; mkdir -p "$O"
"$PY" "$D/build_gw.py" "$O/giant.glb" "$O/giant.json" | head -1
"$PY" "$D/check_gw.py" | tail -6
node "$D/../pack.cjs" "$O/giant.glb" "$O/giant.json" "$LOCALAPPDATA/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$D/../../../shared/future/models" giant | grep PACK
if [ -f "$D/GIANT-head.md" ]; then "$PY" "$D/gw_notes.py" "$O/giant.json" "$D/GIANT.md"; fi
