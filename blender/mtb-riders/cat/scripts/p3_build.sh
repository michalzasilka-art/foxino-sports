#!/bin/bash
# p3_build.sh: pass 3 rebuild from the recovered intermediates (s00_recover.mjs: cat_mesh.json = pass 2's padded mesh,
# cat_rig.json, the jpegs) + hare_dec.glb / hare_points.json in the scratch folder.
#   CAT_WORK=<scratch> [NOANIM=1] [ONLY=clip,clip] [TAG=x] bash p3_build.sh
# -> anim.json, cat-ride.glb, cat-ride-m.glb, cat_dec_out.glb, qa_cat<TAG>.json / .txt (p3_qa.py, every frame)
S="$(cd "$(dirname "$0")" && pwd)"
cd "${CAT_WORK:-/c/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp}"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; T="$PWD"; MESH=${MESH:-cat_mesh.json}
if [ -z "$NOANIM" ]; then
  "$B" -b --factory-startup -P "$S/s09_anim.py" -- "$T/hare_dec.glb" "$T/hare_points.json" "$T/cat_rig.json" "$T/$MESH" "$S/params.json" "$T/anim.json" 2>&1 | grep -E "^AN|Error|rror|line [0-9]" > anim${TAG}.log
fi
node "$S/s11_write.mjs" hare_dec.glb cat_rig.json $MESH anim.json cat_color.jpg cat_normal.jpg cat-ride.glb > write.log 2>&1
node "$S/s11_write.mjs" hare_dec.glb cat_rig.json $MESH anim.json cat_color_1k.jpg - cat-ride-m.glb >> write.log 2>&1
node "$S/../../../mtb-ready/decode.mjs" cat-ride.glb cat_dec_out.glb > /dev/null
ONLY= "$B" -b --factory-startup -P "$S/p3_qa.py" -- "$T/cat_dec_out.glb" "$T/hare_points.json" "$T/qa_cat${TAG}.json" "$T/qa_hare.json" 2>&1 | grep -E "^QA|rror|Trace" | sed 's/np.str_(\([^)]*\))/\1/g' > qa_cat${TAG}.txt
echo BUILD_DONE
