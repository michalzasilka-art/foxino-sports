#!/bin/sh
# sh run.sh [world] [triangles] [grid cm]     builds and packs one world
cd "$(dirname "$0")"; O="C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/wall"; mkdir -p "$O"
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P world${1:-1}.py -- "$O" ${2:-14000} ${3:-5} </dev/null 2>&1 | grep -v "^$\|Blender" ; node pack.cjs "$O" ${1:-1}
