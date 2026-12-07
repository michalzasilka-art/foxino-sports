# Penny the panda (key `panda`): MTB rider

Made by Blender Lane D (Claudee RCC) from `work/mtb-riders/tripo/panda-tripo.glb` (Tripo text-to-3D, about 5M triangles, T-pose).
`hare-ride.glb` is the template: it gives the node tree, the 20 clips and the bike.

## Files

| file | bytes | what |
|---|---|---|
| `sports/snow/models/mtb/panda-ride.glb` | 1,719,544 (pass 3) | body 5,981 tris (6,504 verts), 65 joints, 4 weights; colour 2048 jpeg + normal 2048 jpeg; meshopt + quantization |
| `sports/snow/models/mtb/panda-ride-m.glb` | 525,656 (pass 3) | the same, but the body has only its colour picture at 1024 (no normal map) |
| `sports/snow/ui/mtb/head-panda.webp` | 3,662 | 96x96, transparent, 3/4 front, helmet on |

- Node tree and names are hare's: `ride_root` > `trick` > `Armature` (65 `mixamorig:*` joints + body) and `mtb_bike` > frame, fork_bars (> wheel_front), wheel_rear, crank (> pedal_L, pedal_R).
- The body node is called `tripo_node_600fe41b-be78-4d03-a500-b58196822f17`. Its material is `PandaBody`: metallic 0, roughness 0.72, double-sided.
- The 20 clips have hare's names, lengths and key times.
- These channels are hare's, key for key: trick, mtb_bike, crank and pedal_L/pedal_R. The 18 bone channels (17 rotations plus the Hips translation) are new.
- Standing height is 0.98 m.
- **Bike scale is 1.09** (hare 0.902). It follows Penny's longer legs: her leg is 1.21 times hare's.
- The heights follow the same rule as the other ride files:
  - trick.y = 0.3 + 0.170341 x s
  - Armature.y = -trick.y
  - mtb_bike = (0, -trick.y + 0.288 x s, 0)
- **Helmet colour (sRGB, helmet top in the colour picture): `#F0BB04`.** This is the median of 186 helmet-top samples (`helmet_hex.py`). Use it for the helmet skin `ref` in mtb-helmet.js.

## The bars are lower (fork_bars geometry)
- Penny's head is large and her face sits at bar height, just like hare's. Hare's own head goes through its bars in every clip, up to 80 mm deep (see `qa/qa_hare.json`).
- Leaning her back far enough to clear the bars puts the grips out of reach. So the brief's exception is used: the bars and the top of the riser slide down the steering axis (0, 0.941, 0.337).
  - The drop is 0.12 bike units, which is 13 cm at scale 1.09.
  - Only vertices more than 0.15 up the axis from the fork_bars origin move. The riser runs 0.06 to 0.23 and the bars 0.23 to 0.28.
  - Fork legs, steerer, node TRS and every other bike part are untouched.
  - The stem is now short, and the bars still sit 6 cm above the head tube.
  - `build_glb.mjs` applies the drop, reading `bar_drop` from `params.json` through `anim.json`.
- Even with the lower bars, the spine leans back so the head and chest stay 10 mm clear of the bars, measured with spheres against the real bar vertices:
  - 0 to 13 degrees in stand, ready, cheer, spots, idle and nohander.
  - About 26 to 37 degrees in pedal, tuck, pump, air, land and backflip.
  - Up to 51 degrees in takeoff and in the 360's re-grab frames.

## Second pass: the rider on the bike, measured on the skinned surface (2026-12-06/07)
Michal asked for the riders to sit on the bike exactly. Everything is now measured on the **skinned mesh surface**, not on joints,
on every frame (30/s) of every clip where hare is on that contact, and hare is measured the same way (`surf_qa.py`, table by
`surf_table.py`, full rows in `qa/surf.json`, table in `qa/surf_table.txt`).

