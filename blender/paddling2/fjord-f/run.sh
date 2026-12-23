#!/bin/sh
# sh run.sh land R8 R9 join    a few pieces for a test (10 s each on one core, no queue)      sh run.sh land    all 24 in two Blenders (memory is short), through the queue for heavy jobs      sh run.sh far      sh run.sh all = land and far in one turn (5 minutes)
cd "$(dirname "$0")"; HV="C:/Users/micha/Pictures/Claude Folder/Main Session/night/tools/heavy.cjs"; R=${ROLE:-BF}; O="${OUT:-C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/fj}"; mkdir -p "$O"; N=$1; shift
B() { F=$1; shift; "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P $F.py -- "$O" $@ </dev/null 2>&1 | grep -v "^$\|^Blender\|^GLB"; }
if [ $# -gt 0 ]; then B $N $@; exit; fi
node "$HV" take $R || exit 1; trap 'node "$HV" free $R' EXIT
if [ $N != far ]; then B land L0 L1 L2 L3 L4 L5 L6 L7 L8 L9 L10 L11 & B land R0 R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 & wait; B land join; fi
if [ $N != land ]; then B far; fi
