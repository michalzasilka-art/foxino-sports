#!/bin/bash
# p3_recipe.sh <tmp>: pass 3 from pass 2's anim (<tmp>/out/anim_p2.json = fit.py's solve with params.json) to <tmp>/out/anim.json.
# <tmp> holds hare_dec.glb (decode.mjs of hare-ride.glb), hare_points.json and out/rig.json + mesh files (extract_rig.mjs).
# Each group of clips runs refine.py with its own params (the files next to this script; see notes.md "Pass 3"), in parallel,
# then merge_anim.py puts the refined clips over pass 2's in this order. About 45 minutes on 12 cores (trick_tabletop the longest).
set -e
H="$(cd "$(dirname "$0")" && pwd -W)"; S="$H/.."; T="$1"; cd "$T"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"; PY="C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
run() { FIT_ONLY="$1" "$B" -b --factory-startup -P "$S/refine.py" -- hare_dec.glb hare_points.json out/rig.json "$H/$2" out/anim_p2.json "out/p3_$3.json" > "p3_$3.log" 2>&1; }
run stand,idle_start,tuck,air,ready params3.json a &
run pedal,pump,takeoff,land params3.json b &
run trick_backflip,cheer,spot_left,spot_right,trick_nohander params3.json c &
run look_back params3l2.json d &
run bush_land params3b3.json e &
run wobble params3w2.json f &
run trick_360 params3n2.json g &
run trick_superman params3s2.json h &
run trick_tabletop params3tt.json i &
wait
cd out; "$PY" "$S/merge_anim.py" anim_p2.json anim.json p3_a.json p3_b.json p3_c.json p3_d.json p3_e.json p3_f.json p3_g.json p3_h.json p3_i.json
