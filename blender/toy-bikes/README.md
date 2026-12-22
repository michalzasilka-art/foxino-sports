# Toy bikes and bike clips for Toy Trail (new MTB), 22 Dec 2026, Blender A

`sports/snow/models/mtb2/<rider>-ride.glb` and `-ride-m.glb` (foxino, rob, bear, hare): the shipped riders with all their old clips, byte for byte, on a new toy bike, plus 13 new clips. **Light rivals:** `rob-lite`, `bear-lite`, `hare-lite` (`.glb` and `-m.glb`), at most 3308 triangles with the bike. Same node names, sizes and places as `models/mtb`, so they load like the old files. `models/mtb` is untouched.

| Rider | Bike (frame / fork / accents) | Triangles close / medium / far |
|---|---|---|
| Foxino | royal blue / cream / orange | 6007 / 2457 / 1034 |
| Rob | coral / cream / sky | 6297 / 2557 / 1094 |
| Bruno | leaf green / cream / coral | 5903 / 2451 / 1032 |
| Holly | magenta / cream / violet | 6122 / 2483 / 1066 |

**Which level when (lead, 22 Dec):**

| Moment | Foxino | Rivals |
|---|---|---|
| Riding | medium (about 2500) | the light files (about 800, nothing to switch); if a full rival file is loaded: far (about 1050) |
| Menu, podium, slow-motion close-up | close (about 6000) | light files, or close with the full files |

From behind there is no visible difference between close and medium.

## Light rivals (Rob, Bruno, Holly)
The light jet ski bodies without life vests, painted new from the full MTB riders, on a light bike with painted spokes. Same 65 joints, same nodes, same 33 clips with the same keys as the full files, so the same code plays them.

| File | Body + bike = triangles | Size High / `-m` |
|---|---|---|
| `rob-lite` | 2449 + 859 = 3308 | 445 / 403 KB |
| `bear-lite` | 2449 + 792 = 3241 | 461 / 418 KB |
| `hare-lite` (Holly and the second player) | 2429 + 831 = 3260 | 470 / 431 KB |

- Loading them in mtb2.js: keep `file: 'hare-ride'` and the others as the rider's name (the two-player code and the map colours look for it) and change only the address: `models/mtb2/${cast ? file : file.replace('-ride', '-lite')}${cast ? MOB : '-m'}.glb`.
- The bike meshes are called `<node>_LITE` and are always visible: no levels to switch (the `_LOD` line below simply finds nothing).
- `HeadGlow` is an empty node here, so code that hides it still works. No face keys.
- Foxino full plus three light rivals: about 3.3 MB to download on High, 2.3 MB on Low.

