# Ollie the otter: MTB class race rider (key `otter`)

Built by Blender lane C on 2026-12-06 from `Blender Lanes/work/mtb-riders/tripo/otter-tripo.glb` (Tripo, textured, T-pose,
~5M tris) for the brief `Blender Lanes/work/mtb-riders/BRIEF.md`. Template: `sports/snow/models/mtb/hare-ride.glb`.

## Files
| file | bytes | what |
|---|---|---|
| `sports/snow/models/mtb/otter-ride.glb` | 1,888,428 | full file: body colour 2048 jpeg + normal 2048 jpeg, hare's bike, 20 clips |
| `sports/snow/models/mtb/otter-ride-m.glb` | 481,724 | Low graphics: same, body colour 1024 jpeg only |
| `sports/snow/ui/mtb/head-otter.webp` | 3,494 | 96x96 icon, transparent, 3/4 front, helmet on |

- Body: one skinned mesh `otter_body`, one material `otter_body` (baseColor + normal, metallic 0, roughness 0.8),
  **5,918 triangles**, 5,066 glTF vertices, smooth shading, 65 joints (hare's names and hierarchy), 4 weights per vertex.
- Standing height 0.981 m (bind pose). Packed with gltfpack 1.3 `-cc -kn -km -ke` (meshopt + KHR_mesh_quantization);
  the named nodes' TRS are put back bit for bit after gltfpack.
- Bike: hare's bike, geometry untouched. **`mtb_bike` scale 1.0** (hare 0.902; k = 1.0 / 0.902 = 1.109), translation
  y -0.1656 so it scales about the same ground point as the rider. `fork_bars` geometry not changed.
- Node tree, clip names, durations, loop behaviour, track counts and the trick / crank / pedal / bike channels are
  hare's own (checked by ot_loadtest.mjs).
- Helmet colour in the colour picture (median over the helmet top, sRGB): **#00CCB3** (teal).

## How to rebuild
`WD=<scratch> SRC=<.../tripo/otter-tripo.glb> bash run.sh all` (Git Bash; Blender 5.2; node; the GPU for the bake).
`bash run.sh anim` reruns only animation, pack, QA and previews (needs WD from an earlier "all"). Steps:
0. `ot_bikegeo.py`: the bike's contact surfaces from hare-ride.glb (saddle-top height field, pedal tops, grip tubes,
   frame and fork_bars meshes) -> bike_geo.json; `ot_surfqa.py` on hare -> sq_hare.json (hare's contact frames and
   numbers). ot_anim.py needs both.
1. `ot_mesh.py` (`OT_VGF=1`, target 5400, tail lifted 80 deg): Tripo mesh turned to face -Y, the tail bent up and back,
   voxel remesh 3 mm, weighted collapse decimate (head/helmet, hands, elbows, knees keep more), arms and legs rebuilt
   as 8-sided ring tubes with loops at elbow, wrist and knee.
2. `ot_bake.py`: first a pre-bake in its own Blender (`OT_BAKE_PRE=1`: finds the face from the nose outward ->
   ot_face.json), then Smart UV with **the whole face as one island** (seams on its border, Angle Based unwrap,
   scaled up), Cycles bake (selected to active, cage 12 mm) of the Tripo colour and tangent normal at 2048; 1024
   colour for -m. (Pass 1's cheek seam came from an island border across the cheek.)
3. `ot_rig.py`: the 65 Mixamo joints (`joints_bw.json`), hare's parents (`hare-joints.json`); bone-heat weights, the
   tail on Hips only, the piece behind the helmet on Head, top 4 weights; quantization slivers collapsed: 5,918 tris.
4. `ot_anim.py`: retargets hare's 20 clips (rest-relative), then fits them to the bike **on the skinned surface**
   (header of ot_anim.py has the details):
   - seat: Hips height per key so the shorts' lowest point rests on the saddle-top height field (hare's seated keys);
     saddle clearance: off the saddle the hips go up, on it the rider slides back (takeoff 18 mm) or, where a slide does
     not clear, the hips go up as far as the shorts stay on the saddle (wobble 4 mm); a one-key dip of the hips is held
     to 20 mm under its neighbours (superman take-off).
   - hands: the curled fingers' hollow wraps the hexagonal grip (wrap radius 16.5 mm), the hand's skin socket moved
     onto the grip axis (at most 3 mm); grabs / let-gos widened, the wrist arcs out so fingers never cut the tube;
     hands off the grips pushed out of the bars (both ways); a forearm on the bars swings its elbow off them.
   - feet: the sole laid flat on the pedal top, ball over the axle; shoes slid outward off the chainstay, shoes coming
     off / onto the pedal pushed out of the frame; knees swing out (at most 24 deg) where thigh / shin would be in the
     frame; seated keys whose legs moved get their height solved again.
   - back sits up / chin lifts where the bars would be in the chest.
