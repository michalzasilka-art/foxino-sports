#!/bin/bash
# go_ocean.sh <work folder, C:/ form>     builds the full file, checks it, packs it into tinyteam2/models/ocean.glb + ocean.json (needs only Blender's Python, node and gltfpack; no Blender window)
set -e; cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 PYTHONUTF8=1; W="$1"; PY="${PY:-/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe}"; HERE="$(pwd -W)"
"$PY" build_ocean.py "$W/ocean.glb" "$W/ocean.json"; "$PY" check_ocean.py "$W/ocean.glb" | grep -v " 0.0 mm" || true
node ../../tf-c/pack.cjs "$W/ocean.glb" "$W/ocean.json" "${GLTFPACK:-$(cygpath -m "$LOCALAPPDATA")/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack}" "${HERE%/blender/tf-a/ocean}/tinyteam2/models" ocean