## Nodes
`mtb_bike > frame, fork_bars > wheel_front, wheel_rear, crank > pedal_L, pedal_R` as before. The meshes are children: `<node>_LOD0`, `<node>_LOD1`, and `mtb_bike_LOD2` (the far bike in one piece: its wheels don't turn). **The code must show exactly one level.** `HeadGlow` (material M_ToyGlow, over the head lamp) stays hidden except in a dark place such as the hollow tree. Materials `M_Toy`, `M_ToyGlow`: `applyToy(root)` finds them by name. Vertex colours, no pictures.

    const lod = (l) => sc.traverse((o) => { const m = /_LOD(\d)$/.exec(o.name); if (m) o.visible = +m[1] === l; });   // 0 = menu, podium, close-ups; 1 = Foxino riding; 2 = full rivals riding
    sc.getObjectByName('HeadGlow').visible = false;

## New clips
| Clip | Length | Use |
|---|---|---|
| `carve_left`, `carve_right` | 2 s loop | held bend: outer foot down, inner knee out, bike leaned 8 degrees more than he (Holly 5), head looks into the bend. **Mixed** with whatever runs, by the lean |
| `pump_roll` | 0.5 s loop | one roller: time 0 = on top (deep), 0.25 s = in the dip (long arms and legs). Set its time from the place on the trail |
| `land_deep` | 0.7 s once | first contact with long legs, deepest at 0.12 s, a little too high at 0.35 s, then exactly `ready` at time 0. Chest and head come later than the hips |
| `crouch` | 2 s loop | the wind-up on the ramp: deep and still |
| `cruise` | 2 s loop | **sitting straight** while riding: the normal clip between things to do. `ready` and then `crouch` come before a jump |
| `pedal_sit` | 0.8 s loop | sitting straight and pedalling (cranks level at time 0) |
| `tuck_low` | 1 s loop | the fast tuck, on the same hand and foot places |
| `land_drop` | 0.6 s once | off a root: both wheels hit hard, very deep at once, quickly back to `ready` |
| `hang` | 3 s loop | the slow-motion question pose: bike laid to the side, he looks ahead, small slow movements. Starts from the tricks (fade 0.2 s or more). Good to hold for 9 s. When he is right, start the trick from its beginning with a fade of 0.15 s (table top, no-hander and superman start within 12 mm of the seat of `hang`, the 360 and the backflip within 65 mm: the fade hides it) |
| `wipeout_air` | 0.5 s once | wrong or late: he loses the bike in the air, arms wheel. Starts exactly from the first pose of the tricks |
| `wipeout_fall` | 2.2 s once | the funny fall, see below. Ends exactly in `ready` at time 0 |
| `spring` | 0.24 s once | from `crouch` up into exactly the first pose of the old tricks. Start it 0.24 s before the lip; at the lip the trick follows with a fade of 0.03 to 0.05 s |

    // every frame, after the lean is known (+ lean = right, as in mtb2.js)
    st.cv += (cl(-st.lean / .38, -1, 1) - st.cv) * ease(6, dt); const l = Math.max(0, st.cv), r = Math.max(0, -st.cv), w = l + r;     // (a touch later than the lean: that is the overlap)
    for (const n in acts) acts[n].weight = 1 - w; acts.carve_left.weight = l; acts.carve_right.weight = r;                              // (both carve actions play all the time; the cross-fades of the others go on working)
    // jump: play('crouch', .3) from the ramp's foot, play('spring', .05) at (lip - s) / v < .24, the trick at the lip, play('land_deep', .06) at touch-down
    R.steer(10 * Math.PI / 180 * (l - r) + wobble);          // the hands follow exactly THIS fork angle, no other steering while w > 0
    // rollers: play('pump_roll', .2, 0), then each frame
    acts.pump_roll.time = (((s - f.s0 - 2.75) / 5.5) % 1 + 1) % 1 * .5;

## The fall
    // question wrong or late, still in the air: `left` = seconds until he touches the ground
    play('wipeout_air', .12); acts.wipeout_air.timeScale = .5 / left;      // (0.25 to 0.9 s all look fine)
    // at touch-down, with a fade of 0.03 s at most:
    play('wipeout_fall', .03);                                             // 2.2 s, root on the ground, st.wob = 0, no lean, no fork turn, no smile()
- Times in `wipeout_fall`: 0 s first bump on his bottom, then a somersault; **0.58 s** he sits (big dust, big sound), slides backwards facing the camera; 0.7 to 1.5 s he sits, surprised face, shakes his head; **1.6 s** he jumps; **1.80 s** he is back on the bike (small squash, happy sound); 2.2 s = `ready`.
- Speed of the root: about 10 m/s at touch-down, 3 at 0.7 s, 1 from 1.0 to 1.6 s, 3 at 2.2 s. All inside the clip (in game metres): he slides up to 0.6 m to the left of the root, the bike rolls up to 0.7 m to the right. Keep about 1 m free on both sides (trees, edge of the trail).
- Foxino's surprised face is a sixth face key, `Surprise`, played by the clip itself. The face code in engine.js leaves it alone, and it turns the smile off for every clip whose name starts with `wipeout`. **While a `wipeout` clip runs, `R.face.hold` must be null**: with `'open'` the two mouth shapes add up and he gets long teeth.
- The clip turns him by itself: no turning of the rider by the code (`tumble`) at the same time.
- Add `land_drop`, `wipeout_air`, `wipeout_fall` to the list of clips that play once.

## Face (Foxino)
Same five keys as on the snowboard (`MouthClosed`, `MouthSmile`, `EyesClosed`, `EyeClosedL`, `EyeClosedR`), so `E.faceRig` gives him the same looks: focused (mouth closed, the normal state), happy (`smile(1.4)`), open mouth (`face.hold = 'open'`), blinking by itself. New: `Surprise`, only in the fall.

## What mixes with what
**The bend only goes with `ready`, `cruise`, `tuck_low`, `pump_roll`, `land_deep`, `land_drop` and `crouch`** (hands and feet stay within a few millimetres of grip and pedal; with three clips at once about 1 to 1.7 cm at the worst moment). All of these also fade into each other. In all other clips let `st.cv` run to 0:
- `pedal_sit` (and the old `pedal`): the cranks turn, the bend holds them still, so feet and pedals would part. In a bend play `cruise`. Fade in and out near time 0 (after a whole turn), or fast (0.1 s).
- `takeoff`, `air`, the tricks, `tuck`, `stand`, the old `pump` and `land`: he sits in a different way there. (That is why today's cross-fade from `ready` to `takeoff` or a trick lets the hands drift about 3 cm for a moment; `spring` leads over without it.) The new `pump_roll`, `land_deep`, `cruise`, `pedal_sit` and `tuck_low` take the place of `pump`, `land`, `stand`, `pedal` and `tuck`.
- `hang`, `wipeout_air`, `wipeout_fall`: no bend, no fork turn.

The clip already leans the bike 8 degrees more, so 22 to 24 degrees from the code is enough. With `land_deep` the code's own squash can be half as strong.

## Making them again
1. `tb_build.py` (Blender, headless): shapes from `tb_bike.py` -> `bike-<rider>.glb` with colours and contact shade.
2. `tb_qa.py` (Blender, headless): blender-asset-qa per level and SEEN: rays from 26 sides, the first hit must be an outer face. (Asset QA passed a tyre and rims that were inside out; SEEN found them.)
3. `tb_clips.py <folder with <rider>-dec.glb> <rider>`: the clips, solved in `tb_move.py` (numpy, about 80 s a rider). `<rider>-dec.glb` = plain copy made with `../mtb-bike/glbio.mjs`.
   `tb_clips.py <folder> <rider> fall`: the fall on its own (`tb_fall.py`: key poses, two-bone arms and legs, lowest point of the skin kept on the ground). `tb_face.py`: Foxino's surprise.
4. `tb_lite.py` (light bikes) and `tb_light.py` (pictures for the light bodies, taken from the full riders), both Blender headless.
5. `tb_pack.py <models/mtb> <bikes> <moves> <target>`: bike and clips into copies of the old ride files (`tb_put.py`), full and light.
6. `tb_verify.py <old> <new>`: the old riders and clips unchanged, light files = same skeleton and keys. `preview/mixer.mjs`: hands and feet in the real three.js at five mixes, the joints of the fall, the face key.
7. `preview/shoot.cjs`: pictures in the game's toy material (take the heavy token first).
