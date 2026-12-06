#!/bin/bash
# prev.sh <qa.blend> <out dir>: the preview pictures for the job (face states in 4 poses, ready vs stand, ready loop strip)
D=$(cd "$(dirname "$0")" && pwd); QB=$(cygpath -m "$1"); O=$(cygpath -m "$2"); B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
mkdir -p "$2/parts"
declare -A ST=([1neutral]="MouthClosed=1,EyesClosed=0.15" [2smile]="MouthClosed=1,MouthSmile=1" [3grin]="none=0" [4shut]="MouthClosed=1,EyesClosed=1" [5wink]="MouthClosed=1,MouthSmile=1,EyeClosedL=1")
J=()
for p in pedal@0 ready@15 air@15 cheer@22; do for s in 1neutral 2smile 3grin 4shut 5wink; do
  J+=("$O/parts/f_${p/@/_}_$s.png|${ST[$s]}|$p"); done; done
export B D QB
printf "%s\n" "${J[@]}" | xargs -P 3 -I{} bash -c 'IFS="|" read -r o k p <<< "{}"; "$B" -b "$QB" -P "$D/fshot.py" -- "$o" "$k" "$p" front 400 0.62 >/dev/null 2>&1; echo "$o"'
for v in side chase; do "$B" -b "$QB" -P "$D/rshot.py" -- "$O/parts/r_$v" $v 640 "MouthClosed=1,EyesClosed=0.15" "stand@0;ready@0;ready@15" >/dev/null 2>&1; done
"$B" -b "$QB" -P "$D/rshot.py" -- "$O/parts/loop" side 420 "MouthClosed=1,EyesClosed=0.15" "ready@0;ready@10;ready@20;ready@30;ready@40;ready@50" >/dev/null 2>&1
M() { "$B" -b -P "$D/mont.py" -- "$@" >/dev/null 2>&1; }
for p in pedal_0 ready_15 air_15 cheer_22; do M "$O/face_$p.png" 5 400 "$O"/parts/f_${p}_{1neutral,2smile,3grin,4shut,5wink}.png; done
M "$O/faces_all.png" 5 300 "$O"/parts/f_{pedal_0,ready_15,air_15,cheer_22}_{1neutral,2smile,3grin,4shut,5wink}.png
M "$O/ready_vs_stand_side.png" 3 640 "$O"/parts/r_side_{stand_0,ready_0,ready_15}.png
M "$O/ready_vs_stand_chase.png" 3 640 "$O"/parts/r_chase_{stand_0,ready_0,ready_15}.png
M "$O/ready_loop_strip.png" 6 420 "$O"/parts/loop_ready_{0,10,20,30,40,50}.png
ls -la "$O"
