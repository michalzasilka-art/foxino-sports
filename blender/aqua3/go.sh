#!/bin/bash
# go.sh <output folder> [--only a,b]  : build, then (without --only) pack into sports/snow/models/aqua
D="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; O="$1"; shift
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --threads 4 -P "$D/aq_build.py" -- --out "$O" "$@" 2>&1 | grep -E "BUILT|^ROOM|TOTAL|NO FREE|^ARCH|Error|error|Traceback|File|line "
[ -z "$1" ] && [ -f "$D/aq_pack.cjs" ] && node "$D/aq_pack.cjs" "$O" "$LOCALAPPDATA/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$D/../../sports/snow/models/aqua" 2>&1 | grep PACK
