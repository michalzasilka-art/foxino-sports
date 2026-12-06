# Mia the cat: MTB class-race rider (`cat-ride.glb`)

Lane A, 2026-12-06. Drop-in ride file built like `hare-ride.glb`: same node tree and names (`ride_root` > `trick` >
`Armature` (65 `mixamorig:*` joints) + the skinned body; `mtb_bike` > `frame`, `fork_bars`, `wheel_front`, `wheel_rear`,
`crank`, `pedal_L`, `pedal_R`), the same 20 clips (names, lengths, timing). Crank, pedal, `trick` and `mtb_bike` channels
are hare's, byte for byte. Only the bone channels are new.

## Files
| file | size | what |
|---|---|---|
| `sports/snow/models/mtb/cat-ride.glb` | 1,695,544 B | full: colour 2048 jpeg (650 KB) + normal 2048 jpeg (814 KB) |
| `sports/snow/models/mtb/cat-ride-m.glb` | 480,232 B | Low graphics: colour 1024 jpeg only (249 KB, resized in Blender) |
| `sports/snow/ui/mtb/head-cat.webp` | 4,086 B | 96x96 head icon, transparent, 3/4 front, helmet on (bind pose) |

- Body: one skinned mesh, one material (`cat_body`, metallic 0, roughness 0.85), **5,912 triangles**, 4,571 vertices,
  smooth shading, 4 weights per vertex, 65 joints. Standing height 0.98 m (rest top at y 0.980).
- Bike: hare's bike, geometry untouched (2,028 tris). **`mtb_bike` scale 1.05** (hare 0.902), translation y
  -0.151068 so the tyres stay on the ground (y = hare_y + 0.28919 x (s - 0.902)). The bars were NOT changed.
- Packed with gltfpack `-cc -kn -km -ke -ac` (meshopt + KHR_mesh_quantization), named-node TRS restored afterwards.
- Helmet colour in the colour picture (median of the helmet top, sRGB): **#EE68BB** (pink).
- The cat keeps her tail (it is a cat, not Foxino): bent up and back off the saddle in the mesh, rigid on Hips.

## How it was built (scripts/ in order; WORK = the scratch folder, `T` / `CAT_WORK` in the scripts)
1. `s01_import.py` import the Tripo GLB (meshopt decoded first with `mtb-ready/decode.mjs`), ortho grid renders.
2. `s02_prep.py` turn to face -Y, feet to z 0, body sections for the joint placement.
3. `s03_remesh.py` bend the tail up/back (96 deg smoothstep about its root) and voxel remesh.
4. `s03b_quadriflow.py` **in a live Blender window** (QuadriFlow is a UI job, it does nothing in -b): largest piece,
   normals, decimate to 20k faces, QuadriFlow target 3200 -> 2956 quads.
5. `s04_bake.py` Smart UV 60 deg (head islands x1.7 texel), Cycles OptiX bake of the 5M-tri Tripo colour (DIFFUSE colour)
   and tangent normal, cage 0.01, ray 0.025, margin 16. `s10_jpg.py` writes the 2048 / 1024 jpegs.
6. `s06_hare_rest.py`, `s07_rig.py`: Mixamo joints hand-placed (`catlib.py` table, from the ortho grids), bone heat
   weights + fixes (head above 0.79 m -> Head, tail -> Hips), top-4 normalised; mesh + rig to `cat_mesh.json` / `cat_rig.json`.
7. `build.sh` = `s09_anim.py` (retarget + IK, below) -> `s11_write.mjs` (into hare's document: new body, IBMs, joint
   rest TRS, bike scale, bone channels; gltfpack) -> decode -> `s13_contacts.py` (the contact table). Rebuild with
   `CAT_WORK=<scratch> bash scripts/build.sh`; it reproduces both GLBs byte for byte from the intermediates.
8. Checks: `s14_inside.py` (body in bike, ray parity), `s15b_pop.py` (per-frame limb turn), `s17_assetqa.py`
   (blender-asset-qa, stand@0 / ready@30 / pedal@12), `s18_loadtest.mjs` (three.js), `s12_look.py` + `mont.py`
   (previews), `s16_icon.py` (icon + head close-up).

### The fit (`s09_anim.py`, `params.json`)
- Retarget: cat joint rest frames are hare's world rest frames turned onto the cat's bones, so copying hare's world
  rotations per frame is rest-pose relative (hare is A-pose, the cat T-pose).