4b. `ot_zfix.py`: skin folds at the shoulders that z-fight in the asset-qa poses (same-facing skin closer than 1 mm)
   pushed 1.5 mm apart in the bind mesh (needs `OT_KEEP_PLAIN=1` on ot_pack.mjs for the pre-gltfpack file); if a
   vertex moved, step 4 runs again.
5. `ot_pack.mjs`: writes the GLB from hare-ride.glb's own file (keeps everything not listed above), then gltfpack.
6. QA: `ot_surfqa.py` (surface fit, otter and hare), `ot_inbike.py` (body in bike both ways, every frame, otter and
   hare), `ot_fitcmp.mjs` (joint contacts vs hare), `mtb-ready/rd_qa_run.py`, `ot_assetqa.py` (blender-asset-qa on the
   posed rider + bike: stand@0, ready@30, pedal@13), `ot_loadtest.mjs` (three.js).
7. `ot_icon.py` (icon) and `ot_shots.py` (previews, including the seat / feet / grip close-ups).

## Bike fit, pass 2 (measured on the skinned surface, mm)
Metrics (`ot_surfqa.py`; every frame where **hare** is on that contact; otter / hare, measured the same way):
- seat gap / sink: the shorts' lowest vertex over the saddle-top height field (gap = above, sink = below; on the
  saddle's outline the measure goes on linearly past the edge). A negative gap means always sunk.
- sole gap / sink: the shoe sole's lowest vertex over the pedal-top platform, worst of both feet.
- hand depth: the deepest finger / palm vertex inside the hexagonal grip tube, worst of both hands.
- grasp to axis: the centre of the curled hand's empty hollow (largest empty circle in the hand's cross-section,
  then a circle fit) to the grip axis, worst of both hands.
- body in bike (`ot_inbike.py`, every frame, both ways: skin inside a bike part, and bike vertices inside the closed
  skin), the worst per clip with the part and frame (anim key).

