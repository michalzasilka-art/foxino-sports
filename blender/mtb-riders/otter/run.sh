#!/bin/bash
# run.sh - rebuild Ollie the otter's MTB ride files from the Tripo source (Git Bash on the PC).
#   WD=<scratch dir> SRC=<otter-tripo.glb> bash run.sh [all|anim]
#   all  = mesh -> bake -> rig -> anim -> pack -> QA (the bake needs the GPU; ~10 min)
#   anim = anim -> pack -> QA only (after a change to ot_anim.py; needs WD from an earlier "all")
#   p3   = pass 3 on top of the committed v150 files (the block at the end)
# Repo root = two folders up from here. Outputs land in $WD; copy the GLBs / icon into sports/snow/... yourself.
set -e
O="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$O/../../.." && pwd)"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
WD="${WD:?set WD to a scratch folder}"; mkdir -p "$WD"; M="$(cygpath -m "$WD")"; OM="$(cygpath -m "$O")"
HARE="$R/sports/snow/models/mtb/hare-ride.glb"
SKILLS="${SKILLS_DIR:-$(cygpath -m ~/.claude/skills)}"
PYTHON="${PYTHON:-/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe}"
if [ "${1:-all}" != p3 ]; then     # passes 1-2 (the pass-3 block is at the end)
if [ "${1:-all}" = all ]; then
  node "$R/blender/mtb-ready/decode.mjs" "${SRC:?set SRC to tripo/otter-tripo.glb}" "$WD/otter-raw.glb"
  node "$R/blender/mtb-ready/decode.mjs" "$HARE" "$WD/hare-raw.glb"
  node -e "import('file:///$(cygpath -m "$R")/blender/mtb-bike/glbio.mjs').then(async m=>{const d=await m.decodeGLB(process.argv[1]); m.writeDoc(d, process.argv[2]);})" "$HARE" "$WD/hare-dec.glb"
  # 0. the bike's contact surfaces (saddle slab, pedal tops, grip tubes, frame mesh) and hare's own surface fit (the
  #    contact frames and hare's numbers for the table): ot_anim.py needs both
  "$B" -b --factory-startup -P "$OM/ot_bikegeo.py" -- "$M/hare-dec.glb" "$M/bike_geo.json"
  "$B" -b --factory-startup -P "$OM/ot_surfqa.py" -- "$M/hare-dec.glb" "$M/sq_hare.json" "$M/bike_geo.json"
  # 1. high + low mesh (tail bent up, voxel remesh, weighted collapse to ~5.4k, arm/leg tubes rebuilt): 5934 tris
  # the tail lifted 80 deg (clears the saddle's rear at takeoff)
  OT_TAIL_LIFT=${OT_TAIL_LIFT:-80} OT_VGF=1 "$B" -b --factory-startup -P "$OM/ot_mesh.py" -- "$M/otter-raw.glb" "$M" 5400
  # 2. UVs (the face as one island) + Cycles bakes (colour 2048 q92, normal 2048 q95, colour 1024 for -m)
  #    (first the face island's pre-bake, in its own Blender: ot_face.json)
  OT_BAKE_PRE=1 "$B" -b "$M/ot_mesh.blend" -P "$OM/ot_bake.py" -- "$M" 2048
  "$B" -b "$M/ot_mesh.blend" -P "$OM/ot_bake.py" -- "$M" 2048
  # 3. skeleton (joints_bw.json, hare's names/parents) + weights; quantization slivers collapsed: 5916 tris
  "$B" -b "$M/ot_baked.blend" -P "$OM/ot_rig.py" -- "$M" "$OM/joints_bw.json" "$OM/hare-joints.json"
fi
# 4. the 20 clips retargeted from hare + IK fit to the bike (bike scale 1.0): seat fit, knee swing, saddle clearance
#    (lift / slide back / seated lift, one-key dips held), limb pass (hands, elbows, shoes off the bike), final solve
anim() { OT_BIKEGEO="$M/bike_geo.json" OT_HARE_SQ="$M/sq_hare.json" "$B" -b --factory-startup -P "$OM/ot_anim.py" -- "$M/hare-raw.glb" "$M/hare-dec.glb" "$M/ot_body.npz" "$OM/joints_bw.json" "$M/ot_anim.json" 1.0; }
anim
# 4b. skin folds that z-fight in the asset-qa poses (shoulder creases) pushed 1.5 mm apart in ot_body (up to 3 rounds,
#     each on a plain + a packed test file); if any vertex moved, the clips are fitted again on the new body
ZN=0
for zr in 1 2 3; do
  OT_KEEP_PLAIN=1 node "$O/ot_pack.mjs" "$HARE" "$WD/ot_body.json" "$WD/ot_anim.json" "$WD/otter_color.jpg" - "$WD/zf.glb" > /dev/null
  node "$R/blender/mtb-ready/decode.mjs" "$WD/zf.glb" "$WD/zf-dec.glb" > /dev/null
  zn=$("$B" -b --factory-startup -P "$OM/ot_zfix.py" -- "$M/zf.plain.tmp.glb" "$M/zf-dec.glb" "$M" | grep '^ZFIX' | cut -d' ' -f2)
  rm -f "$WD/zf.glb" "$WD/zf-dec.glb" "$WD/zf.plain.tmp.glb"; echo "ZFIX round $zr: $zn"
  [ "${zn:-0}" = 0 ] && break; ZN=$((ZN + zn))
