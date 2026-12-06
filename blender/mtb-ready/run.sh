#!/bin/bash
# run.sh <models_mtb_dir> <work_dir> [rider...]
# The clip-injection step: for each rider, decode the CURRENT <rider>-ride.glb, bake `ready` on it,
# inject it into the current file (everything else stays byte-identical), verify, then QA + previews + asset-qa.
# Writes the new GLBs to <work_dir>/out/; copy them over the repo files after checking the logs.
set -e
S="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
M="$1"; WD="$2"; shift 2
RIDERS="${@:-rob bear hare}"
B="${BLENDER_EXE:-C:/Program Files/Blender Foundation/Blender 5.2/blender.exe}"
K="${SKILLS_DIR:-$(cygpath -m ~/.claude/skills)}"
mkdir -p "$WD/dec" "$WD/bake" "$WD/out" "$WD/qa"
for r in $RIDERS; do
  case $r in bear) f=bear;; hare) f=hare;; rob) f=rob;; *) echo "unknown rider $r"; exit 1;; esac
  node "$S/decode.mjs" "$M/$f-ride.glb" "$WD/dec/$r.glb"
  "$B" -b --factory-startup -P "$S/rd_build.py" -- "$WD/dec/$r.glb" "$S/params.json" $r "$WD/bake/$r.json" 2>&1 | grep -E "RD_BAKE|Error"
  node "$S/inject.mjs" "$M/$f-ride.glb" "$WD/bake/$r.json" "$WD/out/$f-ride.glb"
  node "$S/verify.mjs" "$M/$f-ride.glb" "$WD/out/$f-ride.glb"
  node "$S/decode.mjs" "$WD/out/$f-ride.glb" "$WD/dec/${r}_out.glb"
done
for r in $RIDERS; do
  ( "$B" -b --factory-startup -P "$S/rd_qa_run.py" -- "$WD/dec/${r}_out.glb" $r "$WD/qa" 2>&1 | grep -E "^QA (ready|stand)|RD_QA|Error" ;
    "$B" -b --factory-startup -P "$S/rd_assetqa.py" -- "$WD/dec/${r}_out.glb" $r "$WD/qa" "$K" 2>&1 | grep -E "ASSETQA|Error" ) &
done
wait
# three.js GLTFLoader + MeshoptDecoder load test (THREE_LIB = a folder with three.module.min.js, GLTFLoader.js,
# BufferGeometryUtils.js, meshopt_decoder.module.js, e.g. the site's adventures/lib)
if [ -n "$THREE_LIB" ]; then
  files=(); for r in $RIDERS; do files+=("$WD/out/$r-ride.glb"); done
  node "$S/loadtest.mjs" "$THREE_LIB" "${files[@]}"
fi
