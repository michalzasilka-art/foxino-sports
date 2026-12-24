#!/bin/bash
# go_neon.sh <work folder, C:/ form>     builds the full file, checks it, packs it into tinyteam2/models/neon.glb + neon.json (needs only Blender's Python, node and gltfpack; no Blender window)
set -e; cd "$(dirname "$0")"; export MSYS_NO_PATHCONV=1 PYTHONUTF8=1; W="$1"; PY="${PY:-/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe}"; HERE="$(pwd -W)"
"$PY" build_neon.py "$W/neon.glb" "$W/neon.json"; "$PY" check_neon.py "$W/neon.glb"
node ../../tf-c/pack.cjs "$W/neon.glb" "$W/neon.json" "${GLTFPACK:-$(cygpath -m "$LOCALAPPDATA")/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack}" "${HERE%/blender/tf-a/neon}/tinyteam2/models" neon
