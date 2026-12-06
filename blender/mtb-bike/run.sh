#!/usr/bin/env bash
# run.sh <work dir> [riders]  - the whole MTB bike pipeline (Git Bash on the PC; Blender 5.2 + node, no npm installs).
#   1. points.mjs   : the old contact points + node TRS of each ride file      -> <work>/old-<rider>.json
#   2. build_bike.py: the bikes (headless)                                       -> <work>/bike/bike-<rider>.glb, mtb-bike.blend
#   3. qa_bike.py   : blender-asset-qa on each rider's bike                       -> <work>/qa-<rider>.json
#   4. keepswap.mjs : new bike into the ride file; every non-bike byte kept     -> <work>/<rider>-ride.glb
#      (swap.mjs is the older full gltfpack re-pack: it re-encodes clips and makes sparse morphs dense; use keepswap)
#   5. keepcheck.mjs (byte identity) + semcmp.mjs + contact.mjs --cmp            -> printed
# Copy <work>/<rider>-ride.glb into sports/snow/models/mtb/ only after reading the QA and the contact table.
# Env: BL (blender.exe), GLTFPACK (gltfpack cli.js), SKILLS (~/.claude/skills), THREE_DIR (three.module.min.js + GLTFLoader.js).
set -euo pipefail
HERE="$(cygpath -m "$(cd "$(dirname "$0")" && pwd)")"; REPO="$(cygpath -m "$(cd "$HERE/../.." && pwd)")"
W="$(mkdir -p "${1:?work dir}" && cygpath -m "$(cd "$1" && pwd)")"; RIDERS="${2:-foxino rob bear hare}"; mkdir -p "$W/bike"
BL="${BL:-/c/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
SKILLS="${SKILLS:-$(cygpath -m ~/.claude/skills)}"
export MSYS_NO_PATHCONV=1
WM="$(cygpath -m "$W")"; HM="$(cygpath -m "$HERE")"
for r in $RIDERS; do node "$HERE/points.mjs" "$REPO/sports/snow/models/mtb/$r-ride.glb" "$W/old-$r.json"; done
"$BL" -b --factory-startup -P "$HM/build_bike.py" -- --points "$WM" --riders "$(echo $RIDERS | tr ' ' ',')" --glb-dir "$WM/bike" --blend "$WM/bike/mtb-bike.blend" 2>&1 | grep -E "BIKE_REPORT|Error|Traceback" || true
for r in $RIDERS; do
  "$BL" -b "$WM/bike/mtb-bike.blend" -P "$HM/qa_bike.py" -- --rider "$r" --skills "$SKILLS" --out "$WM/qa-$r.json" 2>&1 | grep -E "Error|Traceback" || true
  node -e "const j=require('$WM/qa-$r.json');console.log('QA $r pass', j.pass, 'tris', j.tris_total, JSON.stringify(j.errors), JSON.stringify(j.warnings))"
  node "$HERE/keepswap.mjs" "$REPO/sports/snow/models/mtb/$r-ride.glb" "$W/bike/bike-$r.glb" "$W/$r-ride.glb"
  node "$HERE/keepcheck.mjs" "$REPO/sports/snow/models/mtb/$r-ride.glb" "$W/$r-ride.glb" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const j=JSON.parse(s);console.log('KEEPCHECK $r ok',j.ok,'clips',j.clips,'sparse targets',j.sparseTargets,JSON.stringify(j.morphs))})"
  node "$HERE/semcmp.mjs" "$REPO/sports/snow/models/mtb/$r-ride.glb" "$W/$r-ride.glb" --skip-bike | tr -d '\n '; echo
  node "$HERE/contact.mjs" --cmp "$REPO/sports/snow/models/mtb/$r-ride.glb" "$W/$r-ride.glb" | grep WORST
done
