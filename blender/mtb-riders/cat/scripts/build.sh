#!/bin/bash
# build.sh: bake the clips, write cat-ride.glb (+ -m), decode, contact table
S="$(cd "$(dirname "$0")" && pwd)"   # this scripts folder
cd "${CAT_WORK:-/c/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp}"   # scratch folder with the intermediates
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; T="$PWD"
"$B" -b --factory-startup -P "$S/s09_anim.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/cat_rig.json" "$T/cat_mesh.json" "$S/params.json" "$T/anim.json" 2>&1 | grep -E "^AN|Error|rror" > anim.log
node "$S/s11_write.mjs" hare_dec.glb cat_rig.json cat_mesh.json anim.json cat_color.jpg cat_normal.jpg cat-ride.glb
node "$S/s11_write.mjs" hare_dec.glb cat_rig.json cat_mesh.json anim.json cat_color_1k.jpg - cat-ride-m.glb
node "$S/../../../mtb-ready/decode.mjs" cat-ride.glb cat_dec_out.glb > /dev/null
"$B" -b --factory-startup -P "$S/s13_contacts.py" -- "$T/hare_dec.glb" "$T/cat_dec_out.glb" "$T/hare_points.json" "$T/contacts.json" 2>&1 | grep -E "^CT|WORST|rror"