| clip | seat gap | seat sink | sole gap L/R | sole sink | hand depth | grasp to axis | body in bike, worst (otter / hare) |
|---|---|---|---|---|---|---|---|
| air | 4.0 / 5.0 | -0.8 / 4.8 | 1.1 / 2.2 | -0.9 / 2.9 | 3.5 / 11.4 | 3.4 / 23.4 | 7.8 frame:Hips f22 / 39.9 fork_bars:Head f2 |
| bush_land | 1.2 / -5.5 | -0.8 / 30.6 | 1.1 / 1.8 | -0.9 / 4.3 | 3.8 / 11.5 | 3.6 / 27.4 | 5.0 frame:Hips f28 / 39.9 fork_bars:Head f32 |
| cheer | 1.0 / -12.5 | -0.8 / 19.9 | 1.1 / 1.5 | -0.9 / 3.4 | 3.3 / 12.6 | 3.3 / 29.3 | 6.3 fork_bars:LeftHandMiddle3 f3 / 39.3 fork_bars:Head f1 |
| idle_start | 1.0 / -12.5 | -1.0 / 12.5 | 1.0 / 1.3 | -1.0 / 3.3 | 3.6 / 9.4 | 3.5 / 23.1 | 3.5 fork_bars:LeftHandMiddle2 f0 / 37.1 fork_bars:Head f17 |
| land | 1.2 / -6.7 | -0.9 / 22.5 | 1.1 / 2.2 | -0.9 / 3.7 | 4.0 / 12.2 | 3.4 / 23.3 | 4.0 fork_bars:LeftHandMiddle2 f8 / 39.7 fork_bars:Head f11 |
| look_back | 1.0 / -19.9 | -0.9 / 19.9 | 1.1 / 1.5 | -1.0 / 3.4 | 3.6 / 11.4 | 3.6 / 23.5 | 3.6 fork_bars:LeftHandMiddle2 f5 / 40.0 fork_bars:Head f3 |
| pedal | 1.3 / -2.3 | -0.8 / 27.7 | 1.1 / 5.5 | -0.9 / 6.3 | 3.9 / 12.6 | 3.4 / 23.3 | 7.3 frame:Hips f10 / 39.9 fork_bars:Head f15 |
| pump | 1.1 / -3.9 | -0.9 / 25.5 | 1.1 / 2.1 | -0.9 / 3.6 | 3.7 / 12.8 | 3.3 / 23.3 | 3.7 fork_bars:LeftHandMiddle2 f12 / 39.9 fork_bars:Head f11 |
| ready | 3.0 / 5.0 | 1.2 / 2.7 | 1.1 / 1.3 | -0.9 / 3.9 | 3.7 / 11.0 | 3.4 / 23.2 | 3.8 frame:RightUpLeg f8 / 22.2 crank:RightFoot f0 |
| spot_left | 0.9 / -19.9 | -0.9 / 19.9 | 1.1 / 1.5 | -1.0 / 3.4 | 3.7 / 11.6 | 3.5 / 31.6 | 3.7 fork_bars:LeftHandMiddle2 f7 / 39.8 fork_bars:Head f4 |
| spot_right | 0.9 / -19.9 | -0.9 / 19.9 | 1.1 / 1.5 | -1.0 / 3.4 | 3.9 / 11.8 | 3.4 / 23.3 | 3.8 fork_bars:LeftHandMiddle2 f14 / 39.5 fork_bars:Head f4 |
| stand | 1.0 / -12.9 | -0.9 / 26.9 | 1.1 / 1.7 | -0.9 / 3.5 | 3.6 / 11.7 | 3.4 / 23.3 | 3.6 fork_bars:LeftHandMiddle2 f11 / 39.8 fork_bars:Head f7 |
| takeoff | 3.8 / 4.7 | -0.8 / 28.6 | 1.1 / 2.4 | -0.9 / 3.6 | 3.8 / 13.6 | 3.3 / 23.4 | 8.2 frame:Hips f15 / 39.8 fork_bars:Head f4 |
| trick_360 | 1.2 / -13.8 | -0.8 / 13.8 | 1.1 / 1.7 | -0.9 / 3.5 | 4.0 / 12.2 | 3.8 / 23.3 | 4.0 fork_bars:LeftHandMiddle2 f5 / 39.9 fork_bars:Head f31 |
| trick_backflip | 1.0 / -16.6 | -1.0 / 16.6 | 1.1 / 1.9 | -1.0 / 3.6 | 3.6 / 10.7 | 3.3 / 23.0 | 3.7 frame:Hips f0 / 35.2 fork_bars:Head f7 |
| trick_nohander | 1.0 / -12.5 | -1.0 / 12.5 | 1.1 / 1.3 | -0.9 / 3.3 | 3.4 / 11.3 | 3.4 / 28.7 | 3.7 fork_bars:RightHandMiddle3 f7 / 37.0 fork_bars:Head f0 |
| trick_superman | 14.0 / 3.5 | -0.8 / 12.5 | 1.1 / 1.3 | -0.9 / 22.1 | 3.8 / 11.5 | 4.5 / 23.7 | 4.6 frame:Hips f8 / 39.5 fork_bars:Head f8 |
| trick_tabletop | 1.2 / -3.8 | 5.0 / 17.3 | 1.1 / 9.7 | -0.9 / 16.6 | 3.7 / 11.5 | 3.6 / 23.2 | 18.8 frame:LeftUpLeg f8 / 39.9 fork_bars:Head f4 |
| tuck | 1.0 / -16.3 | -1.0 / 24.1 | 1.1 / 2.0 | -0.8 / 3.6 | 3.7 / 12.7 | 3.3 / 23.4 | 3.7 frame:Hips f20 / 40.0 fork_bars:Head f4 |
| wobble | 3.4 / 2.3 | 1.0 / 27.4 | 1.1 / 3.2 | -0.9 / 4.9 | 3.9 / 12.0 | 3.5 / 23.3 | 8.7 frame:Hips f2 / 40.0 fork_bars:Head f18 |

