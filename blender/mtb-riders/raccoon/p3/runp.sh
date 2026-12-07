#!/bin/bash
# runp.sh <params> <anim> <clips> <tag> : fit -> assemble -> decode -> qa into qa_<tag>.json (own file names, runs beside b3.sh)
T="/c/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$T"; M=$("/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -c "import json;print(json.load(open('$1')).get('mesh','mesh.json'))")
HARE="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/sports/snow/models/mtb/hare-ride.glb"
"$B" -b --factory-startup -P s/fit3.py -- "$1" "$2" "$3" 2>&1 | grep -E "FIT|Error|Trace|line [0-9]" | cut -c1-250
QUICK=1 node s/assemble3.mjs "$HARE" "$M" rig.json "$2" rac_color_2048.jpg rac_normal_2048.jpg out/r_$4.glb --name raccoon 2>&1 | tail -1 | cut -c1-200
node "C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-ready/decode.mjs" out/r_$4.glb out/r_$4_dec.glb >/dev/null
"$B" -b --factory-startup -P s/qa3.py -- out/r_$4_dec.glb qa_$4.json 0.045 0 0.12 "$3" 2>&1 | grep QA | cut -c1-250
