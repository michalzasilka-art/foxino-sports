#!/bin/bash
# b3.sh <params.json> <anim.json> <clips|""> <shots> <views> : fit (unless NOFIT=1) -> assemble -> decode -> previews
T="/c/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
cd "$T"
HARE="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/sports/snow/models/mtb/hare-ride.glb"
[ "$NOFIT" = 1 ] || "$B" -b --factory-startup -P s/fit3.py -- "$1" "$2" "$3" 2>&1 | grep -E "FIT|Error|Trace|line [0-9]" | cut -c1-250
QUICK=1 node s/assemble3.mjs "$HARE" "${MESH:-mesh.json}" rig.json "$2" rac_color_2048.jpg rac_normal_2048.jpg out/rq.glb --name raccoon 2>&1 | tail -3 | cut -c1-200
node "C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-ready/decode.mjs" out/rq.glb out/rq_dec.glb >/dev/null
[ -n "$4" ] && "$B" -b --factory-startup -P s/prev3.py -- "$T/out/rq_dec.glb" "$T/pv/${PFX:-q}" "$4" "${5:-side}" ${RES:-600} 2>&1 | grep -E "Error|Trace" ; echo done