What changed:
- **Saddle lowered 0.035 bike units (3.8 cm) along the seat tube (0, 0.912, 0.41). Saddle geometry only**: the frame vertices with
  y > 0.10, |x| < 0.07, 0.06 < z < 0.26 (the saddle and the top of the seat post) move; no node TRS changes, the rest of the frame
  is untouched (`build_glb.mjs`, `saddle_drop` in `params.json`). Without it her legs could not reach the bottom of the stroke
  with the shorts on the saddle. The bars stay 0.12 lower, as in the first pass. Bike scale stays 1.09.
- **Seat.** The hips are solved per frame so the shorts rest on the saddle top: target -2 mm (2 mm into the cushion) on every frame
  hare is seated. Off the seat Penny rises exactly as far as hare rises above its own resting value (hare rests 11 mm into its
  saddle). No forward shift of the body toward the bars any more (that was what lifted the pelvis in trick_360, look_back...).
- **Head and bars.** The big head clears the bars by a back lean (as before) plus a head pitch back (up to 30 degrees, Neck and
  Head half each) in the frames where more lean would pull a held grip out of reach (the 360 re-grab, tabletop).
- **Hands.** The fist centre (centroid of the hand skin) goes on the grip axis, solved through the skin (IK + 4 surface
  corrections). Elbow bend plane from hare with a steady outward/back bias: no elbow flip in trick_tabletop any more.
- **Feet.** The sole lies on the pedal top (lowest sole point over the pedal face); where the crank arm would be inside the shoe the
  foot slides out along the axle.
