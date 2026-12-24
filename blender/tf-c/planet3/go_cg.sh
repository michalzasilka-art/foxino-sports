#!/bin/bash
# go_cg.sh <work folder>: builds the parcel kit, checks it, packs it into tinyteam2/models/parcels.glb + parcels.json, writes PARCELS.md
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; O="$1"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; set -e; mkdir -p "$O"
"$PY" "$D/build_cg.py" "$O/parcels.glb" "$O/parcels.json" | head -1
"$PY" "$D/check_cg.py" "$O/parcels.glb" | grep -v "^ok"
"$PY" "$D/../same_plane.py" "$O/parcels.glb" | grep -v "carton-\(far-\)\?wall" | tail -4
node "$D/../pack.cjs" "$O/parcels.glb" "$O/parcels.json" "$LOCALAPPDATA/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$D/../../../tinyteam2/models" parcels | grep PACK
[ -f "$D/PARCELS-head.md" ] && "$PY" "$D/cg_notes.py" "$O/parcels.json" "$D/PARCELS.md"
