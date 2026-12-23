#!/bin/sh
# sh run.sh wall1 [triangles] [grid cm]   |   sh run.sh foot1 ...     builds and packs one piece
cd "$(dirname "$0")"; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/wall"; mkdir -p "$O"; N=${1:-wall1}; S=$(echo $N | sed 's/^wall/world/'); shift
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $S.py -- "$O" $@ </dev/null 2>&1 | grep -v "^$\|Blender" ; node pack.cjs "$O" $(echo $N | sed 's/\([0-9]\)$/-\1/')
