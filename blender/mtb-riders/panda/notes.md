# Penny the panda (key `panda`): MTB rider

Made by Blender Lane D (Claudee RCC) from `work/mtb-riders/tripo/panda-tripo.glb` (Tripo text-to-3D, about 5M triangles, T-pose).
`hare-ride.glb` is the template: it gives the node tree, the 20 clips and the bike.

## Files

| file | bytes | what |
|---|---|---|
| `sports/snow/models/mtb/panda-ride.glb` | 1,719,208 | body 5,981 tris (6,504 verts), 65 joints, 4 weights; colour 2048 jpeg + normal 2048 jpeg; meshopt + quantization |
| `sports/snow/models/mtb/panda-ride-m.glb` | 525,320 | the same, but the body has only its colour picture at 1024 (no normal map) |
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
