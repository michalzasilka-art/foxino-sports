#!/bin/bash
# face.sh <foxino-ride.glb (shipped, meshopt)> <workdir> : MTB Foxino face keys (MouthClosed, MouthSmile, EyesClosed, EyeClosedL/R)
# the snowrider's face scripts (foxino-adventures blender/foxino-snowrider 3fd5f76) with the MTB rider's settings in face_mtb.env
set -e
D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; W=$(cygpath -m "$(cd "$2" && pwd)"); IN=$(cygpath -m "$1")
source "$D/face_mtb.env"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
node "$D/decode.cjs" "$IN" "$W/dec.glb"                                                                                  # meshopt -> plain (quantisation kept)
"$B" -b --factory-startup -P "$D/prep.py" -- "$W/dec.glb" "$W/face_in.blend" "$W/map.json" | grep -E "PREP"                # Body in the face frame, seams merged
"$B" -b "$W/face_in.blend" -P "$D/mouth_cls.py" -- "$W/mouth_cls.json" | grep -E "INSIDE|FILL"                            # the mouth inside
"$B" -b "$W/face_in.blend" -P "$D/mouth.py" -- "$W/mouth_cls.json" "$W/anim_mouth.blend" | grep -E "CLOSED|WEIGHTS|MOUTHLINE|COPLANAR"
"$B" -b "$W/anim_mouth.blend" -P "$D/eyes.py" -- "$W/anim_face.blend" "$W/eyes_rep.json" | grep -E "REFINE|LIDS|COPLANAR|LIDBAND"
