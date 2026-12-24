#!/bin/bash
# go.sh <work folder>: builds the kit, packs it into shared/future/models, writes KIT.md
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; O="$1"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"; set -e; mkdir -p "$O"
"$PY" "$D/build_kit.py" "$O/kit.glb" "$O/kit.json" | head -1
node "$D/pack.cjs" "$O/kit.glb" "$O/kit.json" "$LOCALAPPDATA/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$D/../../shared/future/models" | grep PACK
"$PY" "$D/notes.py" "$O/kit.json" "$D/KIT.md"
