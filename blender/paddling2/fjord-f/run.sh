#!/bin/sh
# sh run.sh land R8 R9    one or two pieces for a test (30 s on one core, no queue)        sh run.sh land    all 24 on four cores, through the queue for heavy jobs        sh run.sh far
cd "$(dirname "$0")"; HV="C:/Users/micha/Pictures/Claude Folder/Main Session/night/tools/heavy.cjs"; R=${ROLE:-BF}; O="${OUT:-C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/fj}"; mkdir -p "$O"; N=$1; shift
B() { "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $N.py -- "$O" $@ </dev/null 2>&1 | grep -v "^$\|^Blender\|^GLB"; }
if [ $# -eq 0 ]; then node "$HV" take $R || exit 1; trap 'node "$HV" free $R' EXIT; if [ $N = land ]; then B L0 L4 L8 R0 R4 R8 & B L1 L5 L9 R1 R5 R9 & B L2 L6 L10 R2 R6 R10 & B L3 L7 L11 R3 R7 R11 & wait; B join; else B; fi; else B $@; fi