- **Legs off the seat (tabletop, superman, takeoff).** Where hare's body is not on its saddle, one set of moves per run of frames
  (hips sideways up to 4 cm, a little higher, knees and free feet swung out) is chosen so no leg is inside the frame, crank or
  wheels; a per-frame choice (Viterbi) that pays for every change between frames and refuses a pop (> 5 cm in one frame) where
  one set cannot do it (`fit.py`, `hips_jump.py` checks the hips step per frame against hare's: no pops).

### The table (surface, mm; worst over every contact frame of all 20 clips; hare measured the same way)
| contact | Penny | hare | limit |
|---|---|---|---|
| seat: shorts above (+) / into (-) the saddle top, seated frames | -4 .. -1 (sink 3.6, gap -1.2) | -17 .. +21 | gap <= 5, sink <= 8 |
| pelvis rise off the seat over hare's own rise | 0.7 (air) except trick_superman#10: 27 (*) | 0 | <= hare |
| palm (fist centre) to the grip axis, L / R | 7.4 / 9.4 (trick_360 re-grab #7 / #28) | 56 / 57 | <= 10 |
| sole to the pedal top, L | +1.8 / -1.5 | +34 / -20 | +-5 |
| sole to the pedal top, R | +3.5 / -1.2 | +5 / -18 | +-5 |
| body in the frame (top tube / seat tube) | 10.8 (trick_tabletop#11 left shin), 11 (superman, right foot) | 19.2 | <= 10 |
| body in the crank | 3.6 (superman#31 right toe) | 4.2 | <= 10 |
| body in the wheels | 0 | 19.9 | |
| head / chest in the bars | 0 (closest 1.5 clear) | 11.9 | 0 |

(*) superman#10 (hare off its seat, legs kicking back): the pelvis joint is where hare's is (joint table: superman Hips to saddle
98.7 vs hare 105.5); the surface number rises because the thighs swing out of the frame and no longer hang over the saddle.

Per clip (seat range on seated frames, worst palms, frame, crank; hare's in the right half): `qa/surf_table.txt`. Every seated clip
sits at -4 .. -1 mm; palms are 0 in every clip except trick_360 (7 / 9) and tabletop (6 / 8).

Pelvis joint (Hips to saddle top, `contact_table.mjs`, the numbers the brief quoted): trick_360 99 vs hare 89 (first pass 181),
trick_tabletop 127 vs 109 (the sideways hip move of the tabletop), look_back 99 vs 101, takeoff 112 vs 110, land 99 vs 105,
tuck 99 vs 84, pedal 104 vs 101, stand 99 vs 105.

Mesh check the other way round (`qa_ride.py`: bike vertices inside the body, every 2nd frame, `qa/qa_panda.json`):
- 0 elbow or knee flips, 0 knees backwards (trick_tabletop's right-elbow flip is gone).
- frame in the body: trick_tabletop 11.8 mm (left thigh, 2 frames as the bike swings under her), wobble 3.4; every other clip 0.
  Hare: 19 to 39 mm in every clip, fork/bars 49 to 79 mm.
- saddle sides inside the inner thighs while seated ("sink"): 5 to 8 mm in most clips, wobble 15, trick_tabletop 26 (hare 21 to 37).
  The shorts themselves rest on the saddle top (the table above).

Not fully met: on 1 to 2 frames of trick_tabletop and trick_superman a shin or foot is 10.7 to 11.8 mm into the frame (limit 10),
where the bike swings under her; hare has 19 to 39 mm there.

## How to rebuild (all headless: `blender -b ...`; node for the .mjs)
1. Decode the Tripo GLB: `node blender/mtb-ready/decode.mjs panda-tripo.glb panda_dec.glb`. Then run `prep_hi.py panda_dec.glb panda_hi.blend`: feet on z=0, plus ortho views.
2. Run `lo_mesh.py`, which welds at 2e-5 and decimates to 250k (PandaS1). Then run `lo_mesh2.py -- panda_lo.blend panda_lo2.blend 2150 720 3950 6000`.
   - That last step does region decimation in edit mode: head 2,150, hands 720, rest 3,950, then 6,000 total, then triangulate.
3. Run `bake.py -- panda_lo2.blend panda_baked.blend <dir> 2048 2048`.
   - It does a smart UV project; face islands are scaled x2 and head islands x1.5.
   - It bakes Cycles DIFFUSE colour and a tangent normal from PandaHi, with cage 0.012 and margin 16.
   - Then `make_jpg.py -- <dir> 2048 88` writes `panda_color.jpg`, `panda_color_1024.jpg` and `panda_normal.jpg`.
4. Run `blender -b panda_baked.blend -P rig.py -- hare_dec.glb out/`. This places the joints by hand, rotates the rest frames onto hare's, and does bind_mesh proxy weights + nearest fill (top 4). It writes `rig.json` and `mesh.json` + `mesh_*.bin`.
5. Run `clean_body.py -- out/`. It drops 19 hidden triangles that z-fight (one layer of a doubled sheet), which gives 5,981 tris.
6. Run `fit.py -- hare_dec.glb hare_points.json out/rig.json params.json out/anim.json`. It retargets the 20 clips and fits Penny to the bike frame by frame.
   - `hare_points.json` holds the bike contact points from `mtb-bike/points.mjs` on hare-ride.glb.
   - Rerunning it gives the same keys bit for bit (checked).
   - Second pass: `node extract_rig.mjs panda-ride.glb panda-ride-m.glb out/` rebuilds `rig.json`, `mesh.json` + `mesh_*.bin` and
     the pictures from the committed GLBs (no .blend needed); `surf.py` holds the surface measures (seat, fist centre to grip axis,
     sole to pedal top, head to bars, body in a part, part in the body) that `fit.py` and `surf_qa.py` share. The full fit takes
     about 25 minutes (the off-seat leg search in trick_tabletop alone about 5).
7. Run `node build_glb.mjs sports/snow/models/mtb/hare-ride.glb out/ panda-ride.glb`, and again with `--light` for panda-ride-m.glb.
   - It packs with gltfpack `-cc -kn -km -ke -vt 14`.
   - 14-bit texcoords are used because the default 12 bits collapse a few sliver triangles to zero UV area.
8. Checks:
   - `qa_all.sh <tmp> params.json` runs fit, build, decode, `qa_ride.py`, `contact_table.mjs`, `surf_qa.py` + `surf_table.py`
     and `hips_jump.py`. With `QA_CLIPS=a,b` it refits only those clips into a copy of `<tmp>/anim_base.json`.
   - `assetqa.py` runs blender-asset-qa on the posed rider + bike.
   - `loadtest_all.mjs <penalty/lib> hare-ride.glb panda-ride.glb panda-ride-m.glb` loads the files in three.js.
   - `prev.py` makes the previews, `icon.py` the head icon, `zf_find.py` finds z-fighting in poses, `strip.py` makes clip strips.

How the fit works (`fit.py`; first pass, see the second pass section for what changed: seat, hands, feet, head pitch, off-seat legs):
- **Retarget.** Every joint gets hare's local rotation. Penny's rest frames are hare's frames turned onto her bone directions, so the world bone directions match hare's.
- **Pelvis.** Hare's Hips relative to its saddle top, in the bike's frame, is mapped onto Penny's bike, with `seat_dy` -0.050.
  - If her legs cannot reach the pedals (legs capped at 0.95), the hips move toward the pedals.
- **Spine lean.** The lean is the least back-lean that keeps the head and chest 10 mm off the bars. It is smoothed with a window of 4 frames, and loops wrap.
- **Body shift.** When a grip is still out of reach, the pelvis shifts toward the bars, up to 10 cm, only as much as needed.
- **Hands.** The palm (halfway from the wrist to the middle knuckle) goes on the grip centre + 1 cm wherever hare's palm is on its grip. Elsewhere it follows hare's path relative to the shoulder, scaled by the arm ratio of 1.24.
- **Feet.** The ToeBase goes over the pedal top with the sole flat on the pedal, wherever hare's foot is on its pedal. Elsewhere it follows hare's path scaled by the leg ratio of 1.21.
- **IK.** Two-bone IK with hare's bend plane, plus a steady outward and backward bias for the elbows.

## First pass numbers (superseded by the second pass above; joints, worst over every contact frame of all 20 clips, `contact_table.mjs` = `mtb-bike/contact.mjs` on both files, 30 samples/s)
Contact frames are hare's:
- A hand counts where hare's palm is within 35 mm of its grip.
- A foot counts where hare's ToeBase is within 75 mm of its pedal top.
- The seat counts where hare's Hips is within 115 mm of its saddle top.

| contact | panda | hare | worst (panda - hare) on one frame |
|---|---|---|---|
| hand L (palm to grip centre) | 14.8 mm | 33.5 mm | -8.4 mm |
| hand R | 11.5 mm | 34.7 mm | -9.6 mm |
| foot L (ToeBase to pedal top) | 26.1 mm | 74.3 mm | +0.7 mm |
| foot R | 26.1 mm | 58.7 mm | -5.4 mm |
| pelvis (Hips to saddle top) | 181.0 mm (trick_360) | 113.6 mm | +91.6 mm (trick_360) |

- **Hands.** The palm sits 10 mm off the grip centre in every clip. The exceptions are a few re-grab frames of trick_360 (11.5 to 14.8 mm).
- **Feet.** 26 mm is the height of Penny's ToeBase joint above her sole, and the sole lies flat on the pedal top. Hare's measures 58 mm.
- **Pelvis.** The Hips joint sits about 10 cm above the saddle top in both rigs, so this distance is never under 1.5 cm for either rider.
  - In the seated clips Penny matches hare within a few mm. Examples: stand 98 vs 105, pedal 107 vs 101, pump 99 vs 101, ready 92 vs 114, idle 98 vs 105, wobble 102 vs 101.
  - The biggest exceptions:
    - trick_360: 181 vs 89.
    - trick_tabletop: 131 vs 109.
    - look_back: 123 vs 101.
    - takeoff: 121 vs 110.
    - land: 113 vs 105.
    - tuck: 95 vs 84.
  - These are frames where the body shifts toward the bars to keep the hands on the grips while the big head leans back. Per clip: `qa/contact.json`.
- **Seat surface gap** (saddle top to the body surface, `qa_ride.py`):
  - stand 44 to 48 mm (hare 36 to 42).
  - pedal 35 to 51 (hare 2 to 41).
  - ready 28 to 45 (hare 29 to 31).

## First pass body-in-bike, flips (superseded; `qa_ride.py`, every frame of every clip; `qa/qa_panda.json`, `qa/qa_hare.json`)
- **Head, neck or chest through the bars: 0 frames.** Hare has this in every clip, up to 80 mm.
- Grip and pedal wraps are expected and are not counted. These are bar ends inside the closed hand or wrist (up to 16 mm) and pedals under the sole.
- The pelvis sinks up to 52 mm into the saddle (hare up to 42 mm).
- What is left. Hare has 18 to 39 mm of feet or thighs in the frame or crank in every clip.

  | clip | depth | where |
  |---|---|---|
  | trick_360 | 32 mm | thighs in the top tube while the body is shifted toward the bars |
  | takeoff | 27 mm | thigh and hips at the saddle nose |
  | trick_tabletop | 19 mm | right foot in the crank arm; left thigh in the frame (17 mm) |
  | trick_superman | 19 mm | right foot in the frame |
  | air | 14 mm | hips in the saddle |
  | pedal | 10 mm | right thigh at the saddle |
  | others | 0 to 6 mm | |

- **Knees** never point backwards.
- **Elbows.** One flag: in trick_tabletop the right arm swings through straight (bend 46, 27, then 4 degrees over 2 frames, as hare lets go of the bar). Hare does the same in one frame (66 to 0 degrees).

## Checks
- **blender-asset-qa** (`assetqa.py`, posed rider + bike at stand@0, ready@30, pedal@12 = pedal mid): the body has no errors. Each item left was looked at:
  - Bike parts: "no UV map" and duplicate verts. This is hare's bike, unchanged (flat vertex-colour material); hare's file gives the same.
  - Body: "duplicate verts" (2,829). These are glTF vertex splits at UV seams.
  - Body: 29 back-to-back face pairs. These are thin two-sided sheets (ear and strap edges), and both sides are seen.
  - The pose-only z-fights were also cleared in pump@15 and tuck@15 (`zf_find.py`).
  - Second pass: the same result (body 0 errors, the same two body warnings; the bike's "no UV map" errors are hare's bike),
    `qa/panda-assetqa.json`. Triangles: body 5,981 + bike 2,028 = 8,009.
- **three.js** (`loadtest_all.mjs`): both files load with GLTFLoader + MeshoptDecoder.
  - 20 clips, with the same names, durations and track lists as hare.
  - All bones finite in every clip.
  - 1 skinned mesh, 65 joints, 4 weights per vertex.
  - All of hare's nodes are present; bike scale 1.09. (Second pass: both files again LOAD OK, 20 clips, 65 joints.)
- **Previews** (`previews/`):
  - `panda_side_pedal.jpg`, `panda_side_ready.jpg`, `panda_front34.jpg` (stand@0), `panda_head.jpg`, `panda_chase_9x16.jpg`.
  - `panda_sheet.jpg`: the 20 clips at mid-time, in the order in `panda_sheet.txt`. `hare_sheet_same_camera.jpg` is hare with the same cameras.
  - `panda_icon_384.png`: the head icon before scaling.
  - Second pass close-ups (seat from the side, left hand on its grip, left foot on its pedal): `panda_close_pedal.jpg` (pedal
    mid-stroke), `panda_close_trick_360.jpg` (re-grab frame 7), `panda_close_trick_tabletop.jpg` (frame 11, bike under her),
    and `hare_close_pedal_same_camera.jpg`. Side views, sheet, front, head and chase were rendered again from the new file.

## Pass 3: no leg in the bike (2026-12-07)
Brief: `work/mtb-riders/BRIEF-P3.md`. Goal: no body part more than 5 mm into the bike on any 30 fps frame of any clip,
contacts kept, limb speeds within hare + 15 % with no one-frame pops, smooth whole-window offsets only.

### The measure (`qa_p3.py` + `p3m.py`, table `p3_table.py`; driver `qa3_all.sh <tmp> <anim.json> [clips]`)
- Every frame at 30 fps of every clip, on the skinned body surface against the bike's triangles (ray parity), both ways
  (body vertex inside a part, bike vertex inside the body). Not counted: the grip region (6-7 cm) inside a holding hand,
  the sole on its own pedal up to 3 mm, the shorts into the saddle top up to 8 mm while hare is seated.
- Hare measured by the same script: `qa/p3_hare.json`; Penny: `qa/p3_panda.json`; pass 2 under the same measure:
  `qa/p3_pass2.json`, `qa/table_pass2.txt`; pass 3: `qa/table_pass3.txt`.
- A measure fix found on the way: both grips lie on one axis line, so the nearest grip must be chosen by full distance
  (along the axis too). With the old choice the left thumb near the brake lever read as a 5-7 mm clash and the palm as
  missing (that also made the "402 mm slides").
- Limits are hare-relative where hare's own animation leaves its contact: palm <= 5 mm plus however far hare's palm is
  from its usual grip distance on that frame (grab / release frames); sole <= 3 mm plus hare's own sole gap on that frame
  (hare lifts first); hand slide along its grip <= 15 mm plus hare's own slide (trick_360: hare slides 20-30 mm as it lets
  go and re-grabs); loop close <= hare's + 0.25 deg (the measure is bike-relative and hare's bike keys are 0.6-0.9 deg off
  between the first and last key; Penny's own keys close within 0.06 deg).
- "Hand skin into the rubber" (gin) is a note, not a limit: the panda paw is a thin mitten closed to hare's finger curl, so
  its inner skin sits 14-15 mm into the rubber (hare itself 7-11 mm, also over the brief's 2 mm). Unchanged since pass 2.

### The method (`refine.py` on top of `fit.py`'s pass-2 solve; no one-key fixes)
- Per clip, offsets on control frames every 6 frames (trick_tabletop every 3), eased between them with smoothstep, so
  every change spreads over 6+ frames (trick_tabletop: 3+ frames): hips back `dx`, up `dz`, sideways `dl`, knee spread `ksL`/`ksR`, hand lift
  `huL`/`huR`, back lean `lean`. Coordinate search over them with a penalty: body in bike over 4 mm, seat gap / sink,
  fist off the grip axis over 5 mm, sole gap, head clearance, and the limb speeds and their 2nd differences against
  hare's peaks (x 1.10 + 0.3 deg, weight `speed_w`) with a small regularisation. First one whole-clip `dx`/`dz` move
  (the seated crotch / saddle-side clash every seated clip had, 9 mm in pass 2).
- Contact weights (`eased_blend`): a release starts `ramp_early` frames before hare's last contact frame and eases over 6
  more; a grab ends on hare's first contact frame after a 6-frame ease; hare's flags with gaps of 1-2 frames are closed.
- Hands: the fist correction and the elbow pole are measured once per frame and eased over +-3 / +-4 frames (no per-frame
  twitch); a free hand blends from the IK arm to hare's own arm (FK, slerp by the contact weight) with hare's bend plane on
  the free side; the forearm keeps hare's roll (`fa_twist`). Grab / release bump: the hand comes off and onto the grip from
  above (`grab_lift`), the foot off and onto the pedal from above (`foot_lift` 3 cm at mid-blend).
- New in `fit.py` for trick_tabletop, `hinge_roll`: the upper arm's roll is set from the elbow's hinge (the eased pole), not
  inherited from hare's arm. As the bike throws under her, hare's shoulder sweeps past its right grip and hare's upper-arm
  roll turns about 110 deg in one frame; the IK's shortest swing on top of it carried that into a still arm (RightArm 121-157
  deg/frame in pass 2, hare 69). With the hinge roll: 59 (elbow and hand positions unchanged, only the roll).
- The arm-shift pre-pass (hips toward the bars when a grip is out of reach) is off in the final runs: in trick_360 and
  trick_tabletop it moved the hips 6-8 cm and pushed the thighs into the top tube.
- **trick_tabletop, the brief's last resort, used: the bike's sideways throw is cut to 85 % of hare's** (`throw` 0.85: the
  mtb_bike rotation is slerped from its first key by 0.85 on every key; same keys, same timing; `build_glb.mjs` replaces
  that one channel, all of hare's other channels are kept).

### Runs (params in `p3/`, rebuild with `p3/p3_recipe.sh <tmp>` then `qa3_all.sh <tmp> <tmp>/out/anim.json`)
| clips | params | what differs from `params3.json` |
|---|---|---|
| stand, idle_start, tuck, air, ready, pedal, pump, takeoff, land, trick_backflip, cheer, spot_left, spot_right, trick_nohander | `params3.json` | (base) |
| look_back | `params3l2.json` | no lean offsets, speed weight 30, seeded dx -8 / dz +6 mm |
| bush_land | `params3b3.json` | release starts on hare's last contact frame (ramp_early 0) |
| wobble | `params3w2.json` | speed weight 30 at hare x 1.0, seat gap target 2 mm |
| trick_360 | `params3n2.json` | no arm shift, release 1 frame early, speed weight 30 |
| trick_superman | `params3s2.json` | release on hare's last contact frame, speed weight 60, seat gap target 2 mm |
| trick_tabletop | `params3tt.json` | throw 0.85, hinge roll, no arm shift, knee spread up to 6, controls every 3 frames, release 1 frame early, seeded from a grid probe + an earlier run |

### Results (`qa/table_pass3.txt`; pass 2 measured the same way in `qa/table_pass2.txt`, hare in `qa/p3_hare.json`)
Body in bike, worst frame of the clip (mm; limit 5). Seat = shorts over the saddle top on hare's seated frames (mm, min..max).
| clip | pass 2 | pass 3 | where (pass 3) | hare | seat pass 2 | seat pass 3 |
|---|---|---|---|---|---|---|
| stand | 9.3 | 3.9 | Hips over the top tube | 45.0 | -6..-5 | 3..4 |
| pedal | 12.2 | 3.9 | RightUpLeg | 79.6 | -8..-4 | -4..5 |
| tuck | 9.4 | 4.0 | Hips | 74.4 | -6..-4 | -4..4 |
| pump | 9.3 | 2.2 | RightUpLeg | 75.9 | -6..-4 | -2..0 |
| takeoff | 14.0 | 1.8 | LeftUpLeg | 79.7 | -6..-3 | -6..3 |
| air | 2.4 | 3.5 | RightUpLeg | 67.0 | - | - |
| land | 9.2 | 4.0 | RightUpLeg | 79.3 | -6..-5 | -6..3 |
| trick_tabletop | 33.3 | **11.2** | LeftUpLeg into the top tube, f25 | 52.2 | -33..0 | -8..3 |
| trick_nohander | 9.1 | 3.9 | Hips | 37.0 | -6 | 3 |
| trick_superman | 11.3 (right foot in the crank) | 4.3 | RightUpLeg | 49.4 | -6 | -4..2 |
| trick_360 | 14.6 (palm) | 4.0 | the bars in RightHandIndex3 | 79.7 | -5 | 4 |
| trick_backflip | 8.9 | 3.0 | RightUpLeg | 80.0 | -5 | 4 |
| wobble | 15.4 | 3.5 | RightUpLeg | 60.4 | -15..-3 | -4..2 |
| bush_land | 9.0 | 3.7 | RightUpLeg | 46.0 | -7..0 | -4..1 |
| cheer | 9.0 | 3.5 | Hips | 42.4 | -5 | 3..5 |
| idle_start | 9.1 | 3.2 | RightUpLeg | 37.1 | -6 | 3 |
| spot_left | 9.0 | 3.1 | RightUpLeg | 48.4 | -5 | 4 |
| spot_right | 9.0 | 3.9 | RightUpLeg | 45.7 | -5 | -4 |
| look_back | 9.0 | 3.7 | RightUpLeg | 50.0 | -5 | 4 |
| ready | 2.4 | 2.3 | RightUpLeg | 22.2 | -3..0 | -2..0 |

- Contacts: soles 1.3-1.8 mm off the pedal top on every clip but trick_tabletop R 3.5 (a landing frame, 0.5 over);
  palms within 5 mm of the rubber on every hand frame (trick_360 re-grab now 9.5 / 11.9 at the frames where hare's own paw
  rolls off its grip, inside the allowance; pass 2 was 11.5-14.8 on the gripped frames).
- Speeds (peak deg/frame arms / legs / spine, hare in brackets): every clip within hare x 1.15 except look_back arms 6.3
  (4.7, a 1.6 deg/frame head-turn arm) and trick_tabletop legs 19.7 (16.1). trick_tabletop arms 58 (hare 69; pass 2 148).
- Flips: none. Loops: the looping clips close within 0.5-0.8 deg (bike-relative, hare's own keys 0.6-0.9).

### Checks
- blender-asset-qa (`qa/panda-assetqa.json`, stand / pedal / ready poses): the body has no errors; the 7 errors are "no UV map"
  on hare's unchanged bike parts and the warnings (duplicate verts, 29 back-to-back face pairs) are the same as pass 2.
- three.js load test (`qa/loadtest_p3.txt`): both files LOAD OK, 20 clips, 1 skinned mesh, 65 joints, body 5,981 tris,
  bikeScale 1.09. Bike 2,028 tris: 8,009 in all.
- Previews: the standard set in `previews/`; `previews/p3/closeup_<clip>.jpg` (5 tiles: pass 2 worst frame side, pass 3 the
  same frame side, pass 2 low, pass 3 low, pass 3's own worst frame side; camera 0.42 m from the leg) for trick_tabletop,
  trick_superman, wobble, trick_360, takeoff, pedal, stand, look_back; `previews/p3/strip_trick_{tabletop,superman}_{side,top}.jpg`
  (8 frames, pass 2 top row, pass 3 bottom row).

### Not met, and why
- **trick_tabletop 11.2 mm** (LeftUpLeg into the top tube at f25, the bike at full throw; hare 52 mm). A grid probe over hips
  back / up / sideways and knee spread on the worst frames found no pose under 7-10 mm at f10 and f25-27 that keeps both
  hands on the grips and both feet on the pedals: the thrown top tube sits between the thighs. Below that only a deeper
  throw cut would help (the brief's last resort was spent at 85 %). The seat touches -8 mm (the sink limit) on that frame.
- trick_tabletop legs: speed 19.7 vs 16.1 x 1.15 and d2 20.4 vs 4.6 (LeftLeg f29-30, the landing: the left leg is at its
  reach cap 0.95 while the bike swings back, so the knee straightens and bends again in 2 frames). Sole R 3.5 mm there.
- trick_superman d2 arms 45 / legs 29 / spine 3.4 vs hare 40 / 28 / 2.8; trick_360 d2 arms 25 / spine 4.9 vs 21 / 3.9 and the
  re-grab slide 27 / 35 mm vs 26 / 34 allowed; look_back arm speed 6.3 vs 5.4 and d2 4.6 vs 2.4; idle_start d2 arms 0.8 vs 0.
  These are the eased grab / release blends (5-6 frames) on top of hare's own fast moves, 1-5 deg over hare's peak.
- Hand skin into the rubber 14.5-15.5 mm on every clip (hare 7-11): the mitten paw, unchanged since pass 2 (a note).
