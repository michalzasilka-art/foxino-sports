#!/bin/bash
# run.sh - rebuild Ollie the otter's MTB ride files from the Tripo source (Git Bash on the PC).
#   WD=<scratch dir> SRC=<otter-tripo.glb> bash run.sh [all|anim]
#   all  = mesh -> bake -> rig -> anim -> pack -> QA (the bake needs the GPU; ~10 min)
#   anim = anim -> pack -> QA only (after a change to ot_anim.py; needs WD from an earlier "all")
# Repo root = two folders up from here. Outputs land in $WD; copy the GLBs / icon into sports/snow/... yourself.
set -e
O="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$O/../../.." && pwd)"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
WD="${WD:?set WD to a scratch folder}"; mkdir -p "$WD"; M="$(cygpath -m "$WD")"; OM="$(cygpath -m "$O")"
HARE="$R/sports/snow/models/mtb/hare-ride.glb"
SKILLS="${SKILLS_DIR:-$(cygpath -m ~/.claude/skills)}"
if [ "${1:-all}" = all ]; then
  node "$R/blender/mtb-ready/decode.mjs" "${SRC:?set SRC to tripo/otter-tripo.glb}" "$WD/otter-raw.glb"
  node "$R/blender/mtb-ready/decode.mjs" "$HARE" "$WD/hare-raw.glb"
  node -e "import('file:///$(cygpath -m "$R")/blender/mtb-bike/glbio.mjs').then(async m=>{const d=await m.decodeGLB(process.argv[1]); m.writeDoc(d, process.argv[2]);})" "$HARE" "$WD/hare-dec.glb"
  # 1. high + low mesh (tail bent up, voxel remesh, weighted collapse to ~5.4k, arm/leg tubes rebuilt): 5934 tris
  OT_VGF=1 "$B" -b --factory-startup -P "$OM/ot_mesh.py" -- "$M/otter-raw.glb" "$M" 5400
  # 2. UVs + Cycles bakes (colour 2048 q92, normal 2048 q95, colour 1024 for -m)
  "$B" -b "$M/ot_mesh.blend" -P "$OM/ot_bake.py" -- "$M" 2048
  # 3. skeleton (joints_bw.json, hare's names/parents) + weights; quantization slivers collapsed: 5916 tris
  "$B" -b "$M/ot_baked.blend" -P "$OM/ot_rig.py" -- "$M" "$OM/joints_bw.json" "$OM/hare-joints.json"
fi
# 4. the 20 clips retargeted from hare + IK fit to the bike (bike scale 1.0)
"$B" -b --factory-startup -P "$OM/ot_anim.py" -- "$M/hare-raw.glb" "$M/hare-dec.glb" "$M/ot_body.npz" "$OM/joints_bw.json" "$M/ot_anim.json" 1.0
# 5. pack (gltfpack -cc -kn -km -ke from the npx cache, or GLTFPACK=<cli.js>)
node "$O/ot_pack.mjs" "$HARE" "$WD/ot_body.json" "$WD/ot_anim.json" "$WD/otter_color.jpg" "$WD/otter_normal.jpg" "$WD/otter-ride.glb"
node "$O/ot_pack.mjs" "$HARE" "$WD/ot_body.json" "$WD/ot_anim.json" "$WD/otter_color_1024.jpg" - "$WD/otter-ride-m.glb"
node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride.glb" "$WD/otter-dec.glb"
node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride-m.glb" "$WD/otter-m-dec.glb"
# 6. QA: contacts vs hare, body-in-bike on every frame, asset-qa on the posed rider + bike, three.js load of all clips
node "$O/ot_fitcmp.mjs" "$HARE" "$WD/otter-ride.glb" "$WD/otter-contact.json"
"$B" -b --factory-startup -P "$R/blender/mtb-ready/rd_qa_run.py" -- "$M/otter-dec.glb" otter "$M/qa" 0
"$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-dec.glb" otter "$M/qa" "$SKILLS"
"$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-m-dec.glb" otterm "$M/qa" "$SKILLS"
[ -n "$THREE_LIB" ] && node "$O/ot_loadtest.mjs" "$THREE_LIB" "$HARE" "$WD/otter-ride.glb" "$WD/otter-ride-m.glb"
# 7. icon + previews
"$B" -b --factory-startup -P "$OM/ot_icon.py" -- "$M/otter-dec.glb" "$M/head-otter.webp"
"$B" -b --factory-startup -P "$OM/ot_shots.py" -- "$M/otter-dec.glb" "$M/shots" p pedal@0.4:side:900 ready@1:side:900 stand@0:front34:900 stand@0:head:700 stand@0:hands:700
echo RUN_DONE