- Pelvis: hare's sit point relative to the saddle (bike-local), moved 0.06 back along the saddle, sat on the saddle
  surface (ray cast on the frame mesh) 1.2 cm up (`sit_clear_cat`); hare's rises scaled by the leg ratio (kL 1.29).
  Standing clips get a lift above the saddle: ready 6 cm, tuck 5 cm, pump 1 cm (+ hare's own up-down).
- Upper body 20 deg more upright than hare (`spine_pitch_deg`), the head keeps 80 % of its look; in a wheelie
  (takeoff, air, backflip) the upper body turns back up to 13 deg so the head stays 15 cm from the bar (`head_clear`).
- Legs: two-bone IK, ToeBase on the pedal top + 1.25 cm (the joint sits 1.2 cm above the sole), sole flat on the
  pedal, knees 4 cm out; off the pedals (superman, tabletop) hare's toe path relative to the pedal, then to the hip,
  scaled.
- Arms: two-bone IK, palm centre on the grip centre; on the grips the elbow plane is fixed in the bike frame (elbows
  out and back) and elbow / knee have no twist of their own (hinge), so hare's quick shoulder and forearm rolls don't
  spin the skin; let go: hare's palm path relative to the grip, then to the shoulder, scaled (kA 1.49), elbow plane
  from hare averaged over +-3 frames. trick_360 hands out of reach: the chest turns back toward the cat's stand chest
  (bisection) until they reach.

## Numbers (worst over all contact frames of all clips; cm; measured the same way on both files by `s13_contacts.py`)
| | cat | hare |
|---|---|---|
| hand (palm centre to grip centre) | 0.04 (land) | 2.73 (trick_tabletop) |
| foot (ToeBase to pedal-top centre) | 1.26 (tuck) | 5.87 (wobble) |
| pelvis (sit point to saddle top, seated clips) | 1.20 (all seated) | 4.88 (land) |

Per clip: `qa/contact_table.md` (cat worse than hare only in `air` seat +0.47 and `trick_360` seat +0.31: both inside
target). Standing clips: lowest pelvis clearance above the saddle ready 6.0, tuck 5.0, pump 1.0.

### Body in bike (`s14_inside.py`, every 2nd frame, bike vertices inside the body by ray parity, deeper than 3 mm)
- Hands round the grips and soles on the pedals: expected (0.6-1.7 cm).
- Remaining: the saddle's side edge in the inner thigh, 1.0 cm at rest in every seated clip (hare 1.3-1.4), 2.0 cm in
  `pedal` (knee up; hare 1.4 + pelvis 3.7), 1.4 `bush_land`, 1.7 `superman` f8, 3.2 cm in `trick_tabletop` f8 (bike thrown
  sideways under the leg; hare 3.9) and the right foot through the crank arm there 2.2 (hare 2.8). Lifting the pelvis
  higher does not cure the thigh one (the thigh drops as the legs re-reach the pedals) and breaks the seat contact, so it
  is left like hare's. No head, chest or arm in the bars or frame (hare: head in the bars 4-9 cm in every clip).
  Per clip: `qa/cat_inside.txt`, hare: `qa/hare_inside.txt`.

### Popping (`s15b_pop.py`, largest per-frame turn of a limb bone, bike frame)
On the grips the cat is smoother than hare (pedal 9 vs 15 deg, takeoff 12 vs 24, land 8 vs 25, pump 4 vs 9). In the
let-go moments (hands leaving / grabbing the bars, superman kick, tabletop throw) the cat is 1.1-1.6x hare's own quick
moves (tabletop 90 vs 69, nohander 63 vs 46, superman 64 vs 36 at the last frame where hare snaps back too, cheer 56 vs
39, spot_* 42-48 vs 38, wobble 21 vs 6). No knee or elbow flips. `qa/cat_pop.json`, `qa/hare_pop.json`.

### blender-asset-qa (`qa/cat-assetqa.json`; posed rider + bike, stand@0, ready@30, pedal@12)
Body: no errors. Warnings explained: 1,465 "duplicate" vertices = UV-seam splits (glTF needs them); 1-2 hidden
back-to-back face pairs body / pedal_L = the sole resting on the pedal top. Bike: "no UV map" errors and duplicate
verts on all 7 bike parts = hare's bike as it is (vertex colours, no picture; the contract keeps its geometry).
Hare's own run (`qa/hare-assetqa.json`) has the same bike items plus body winding / z-fighting errors.

### three.js load test (`s18_loadtest.mjs`, penalty/lib three + MeshoptDecoder)
Both files: LOAD OK, 20 clips with hare's names and durations, all 20 played frame by frame (finite), 1 skinned mesh,
65 bones, `mtb_bike` scale 1.05, every hare node name present, triangles 7,940 (body 5,912 + bike 2,028; hare 8,009).

## Previews (`previews/`)
`side_pedal.jpg`, `side_ready.jpg`, `front34_pedal.jpg`, `front34_ready.jpg`, `chase_pedal.jpg` (game camera),
`head_closeup.jpg`, `sheet_20clips_mid.jpg` (all 20 clips at mid-time, in the clip order of the table above).

## Not done / notes
- No `-k` / `-kl` / `-kp` variants (the brief asks only for the full and `-m` files).
- The scripts keep absolute paths for the scratch folder (`T = ...a-tmp`, `CAT_WORK`) and the Tripo source; change them
  to rebuild elsewhere. The big intermediates (decoded Tripo, bake .blends, jpegs, cat_mesh/rig json) are not in git.