done
[ "$ZN" != 0 ] && anim
# 5. pack (gltfpack -cc -kn -km -ke from the npx cache, or GLTFPACK=<cli.js>)
node "$O/ot_pack.mjs" "$HARE" "$WD/ot_body.json" "$WD/ot_anim.json" "$WD/otter_color.jpg" "$WD/otter_normal.jpg" "$WD/otter-ride.glb"
node "$O/ot_pack.mjs" "$HARE" "$WD/ot_body.json" "$WD/ot_anim.json" "$WD/otter_color_1024.jpg" - "$WD/otter-ride-m.glb"
node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride.glb" "$WD/otter-dec.glb"
node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride-m.glb" "$WD/otter-m-dec.glb"
# 6. QA: the surface fit (seat / feet / hands, every frame, on hare's contact frames), body-in-bike both ways on every
#    frame (otter and hare), joint contacts vs hare, asset-qa on the posed rider + bike, three.js load of all clips
"$B" -b --factory-startup -P "$OM/ot_surfqa.py" -- "$M/otter-dec.glb" "$M/sq_otter.json" "$M/bike_geo.json" "$M/sq_hare.json"
"$B" -b --factory-startup -P "$OM/ot_inbike.py" -- "$M/otter-dec.glb" "$M/ib_otter.json"
"$B" -b --factory-startup -P "$OM/ot_inbike.py" -- "$M/hare-dec.glb" "$M/ib_hare.json"
node "$O/ot_fitcmp.mjs" "$HARE" "$WD/otter-ride.glb" "$WD/otter-contact.json"
"$B" -b --factory-startup -P "$R/blender/mtb-ready/rd_qa_run.py" -- "$M/otter-dec.glb" otter "$M/qa" 0
"$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-dec.glb" otter "$M/qa" "$SKILLS"
"$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-m-dec.glb" otterm "$M/qa" "$SKILLS"
if [ -n "$THREE_LIB" ]; then node "$O/ot_loadtest.mjs" "$THREE_LIB" "$HARE" "$WD/otter-ride.glb" "$WD/otter-ride-m.glb"; fi
# 7. icon + previews
"$B" -b --factory-startup -P "$OM/ot_icon.py" -- "$M/otter-dec.glb" "$M/head-otter.webp"
"$B" -b --factory-startup -P "$OM/ot_shots.py" -- "$M/otter-dec.glb" "$M/shots" p pedal@0.4:side:900 ready@1:side:900 stand@0:front34:900 stand@0:head:700 stand@0:hands:700   ready@1:seat:700 pedal@0.4:feet:700 ready@1:gripR:700 ready@1:gripL:700
echo RUN_DONE
fi