Worst over all clips (otter / hare): seat gap **4.7** / 5.0 (trick_superman key 9 and 31 excepted, see below), seat
sink **5.0** / 30.6, sole gap **1.1** / 9.7, sole sink none (soles always 0.8-1.1 mm over the pedal) / 22.1, hand
depth **4.0** / 13.6, grasp to axis **4.5** / 31.6, along the grip **1.1** / 24.2. Body in bike **8.7** on every clip
but trick_tabletop (hare up to 40.0: its head and neck in the bars on nearly every clip).
Exceptions (honest):
- **trick_tabletop key 8 (and 28): the saddle's side 18.8 mm inside the left thigh** (13.5 mm the other way), and the
  left shin 10.1 mm on the down tube at key 13. Hare there: 39.1 mm. The bike is swung flat under the rider; the
  knee swing (24 deg), a lift (the shorts would leave the saddle) and a sideways shift (the saddle swaps sides between
  keys 7 and 8, 18 mm one way then 28 mm the other) were tried; none clears it without a visible jump.
- **trick_superman key 9 and 31: seat gap 14 mm** (hare 3.5 mm). Keeping the shorts on the saddle there needs the
  hips 70 mm lower for that one key (hare's hips rise fast at the take-off); held to 20 mm under the neighbours
  to stop the whole body jerking down for one frame.
- Joint metric of pass 1 (`ot_fitcmp.mjs`, palm joint to grip centre etc.) is no longer the target: with the fingers
  wrapping the grip the palm joint sits 33 mm from the grip centre (hare 20 mm); it is kept in qa/otter-contact.json.
- Motion: the fastest joint changes (2nd difference) are at most 1.4x v1 / hare in trick_tabletop (right forearm at the
  grab, from the hand push) and in the superman take-off feet (foot push off the frame); everywhere else as hare.

## QA
- blender-asset-qa (posed rider + bike, stand@0 / ready@30 / pedal@13, both files): **body clean** (no z-fight, no
  degenerate or zero-UV faces, normals consistent, no floating parts). Remaining items, all hare's bike or explained:
  - 7 x "no UV map": hare's bike parts (vertex colours, no picture), unchanged, the same in hare's own QA.
  - "duplicate verts": the glTF vertex splits at UV seams and hard normals (body 1,757; bike as hare's).
  - "hidden back-to-back faces": 1 body self pair (skin touching skin, hidden).
- three.js (GLTFLoader + MeshoptDecoder, as the game): both files load, 20 clips played every 1/30 s (763 frames),
  bones finite, 65 bones, 1 skinned mesh, names / durations / track counts equal to hare's (`qa/loadtest.txt`).
- QA data in `qa/`: sq_otter.json / sq_hare.json (surface fit, per frame rows), ib_otter.json / ib_hare.json (body in
  bike), otter-assetqa.json, otterm-assetqa.json, otter-qa.json, otter-contact.json, loadtest.txt.

## Previews (`previews/`)
otter_side_pedal.jpg, otter_side_ready.jpg, otter_front34.jpg, otter_head_closeup.jpg (the face island: no cheek
seam), otter_seat_closeup.jpg (ready), otter_feet_closeup.jpg (pedal), otter_grip_right.jpg, otter_grip_left.jpg,
otter_hands_on_grips.jpg, otter_contact_sheet_20clips.jpg (all 20 clips at mid-time, side), otter_head_icon_384.png.

## Known limits
- trick_tabletop: frames 7-9 / 27-29 still up to 11.3 mm and its leg speeds over hare's (Pass 3 below). trick_superman is clear since pass 3.
- No `-k` / `-kl` / `-kp` variants (not in the brief).
- `mtb-helmet.js` (HELM_SKIN) needs an `otter` entry from the main session if the game recolours helmets.

## Pass 3 (BRIEF-P3.md, 2026-12-07, lane C)
Starts from exactly the v150 files (`p3_extract.mjs`: body, joints, clips and pictures back out of the committed GLBs;
mesh, pictures, bike scale 1.0 and node tree unchanged: **5,918 body triangles**). Only the 18 body channels change.

Method (`run.sh p3`, scripts `p3_*.py`):
1. `p3_qa.py` measures every 30 fps frame on the skinned surface (BRIEF-P3's rules: body in bike, grip in a closed
   hand, sole on its pedal <= 3 mm, shorts in the saddle top <= 8 mm while seated; seat gap = ot_surfqa's saddle grid;
   hand depth; turn speed / 2nd difference per limb group in the bike's frame; knee / elbow flips; bone lengths; loop).
   A clip's wrap counts as a frame step only when hare's clip loops (`P3_CYC_FROM`).
2. `p3_fingers.py`: the closed hands' finger curl a little looser (no fingertips through the grips).
3. `p3_run.py` per clip: roll flips unwrapped; body cleared of the bike with smooth offsets over a window (hips x/y/z,
   knee / elbow swing about the root-end line, foot / hand turn), ramped in and out over >= 6 frames; grip holds kept
   within 1.8 mm; speeds smoothed toward hare's limits (hips path and the held hands / feet smoothed in the bike /
   grip / pedal frame, reverted when it does not help); cleared again; loops closed where hare's loop.
   trick_360 is a cubic B-spline of offsets (knot every 3 frames); trick_tabletop too, started from
   `p3_tt_init.json` (the smooth track stage of an earlier run), cleared only (`p3_tt_curves.json` = its result).
4. `p3_merge.py` puts the clip groups together; `ot_pack.mjs` packs as before.

Per-clip table, otter vs hare from the same script (`qa/p3_table.md` / `.json`, data `qa/p3_otter.json`,
`qa/p3_hare.json`, `qa/sq_otter.json`, `qa/sq_hare.json`; "!" = over the limit):

| clip | body in bike mm, otter (where) / hare | seat gap / sink mm | sole gap mm (L/R) | hand depth mm (L/R) | grasp to axis mm | arms peak / hare (spike / hare) | legs peak / hare (spike / hare) | spine peak / hare (spike / hare) | flips | loop mm | ok |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stand | 0.0 () / 45.0 | 1.0 / -0.9 | 1.1 / 1.1 | 1.0 / 0.0 | 9.7 | 0.4 / 0.4 (0.2 / 0.2) | 0.1 / 0.4 (0.2 / 0.4) | 0.5 / 0.5 (0.2 / 0.2) | 0 | 0.00 (loop) | yes |
| pedal | 3.5 (crank/crank:LeftFoot f13) / 50.0 | 1.3 / -0.8 | 1.0 / 1.1 | 1.2 / -0.2 | 9.7 | 1.8 / 15.0 (1.6 / 12.4) | 12.1 / 14.4 (4.7 / 7.1) | 1.1 / 1.1 (0.5 / 0.5) | 0 | 0.00 (loop) | yes |
| tuck | 0.0 () / 50.0 | 1.0 / -1.0 | 1.1 / 1.1 | 1.0 / -0.5 | 9.4 | 0.2 / 1.3 (0.2 / 0.6) | 0.1 / 0.4 (0.1 / 0.5) | 0.0 / 0.0 (0.0 / 0.0) | 0 | 0.00 (loop) | yes |
| pump | 0.0 () / 50.0 | 1.1 / -0.9 | 1.1 / 1.1 | 1.1 / -0.2 | 9.6 | 1.0 / 8.8 (0.7 / 8.1) | 0.2 / 2.2 (0.2 / 0.7) | 0.7 / 0.7 (0.2 / 0.2) | 0 | 0.00 (loop) | yes |
| takeoff | 3.4 (frame/frame:Hips f15) / 49.9 | 3.0 / -0.2 | 1.1 / 1.1 | 1.0 / -0.1 | 9.6 | 4.2 / 23.8 (2.5 / 23.1) | 4.4 / 7.3 (3.5 / 6.2) | 2.1 / 2.0 (0.8 / 0.8) | 0 | 61.95 | yes |
| air | 3.0 (frame/frame:Hips f23) / 50.0 | 3.2 / -0.8 | 1.1 / 1.1 | 1.3 / -0.3 | 9.5 | 1.8 / 1.7 (0.6 / 0.4) | 0.6 / 1.1 (0.3 / 0.4) | 0.9 / 0.8 (0.4 / 0.2) | 0 | 0.00 (loop) | yes |
| land | 1.0 (frame/frame:LeftFoot f5) / 50.0 | 1.2 / -0.9 | 1.1 / 1.1 | 1.6 / -0.1 | 9.6 | 2.9 / 25.4 (2.2 / 23.3) | 0.8 / 12.3 (0.8 / 12.3) | 2.0 / 2.0 (0.5 / 0.5) | 0 | 0.45 | yes |
| trick_tabletop | 11.3 (frame/saddle_top:LeftUpLeg f28) / 49.7 | 9.3 / 14.4 | 2.4 / 1.1 | 1.3 / -0.0 | 9.9 | 74.5 / 69.2 (53.9! / 52.0) | 22.6! / 16.1 (20.4! / 4.6) | 9.7 / 9.8 (2.8 / 2.7) | 0 | 0.00 (loop) | NO: inbike, seat gap, seat sink, arms spike, legs peak, legs spike |
| trick_nohander | 0.0 () / 37.0 | 1.0 / -1.0 | 1.0 / 1.1 | 1.4 / 0.7 | 9.7 | 37.5 / 46.4 (17.9 / 28.5) | 0.2 / 0.2 (0.1 / 0.0) | 5.5 / 5.7 (2.3 / 2.6) | 0 | 0.00 (loop) | yes |
| trick_superman | 0.0 () / 49.4 | 4.2 / -1.0 | 1.0 / 1.1 | 1.4 / 1.8 | 10.6 | 38.6 / 38.6 (33.6 / 40.5) | 34.5 / 36.4 (26.6 / 28.3) | 7.7 / 7.2 (2.6 / 2.9) | 0 | 0.00 (loop) | yes |
| trick_360 | 2.4 (fork_bars/grip_R:RightHandIndex3 f11) / 50.0 | 1.2 / -0.8 | 1.1 / 1.1 | 1.5 / 1.8 | 10.1 | 23.2 / 24.5 (18.7 / 21.2) | 0.5 / 0.2 (0.2 / 0.0) | 18.8 / 20.8 (4.0 / 4.0) | 0 | 0.00 (loop) | yes |
| trick_backflip | 0.0 () / 34.1 | 1.0 / -1.0 | 1.1 / 1.1 | 1.0 / -0.3 | 9.6 | 0.7 / 0.0 (0.3 / 0.0) | 0.1 / 0.2 (0.1 / 0.0) | 0.8 / 0.8 (1.6 / 1.6) | 0 | 0.00 (loop) | yes |
| wobble | 3.3 (frame/saddle:RightUpLeg f7) / 49.9 | 4.5 / 7.9 | 1.1 / 1.1 | 1.3 / -0.1 | 10.0 | 5.7 / 6.1 (2.5 / 6.8) | 3.6 / 4.8 (2.1 / 5.3) | 3.5 / 4.7 (3.4 / 4.7) | 0 | 0.00 (loop) | yes |
| bush_land | 1.3 (frame/frame:LeftFoot f22) / 46.0 | 1.2 / -0.8 | 1.1 / 1.1 | 1.3 / 0.4 | 10.0 | 69.8 / 70.7 (67.1 / 83.7) | 0.8 / 1.6 (1.6 / 3.3) | 5.0 / 5.2 (2.3 / 2.5) | 0 | 0.00 (loop) | yes |
| cheer | 3.3 (fork_bars/grip_L:LeftHandIndex3 f3) / 42.4 | 1.0 / -0.8 | 1.1 / 1.1 | 1.8 / 0.1 | 11.2 | 32.9 / 39.0 (9.9 / 20.5) | 0.1 / 1.3 (0.2 / 1.0) | 2.5 / 2.7 (0.7 / 1.0) | 0 | 540.45 | yes |
| idle_start | 0.0 () / 37.1 | 1.0 / -1.0 | 1.0 / 1.0 | 0.9 / -0.1 | 9.7 | 0.0 / 0.0 (0.0 / 0.0) | 0.0 / 0.2 (0.0 / 0.0) | 2.7 / 2.7 (0.4 / 0.4) | 0 | 0.00 (loop) | yes |
| spot_left | 0.0 () / 48.4 | 0.9 / -0.9 | 1.1 / 1.1 | 1.1 / -0.1 | 9.7 | 39.1 / 38.2 (15.8 / 21.5) | 0.1 / 0.2 (0.1 / 0.0) | 7.5 / 7.6 (2.3 / 2.4) | 0 | 0.00 (loop) | yes |
| spot_right | 0.0 () / 45.7 | 0.9 / -0.9 | 1.1 / 1.1 | 1.2 / 0.3 | 9.7 | 37.7 / 37.9 (15.6 / 22.7) | 0.1 / 0.2 (0.1 / 0.0) | 7.4 / 7.5 (2.0 / 2.3) | 0 | 0.00 (loop) | yes |
| look_back | 0.0 () / 50.0 | 1.0 / -0.9 | 1.1 / 1.1 | 1.0 / -0.2 | 10.0 | 4.3 / 3.9 (1.0 / 2.4) | 0.1 / 0.2 (0.2 / 0.0) | 13.4 / 14.0 (3.9 / 4.9) | 0 | 0.00 (loop) | yes |
| ready | 0.0 () / 22.2 | 2.8 / 0.8 | 1.1 / 1.1 | 1.1 / 0.0 | 9.7 | 0.6 / 0.5 (0.4 / 0.1) | 0.4 / 0.4 (0.3 / 0.4) | 0.2 / 0.3 (0.2 / 0.0) | 0 | 0.00 (loop) | yes |

Worst body in bike: 11.3 mm (trick_tabletop, frame/saddle_top:LeftUpLeg f28).

**19 of 20 clips pass every rule.** Under the same script v150 passed none: every clip had fingertips over 2 mm
deep in the grip, and pedal 7.3, takeoff 8.2, air 7.8, wobble 8.7 mm body in bike, trick_superman a 14.0 mm seat gap,
and 14 clips had limb speeds or spikes over hare's (`qa/p3_table.md` is the pass-3 state; v150's own row values are
quoted in this section). trick_tabletop is better than v150 (body in bike 18.8 -> 11.3 mm, arm spike 149 -> 54 deg/f^2,
hand depth 3.7 -> 1.3 mm) but **does not pass**:
- Worst remaining: frames 7-9 (and the mirrored 27-29), 6.8 / 11.3 / 9.0 mm, the left thigh in the saddle top while the
  rider must still be seated (hare's seat contact runs to frame 9) and the bike turns under the rider fastest (the
  saddle point moves up to 85 mm and turns ~8 deg per frame at frames 9-10, ~80 deg over frames 4-15). Every other frame
  is <= 3.4 mm.
- Clearing it needs the hips to leave the saddle (breaks the seat contact: seat gap 9.3 / sink 14.4 now) or a fast knee
  swing; the legs' speed limit from hare is only 4.6 deg/f^2 (hare's own legs pass 49.7 mm through the bike here),
  so every clear pose found costs leg speed (now 22.6 peak / 20.4 spike vs 18.5 / 4.6 allowed; v150 had 20.7 / 17.4).
