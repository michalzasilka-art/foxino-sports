#!/bin/sh
# sh run.sh gear|board|camp|summit ...      builds, packs and checks one group -> sports/snow/models/climb5/set-<group>.glb + .json
cd "$(dirname "$0")"; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp/climb"; mkdir -p "$O"
[ -f "$O/plain-foot-1.json" ] && [ "$O/plain-foot-1.json" -nt ../../sports/snow/models/climb5/foot-1.glb ] || node unpack.cjs ../../sports/snow/models/climb5/foot-1.glb "$O/plain-foot-1.json"
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --threads 2 -P set_kit.py -- "$O" $@ </dev/null 2>&1 | grep -E "KIT|Error|rror:|line |assert" | cut -c1-1600
for g in $@; do node pack.cjs "$O" "C:/Users/micha/AppData/Local/npm-cache/_npx/79e3631a385b77d9/node_modules/gltfpack" ../../sports/snow/models/climb5 $g 2>&1 | grep -E "PACK|rror"; done
