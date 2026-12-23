#!/bin/bash
# ku.sh kit [names..] | big [names..]      builds and packs an ULTRA kit of the arena into models/hp3 (arena-kit-u.glb / arena-big-u.glb and their .json)
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; T="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp/ultra"; mkdir -p "$T"; W=$1; shift
case $W in kit) F=kit_u.py; N=arena-kit-u;; big) F=kit_big_u.py; N=arena-big-u;; esac
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --threads 4 -P "$HERE/$F" -- "$T" "$@" 2>&1 | grep -E "Error|error|Trace|line|ULTRA|OUT|Assert" | cut -c1-600
[ -f "$T/$N-full.glb" ] && node "$HERE/kit_pack.cjs" "$T" "C:/Users/micha/AppData/Local/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" "$HERE/../../sports/snow/models/hp3" $N 2>&1 | grep PACK
rm -rf "$HERE/__pycache__"
