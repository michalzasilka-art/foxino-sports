# Penny the panda (key `panda`): MTB rider

Made by Blender Lane D (Claudee RCC) from `work/mtb-riders/tripo/panda-tripo.glb` (Tripo text-to-3D, about 5M triangles, T-pose).
`hare-ride.glb` is the template: it gives the node tree, the 20 clips and the bike.

## Files

| file | bytes | what |
|---|---|---|
| `sports/snow/models/mtb/panda-ride.glb` | 1,721,744 | body 5,981 tris (6,504 verts), 65 joints, 4 weights; colour 2048 jpeg + normal 2048 jpeg; meshopt + quantization |
| `sports/snow/models/mtb/panda-ride-m.glb` | 527,856 | the same, but the body has only its colour picture at 1024 (no normal map) |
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
7. Run `node build_glb.mjs sports/snow/models/mtb/hare-ride.glb out/ panda-ride.glb`, and again with `--light` for panda-ride-m.glb.
   - It packs with gltfpack `-cc -kn -km -ke -vt 14`.
   - 14-bit texcoords are used because the default 12 bits collapse a few sliver triangles to zero UV area.
8. Checks:
   - `qa_all.sh` runs fit, build, `qa_ride.py` and `contact_table.mjs`.
   - `assetqa.py` runs blender-asset-qa on the posed rider + bike.
   - `loadtest_all.mjs <penalty/lib> hare-ride.glb panda-ride.glb panda-ride-m.glb` loads the files in three.js.
   - `prev.py` makes the previews, `icon.py` the head icon, `zf_find.py` finds z-fighting in poses, `strip.py` makes clip strips.

How the fit works (`fit.py`):
- **Retarget.** Every joint gets hare's local rotation. Penny's rest frames are hare's frames turned onto her bone directions, so the world bone directions match hare's.
- **Pelvis.** Hare's Hips relative to its saddle top, in the bike's frame, is mapped onto Penny's bike, with `seat_dy` -0.050.
  - If her legs cannot reach the pedals (legs capped at 0.95), the hips move toward the pedals.
- **Spine lean.** The lean is the least back-lean that keeps the head and chest 10 mm off the bars. It is smoothed with a window of 4 frames, and loops wrap.
- **Body shift.** When a grip is still out of reach, the pelvis shifts toward the bars, up to 10 cm, only as much as needed.
- **Hands.** The palm (halfway from the wrist to the middle knuckle) goes on the grip centre + 1 cm wherever hare's palm is on its grip. Elsewhere it follows hare's path relative to the shoulder, scaled by the arm ratio of 1.24.
- **Feet.** The ToeBase goes over the pedal top with the sole flat on the pedal, wherever hare's foot is on its pedal. Elsewhere it follows hare's path scaled by the leg ratio of 1.21.
- **IK.** Two-bone IK with hare's bend plane, plus a steady outward and backward bias for the elbows.

## Numbers (worst over every contact frame of all 20 clips, `contact_table.mjs` = `mtb-bike/contact.mjs` on both files, 30 samples/s)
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

## Body-in-bike, flips (`qa_ride.py`, every frame of every clip; `qa/qa_panda.json`, `qa/qa_hare.json`)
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
- **three.js** (`loadtest_all.mjs`): both files load with GLTFLoader + MeshoptDecoder.
  - 20 clips, with the same names, durations and track lists as hare.
  - All bones finite in every clip.
  - 1 skinned mesh, 65 joints, 4 weights per vertex.
  - All of hare's nodes are present; bike scale 1.09.
- **Previews** (`previews/`):
  - `panda_side_pedal.jpg`, `panda_side_ready.jpg`, `panda_front34.jpg` (stand@0), `panda_head.jpg`, `panda_chase_9x16.jpg`.
  - `panda_sheet.jpg`: the 20 clips at mid-time, in the order in `panda_sheet.txt`. `hare_sheet_same_camera.jpg` is hare with the same cameras.
  - `panda_icon_384.png`: the head icon before scaling.
