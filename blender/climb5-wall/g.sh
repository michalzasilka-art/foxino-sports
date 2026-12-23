#!/bin/sh
# sh g.sh "wall3 wall2" [triangles] [grid cm]     like run.sh, but in Blender G's own work folder; builds and packs one or both worlds in ONE turn of the queue
cd "$(dirname "$0")"; HV="C:/Users/micha/Pictures/Claude Folder/Main Session/night/tools/heavy.cjs"; node "$HV" take BG || exit 1; trap 'node "$HV" free BG' EXIT; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/g-tmp/wall"; mkdir -p "$O"; L=${1:-wall2}; shift
for N in $L; do S=$(echo $N | sed 's/^wall/world/'); M=$(echo $N | sed 's/\([0-9]\)$/-\1/')
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S.py -- "$O" $@ </dev/null 2>&1 | grep -v "^$\|Blender"; for m in $M $M-low; do node pack.cjs "$O" $m || node pack.cjs "$O" $m; done; done
