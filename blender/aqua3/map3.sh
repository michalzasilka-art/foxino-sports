#!/bin/bash
# map3.sh <temp folder> : Michal's map with the longer river again, without my pier and the two buoys where the wave stands now; then what lies beside the river
cd "$(dirname "$0")"; T="$1"; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; A=../../sports/snow/models/aqua
"$BL" -b --factory-startup --threads 4 -P build_aqua2.py -- --in $A/aqua-map.glb --out "$T/map3-raw.glb" --report "$T/rep3.json" 2>&1 | grep -E "Error|Traceback|line " ; node pack_colors.js "$T/map3-raw.glb" $A/aqua-map3.glb
"$BL" -b --factory-startup --threads 4 -P aq_shore.py -- $A/aqua-map3.glb shore.json 2>&1 | grep -E "blocked|Error|line "
"$BL" -b --factory-startup --threads 4 -P aq_ground.py -- $A/aqua-map3.glb ground.json 2>&1 | grep -E "Error|line "