- Tried: a dense hips x knee-swing grid + dynamic programming (`p3_grid.py`, `p3_path.py`) reaches ~5 mm but with
  24.8 mm seat sink and leg spikes of 33 (rejected); splines with a knot every 2 / 3 / 4 frames (stall at 9-17 mm);
  a speed term in the spline cost (`P3_SPLINE_SPW`, speed excess hardly moves: it is set by the throw, not the offsets);
  speed smoothing on this clip (wrecks the hands); **the bike-throw cut (last resort) at 0.85: not used** - frame 9
  stays ~11 mm and frames 14-22 get worse (~10 mm), so the clip keeps hare's full throw.

QA: blender-asset-qa on both files (stand@0 / ready@30 / pedal@13): body clean; the 7 "no UV map" errors are hare's
vertex-coloured bike parts, the same as v150 and hare (`qa/otter-assetqa.json`, `qa/otterm-assetqa.json`). three.js:
both files load, 20 clips played every 1/30 s (763 frames), 65 bones, 5,918 body tris, bike scale 1 (`qa/loadtest.txt`).

Previews added: `otter_p3_ba_<clip>_k<key>_<view>.jpg` (before = v150 left, after = pass 3 right, the camera follows
the knee / hand so the framing moves with the pose) for takeoff k15, air k22, wobble k02, trick_360 k10, cheer k03,
trick_superman k09 (seat), trick_tabletop k08 / k09 / k13; `otter_p3_strip_tabletop_side/top.jpg` and
`otter_p3_strip_superman_side/top.jpg` (8 keys across each clip). Re-rendered: side pedal / ready, front 3/4, head,
the 20-clip sheet. The head icon is unchanged (the head did not change).