# ---- pass 3 (BRIEF-P3.md): every 30 fps frame clear of the bike, hands, speeds vs hare -------------------------------
#   WD=<scratch> bash run.sh p3      (starts from the committed v150 files; ~1.5 h on 12 cores, most of it tabletop)
if [ "${1:-}" = p3 ]; then
  MTB="$R/sports/snow/models/mtb"
  dec() { node -e "import('file:///$(cygpath -m "$R")/blender/mtb-bike/glbio.mjs').then(async m=>{const d=await m.decodeGLB(process.argv[1]); m.writeDoc(d, process.argv[2]);})" "$1" "$2"; }
  # 0. inputs: v150's body / clips / textures (byte-identical pictures), hare decoded; hare's numbers (surface fit,
  #    the pass-3 measure and speeds)
  node "$O/p3_extract.mjs" "$MTB/otter-ride.glb" "$MTB/otter-ride-m.glb" "$WD/v150"
  dec "$HARE" "$WD/hare-dec.glb"
  "$B" -b --factory-startup -P "$OM/ot_bikegeo.py" -- "$M/hare-dec.glb" "$M/bike_geo.json"
  "$B" -b --factory-startup -P "$OM/ot_surfqa.py" -- "$M/hare-dec.glb" "$M/sq_hare.json" "$M/bike_geo.json"
  "$B" -b --factory-startup -P "$OM/p3_qa.py" -- "$M/hare-dec.glb" "$M/bike_geo.json" "$M/p3_hare.json"
  # 1. hands: the four fingers open 6 deg (left) / 3 deg (right), the left thumb 10 deg (its tip sank 3 mm into the grip);
  #    packed and decoded: the solves skin with these finger rest poses
  "$PYTHON" "$O/p3_fingers.py" "$WD/v150/ot_anim.json" "$WD/p3_f.json" 6 3 10 0
  node "$O/ot_pack.mjs" "$HARE" "$WD/v150/ot_body.json" "$WD/p3_f.json" "$WD/v150/otter_color_1024.jpg" - "$WD/p3_f.glb"
  dec "$WD/p3_f.glb" "$WD/p3_f-fdec.glb"
  # 2. the clips (p3_run.py: loops closed, roll flips unwrapped, body cleared of the bike with smooth window offsets,
  #    speeds smoothed toward hare, cleared again), seven Blenders at once
  run3() { local out=$1 clips=$2; shift 2
    env P3_HARE_SQ="$M/sq_hare.json" P3_HARE_QA="$M/p3_hare.json" "$@" "$B" -b --factory-startup -P "$OM/p3_run.py" --       "$M/p3_f-fdec.glb" "$M/bike_geo.json" "$M/p3_f.json" "$M/$out.json" "$clips" > "$WD/run_$out.log" 2>&1; }
  run3 g1 stand,pedal,tuck,pump,land,trick_nohander &
  run3 g2 trick_backflip,bush_land,idle_start,spot_left,spot_right &
  run3 g3 takeoff,air,look_back &
  run3 g4 wobble,ready,cheer &
  run3 g5 trick_360 P3_SPEED_MARGIN=1.0 'P3_RECIPE={"trick_360": {"spline": true, "K": 3}}' &
  run3 g6 trick_superman &
  # trick_tabletop: clear only (its speeds are measured after), a cubic B-spline of window offsets (knot every 3 frames,
  # mirror-symmetric) started from p3_tt_init.json (the smooth track stage's curves of an earlier run on the v150 file);
  # p3_tt_curves.json is the result it reached (for reference)
  run3 tt trick_tabletop P3_SPLINE_INIT="$OM/p3_tt_init.json" P3_SPLINE_K=3 P3_NO_SPEED=trick_tabletop &
  wait
  "$PYTHON" "$O/p3_merge.py" "$WD/ot_anim_p3.json" "$WD/g1.json" trick_backflip,bush_land,idle_start,spot_left,spot_right="$WD/g2.json"     takeoff,air,look_back="$WD/g3.json" wobble,ready,cheer="$WD/g4.json" trick_360="$WD/g5.json" trick_superman="$WD/g6.json"     trick_tabletop="$WD/tt.json"
  # 3. pack (colour 2048 + normal; -m colour 1024), decode
  node "$O/ot_pack.mjs" "$HARE" "$WD/v150/ot_body.json" "$WD/ot_anim_p3.json" "$WD/v150/otter_color.jpg" "$WD/v150/otter_normal.jpg" "$WD/otter-ride.glb"
  node "$O/ot_pack.mjs" "$HARE" "$WD/v150/ot_body.json" "$WD/ot_anim_p3.json" "$WD/v150/otter_color_1024.jpg" - "$WD/otter-ride-m.glb"
  node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride.glb" "$WD/otter-dec.glb"; node "$R/blender/mtb-ready/decode.mjs" "$WD/otter-ride-m.glb" "$WD/otter-m-dec.glb"
  dec "$WD/otter-ride.glb" "$WD/otter-fdec.glb"
  # 4. QA: the pass-3 measure (every frame; a clip's wrap counts when hare's loops), the surface fit, the table vs hare,
  #    asset-qa, three.js (THREE_LIB = a folder with three.module.min.js, GLTFLoader.js, BufferGeometryUtils.js,
  #    meshopt_decoder.module.js)
  P3_CYC_FROM="$M/p3_hare.json" "$B" -b --factory-startup -P "$OM/p3_qa.py" -- "$M/otter-fdec.glb" "$M/bike_geo.json" "$M/p3_otter.json"
  "$B" -b --factory-startup -P "$OM/ot_surfqa.py" -- "$M/otter-dec.glb" "$M/sq_otter.json" "$M/bike_geo.json" "$M/sq_hare.json"
  "$PYTHON" "$O/p3_table.py" "$M/p3_otter.json" "$M/p3_hare.json" "$M/sq_otter.json" "$M/sq_hare.json" "$O/qa/p3_table.md" "$O/qa/p3_table.json"
  "$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-dec.glb" otter "$M/qa" "$SKILLS"
  "$B" -b --factory-startup -P "$OM/ot_assetqa.py" -- "$M/otter-m-dec.glb" otterm "$M/qa" "$SKILLS"
  if [ -n "$THREE_LIB" ]; then node "$O/ot_loadtest.mjs" "$THREE_LIB" "$HARE" "$WD/otter-ride.glb" "$WD/otter-ride-m.glb"; fi
fi
