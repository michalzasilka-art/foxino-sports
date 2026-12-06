#!/bin/bash
# rtry.sh tag : ready.json from the env, inject, QA blend, side/chase shots montage (stand | ready@0 | ready@30)
set -e; cd "$(dirname "$0")/.."; T=$1; W=$(cygpath -m "$PWD"); B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe"
"$PY" scripts/ready.py fw2/dec.glb fw2/ready_$T.json | grep -E "READY f0|worst"
node scripts/inject.cjs orig.glb fw2/dec.glb - fw2/ready_$T.json fw2/try.glb >/dev/null && node scripts/decode.cjs fw2/try.glb fw2/try_dec.glb >/dev/null
NOMERGE=1 "$B" -b --factory-startup -P scripts/prep.py -- "$W/fw2/try_dec.glb" "$W/fw2/try.blend" "$W/fw2/try_map.json" >/dev/null 2>&1
for v in side chase; do "$B" -b fw2/try.blend -P scripts/rshot.py -- "$W/shots/t_$v" $v 360 "" "stand@0;ready@0;ready@30" >/dev/null 2>&1; done
F=(); for v in side chase; do for c in stand_0 ready_0 ready_30; do F+=("$W/shots/t_${v}_$c.png"); done; done
"$B" -b --factory-startup -P scripts/mont.py -- "$W/shots/try_$T.png" 3 360 "${F[@]}" >/dev/null 2>&1; echo "$W/shots/try_$T.png"
