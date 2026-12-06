#!/bin/bash
# build.sh : anim -> assemble -> decode -> qa (full rd_qa_run unless QUICK=1)
set -e
T="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-tmp"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
R="C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-ready"
HARE="C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/sports/snow/models/mtb/hare-ride.glb"
cd "$T"
[ "$NOANIM" = 1 ] || "$B" -b --factory-startup -P anim.py -- "$T/hare_dec.glb" "$T/rig.json" "$T/hare_points.json" "$T/params.json" "$T/anim.json" 2>&1 | grep -E "^ANIM|Error|Trace" > "$T/anim.log"; cat "$T/anim.log" | cut -c1-200
node assemble.mjs "$HARE" mesh.json rig.json anim.json rac_color_2048.jpg rac_normal_2048.jpg "$T/out/raccoon-ride.glb" --name raccoon 2>&1 | tail -2
node "$R/decode.mjs" "$T/out/raccoon-ride.glb" "$T/out/rac_dec.glb"
if [ "$QUICK" = 1 ]; then "$B" -b --factory-startup -P qa_in.py -- "$T/out/rac_dec.glb" "${SHOTS:-stand@0,pedal@6,land@8}" 2>&1 | grep -E "QAIN|Error|Trace"
else "$B" -b --factory-startup -P "$R/rd_qa_run.py" -- "$T/out/rac_dec.glb" raccoon "$T/qa" 0 2>&1 | grep -E "Error|Trace" ; echo qa done; fi
