#!/bin/bash
# quick: build + pop check (arms/legs per-frame turn) on the cat
S="$(cd "$(dirname "$0")" && pwd)"   # this scripts folder
cd "${CAT_WORK:-/c/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp}"   # scratch folder with the intermediates
bash "$S/build.sh" | tail -1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -P "$S/s15b_pop.py" -- "$PWD/cat_dec_out.glb" "$PWD/qa/cat_pop.json" 2>&1 | grep -E "^PB|rror"
