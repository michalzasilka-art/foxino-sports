#!/bin/sh
# sh g.sh wall2 [triangles] [grid cm]     like run.sh, but in Blender G's own work folder
cd "$(dirname "$0")"; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/g-tmp/wall"; mkdir -p "$O"; N=${1:-wall2}; S=$(echo $N | sed 's/^wall/world/'); shift
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S.py -- "$O" $@ </dev/null 2>&1 | grep -v "^$\|Blender" ; M=$(echo $N | sed 's/\([0-9]\)$/-\1/'); node pack.cjs "$O" $M $M-low
