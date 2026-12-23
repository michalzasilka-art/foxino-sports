# Rob the Robot (Penalties and Tennis)

`sports/models/rob2/rob.glb` + `rob.json`: Rob with goalkeeper gloves, 24 clips for Penalties. `rob-tennis.glb` + `rob-tennis.json`: the same Rob with his own robot hands and the joint `RacketR` in the right one, 21 clips for Tennis. 30 joints, rigid parts on ball joints, three detail levels, faces as own small meshes (`Face_*`), materials and vertex colours of the toy kit, no textures.

| File | What it does |
|---|---|
| rob_model.py | the shape, for all three levels; `glove()` and `robohand()`; `RK_AT`, `RK_R` = where the racket sits in the hand |
| rob_geo.py | tubes, shells, rounded boxes |
| rob_pose.py | a clip is a list of keys (hips, chest, head, hands, feet); the arms and legs are solved from it, 30 pictures a second. Prints a report for each clip: lowest point, arm length, fastest turn, parts that touch, racket in the body or the floor, where the strings are at the hit |
| rob_clips.py, rob_tennis.py | the clips |
| rob_build.py | `blender -b --factory-startup -P rob_build.py -- <out.glb> goal\|tennis` (`ROB_RACKET=1` adds a stand-in racket, only for pictures) |
| rob_qa.py | `blender -b --factory-startup -P rob_qa.py -- <out.glb>`: asset check of all levels |
| rob_pack.cjs | `node rob_pack.cjs <out.glb> <sports/models/rob2/name>`: packs, compares packed with built, writes glb + json |
| rob_view.cjs, rob_film.cjs | pictures and film strips in Node with the toy kit's shader sums, no graphics card needed |
| rob_pairs.cjs | every cross-fade between two clips: feet in the floor, arms in the body |

Clips with `marks` in the json: `hit {t,p}` and `toss {t,p}` (metres, from Root), `land`, `sad`, `happy`, `up` (the clip that comes after), `loopFrom`. After `sad` play `sad_up` (`tn_sad_up`), after `miss_L` play `up_L`; a plain cross-fade from sitting or lying to standing pushes a foot into the floor.

Rules that cost time: a hand that turns more than 32 degrees between two keys is cut into steps, or it snaps over; the elbow is worked out for the whole clip and smoothed; a hit has to lie on a picture of the clip (n/30), or the blend takes it away; the neck reaches deep into head and chest, three.js draws no backs.
