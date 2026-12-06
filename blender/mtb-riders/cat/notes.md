# Mia the cat: MTB class-race rider (`cat-ride.glb`)

Lane A, 2026-12-06. Drop-in ride file built like `hare-ride.glb`: same node tree and names (`ride_root` > `trick` >
`Armature` (65 `mixamorig:*` joints) + the skinned body; `mtb_bike` > `frame`, `fork_bars`, `wheel_front`, `wheel_rear`,
`crank`, `pedal_L`, `pedal_R`), the same 20 clips (names, lengths, timing). Crank, pedal, `trick` and `mtb_bike` channels
are hare's, byte for byte. Only the bone channels are new.

## Files
| file | size | what |
|---|---|---|
| `sports/snow/models/mtb/cat-ride.glb` | 1,697,076 B | full: colour 2048 jpeg (650 KB) + normal 2048 jpeg (814 KB) |
| `sports/snow/models/mtb/cat-ride-m.glb` | 481,768 B | Low graphics: colour 1024 jpeg only (249 KB, resized in Blender) |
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
7. `build.sh` = (pass 2) `s20_seatpad.py` + `s21_grippad.py` from the recovered `cat_mesh.json` (`s00_recover.mjs` gets
   mesh, rig and pictures back out of the GLBs) -> `s09_anim.py` (retarget + IK, below) -> `s11_write.mjs` (into hare's document: new body, IBMs, joint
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

## Pass 2 (2026-12-06): the rider on the bike, measured on the skinned mesh surface
Michal's ask: the riders align with the bike perfectly. Everything below is measured on the **skinned mesh surface**
(linear blend skinning as three.js draws it, `surf.py`), not on joints, on every frame of every clip, in the bike's
metric frame, the same way on the cat and on hare (`s19_surface.py`). Contact frames are hare's (its joints: palm
within 3 cm of the grip, toe within 6.5 cm of the pedal, sit point within 4 cm of the saddle top and over it, not in
`ready` / `pump` / `tuck`), stored in `scripts/hare_contacts.json` and used by the solver too.
- **seat**: on seated frames the lowest shorts vertex over the saddle footprint against the saddle top (ray down onto
  the frame mesh): + gap, - sink.
- **hand**: the palm centre (centroid of the hand skin) to the grip axis (PCA line of the grip rubber, r 1.73 cm).
- **sole**: the lowest shoe vertex over the pedal footprint against the pedal top, in the pedal's own frame.
- **overlaps**: bike vertices inside the body and body vertices inside the bike (nearest-surface depth, ray parity),
  per pair, classed: *saddle* (frame vs hips / thighs), *grip* (hand skin inside the grip rubber while holding it),
  *sole* (shoe inside the pedal while on it), *other* (anything else, incl. a hand or shoe letting go), *wrap* (the grip
  inside the closed paw: that is the fist, no limit).

### What changed (all in `scripts/`, `params.json`; the bike, clips, timing, node tree are as before)
1. **Seat pad** `s20_seatpad.py`: the LBS crotch fold (thighs forward) dipped the shorts 1.2-2.9 cm into the saddle.
   Rest vertices of the shorts move (inverse skinning per pose, the most any seated frame needs, smoothed) so no seated
   frame sinks deeper than 5 mm: 111 vertices, at most 2.2 cm.
2. **Grip pad** `s21_grippad.py`: the paws are mitten blobs (no finger skin), so a paw centred on the grip had its palm
   1.0-1.4 cm inside the rubber. The paw skin moves out of the grip cylinder (rubber radius + 2.5 mm) in every holding
   frame: a channel through the paw, i.e. a closed fist round the bar. 278 vertices, at most 2.1 cm. The palm target
   is the new hand-skin centroid on the grip axis.
3. **Solver** `s09_anim.py`: seat fitted by measuring the skinned mesh each frame (lift / lower the body until the shorts
   sit 3 mm into the saddle top, legs re-solved to the pedals, reach guarded); soles on the pedal tops (per-side target
   correction); shoes turned down the bike on the pedal (`foot_yaw`, heel clear of the crank arm); the deepest
   frame-in-body overlap above 8 mm pushes the whole body out (tabletop thigh over the top tube); a free foot inside a
   wheel / the frame / a pedal moves out (sideways beside a wheel); every leg solve starts from the FK leg (repeated IK
   had wound the thigh's twist up: 30-40 deg one-frame pops in pass 2's first try).
4. **Two passes + smoothing**: pass 1 solves each frame; the hips path (bike frame) and the reach lean are smoothed
   over +-2 frames (+-4/5 in tabletop, 360, superman); pass 2 re-solves on that path and only corrects outside the bands
   (seat sink 7 mm / gap 3 mm). Superman also: hips step cap 2 cm/frame off the saddle, hare's chest turns smoothed
   +-3 frames, arm roll and knee plane from the cat's own stand pose on the grips / pedals.
5. **Holding paw** (`hand_ref`): on the grip the paw keeps the cat's stand grip turn (bike frame) instead of hare's quick
   wrist turns, which swung the wrist round the palm and flicked the forearm.
6. **Let-go speed cap** (`speed_cap`): while a hand / foot is off its grip / pedal, each limb bone's turn per frame
   (world, bike frame) is held to hare's own turn there (the most of hare's within +-2 frames, +0.3 deg), contact frames
   pinned, forward + backward pass. Then a last per-frame clean-up (`cleanup`: hand out of the grip / bar while letting
   go, free feet out of wheels).

### Surface numbers, worst over all clips (cm; cat vs hare measured the same way; `qa/surface_worst.json`)
| worst over all clips | cat | hare | limit |
|---|---|---|---|
| seat_gap | 0.30 (bush_land) | 0.21 (wobble) | 0.5 |
| seat_sink | 0.72 (trick_tabletop) | 2.99 (bush_land) | 0.8 |
| hand | 0.10 (trick_tabletop) | 5.24 (spot_left) | 1.0 |
| foot_gap | 0.12 (pump) | 0.87 (trick_tabletop) | 0.5 |
| foot_sink | - | 2.00 (trick_superman) | 0.5 |
| in_saddle | 0.94 (trick_tabletop f10 frame / LeftUpLeg) | 4.35 (land f5 frame / Hips) | 1.0 |
| in_grip | - | 1.13 (cheer f1 fork_bars / LeftHand) | 0.5 |
| in_sole | - | 1.65 (trick_superman f8 pedal_R / RightFoot) | 0.5 |
| in_other | 0.96 (trick_360 f8 fork_bars / RightHand) | 8.00 (trick_backflip f17 fork_bars / Head) | 1.0 |
| in_wrap | 1.56 (trick_tabletop f9 fork_bars / LeftHand) | 1.95 (trick_360 f28 fork_bars / RightHand) | none (grip inside the fist) |

Per clip (cat, hare in brackets; `qa/contact_table.md`):

| clip | seat gap / sink | palm to grip axis | sole gap / sink | saddle+top tube in thigh | hand in grip rubber (holding) | other overlap |
|---|---|---|---|---|---|---|
| stand | 0.30 / 0.33 (0.00 / 2.43) | 0.04 (4.40) | 0.11 / 0.00 (0.15 / 0.31) | 0.80 (1.39) | - (0.78) | - (4.50) |
| pedal | 0.15 / 0.60 (0.00 / 2.99) | 0.04 (4.39) | 0.11 / 0.00 (0.50 / 0.57) | 0.68 (3.66) | - (0.93) | - (7.96) |
| tuck | - / - (- / -) | 0.04 (4.39) | 0.11 / 0.00 (0.18 / 0.33) | - (2.63) | - (0.84) | - (7.44) |
| pump | - / - (- / -) | 0.08 (4.41) | 0.12 / 0.00 (0.19 / 0.33) | 0.47 (3.67) | - (0.93) | - (7.59) |
| takeoff | 0.30 / 0.56 (0.00 / 2.92) | 0.06 (4.40) | 0.11 / 0.00 (0.22 / 0.33) | 0.41 (3.67) | - (0.96) | - (7.97) |
| air | - / - (- / -) | 0.05 (4.37) | 0.11 / 0.00 (0.20 / 0.27) | 0.27 (1.73) | - (0.95) | - (6.70) |
| land | 0.30 / 0.54 (0.00 / 2.85) | 0.05 (4.50) | 0.11 / 0.00 (0.20 / 0.33) | 0.76 (4.35) | - (0.94) | - (7.93) |
| trick_tabletop | 0.00 / 0.72 (0.00 / 1.56) | 0.10 (4.38) | 0.11 / 0.00 (0.87 / 1.50) | 0.94 (3.91) | - (0.93) | 0.63 (5.22) |
| trick_nohander | 0.00 / 0.30 (0.00 / 1.13) | 0.02 (4.94) | 0.11 / 0.00 (0.12 / 0.30) | 0.79 (1.39) | - (1.01) | 0.41 (3.70) |
| trick_superman | 0.02 / 0.30 (0.00 / 1.13) | 0.09 (4.39) | 0.11 / 0.00 (0.12 / 2.00) | 0.80 (1.39) | - (0.79) | 0.40 (4.94) |
| trick_360 | 0.00 / 0.30 (0.00 / 1.93) | 0.09 (4.39) | 0.11 / 0.00 (0.16 / 0.31) | - (1.20) | - (1.01) | 0.96 (7.97) |
| trick_backflip | 0.00 / 0.30 (0.00 / 2.97) | 0.06 (4.36) | 0.11 / 0.00 (0.17 / 0.32) | - (1.85) | - (0.84) | - (8.00) |
| wobble | 0.30 / 0.63 (0.21 / 2.47) | 0.06 (4.39) | 0.11 / 0.00 (0.28 / 0.44) | 0.62 (2.11) | - (0.89) | - (6.04) |
| bush_land | 0.30 / 0.34 (0.00 / 2.99) | 0.06 (4.87) | 0.11 / 0.00 (0.16 / 0.39) | 0.39 (2.72) | - (0.95) | 0.21 (4.60) |
| cheer | 0.03 / 0.30 (0.00 / 1.79) | 0.02 (5.01) | 0.11 / 0.00 (0.14 / 0.31) | 0.79 (1.39) | - (1.13) | 0.32 (4.24) |
| idle_start | 0.00 / 0.30 (0.00 / 1.13) | 0.02 (4.37) | 0.11 / 0.00 (0.12 / 0.30) | 0.79 (1.39) | - (0.73) | - (3.71) |
| spot_left | 0.03 / 0.00 (0.00 / 1.79) | 0.05 (5.24) | 0.11 / 0.00 (0.14 / 0.31) | 0.42 (1.28) | - (0.96) | 0.23 (4.84) |
| spot_right | 0.03 / 0.00 (0.00 / 1.79) | 0.05 (4.87) | 0.11 / 0.00 (0.14 / 0.31) | 0.42 (1.28) | - (1.00) | 0.29 (4.57) |
| look_back | 0.03 / 0.00 (0.00 / 1.79) | 0.06 (4.40) | 0.11 / 0.00 (0.14 / 0.31) | 0.42 (1.28) | - (0.78) | - (5.00) |
| ready | - / - (- / -) | 0.05 (4.39) | 0.11 / 0.00 (0.11 / 0.36) | - (-) | - (0.84) | - (2.22) |

The only overlaps left near the limit are tabletop's left thigh over the top tube (0.94, bike thrown sideways under the
leg; hare 3.9) and trick_360's right paw at the bar while re-grabbing (0.96). Hands never sink into the rubber while
holding (no skin deeper than the 2 mm noise floor); the grip inside the closed paw (wrap) is 0.7-1.6 cm, as a fist.

### Speed (`s15c_speed.py`: limb bone turn per frame, world, bike frame; peak per clip, `qa/speed_peaks.json`)
| clip | arms peak cat / hare (deg per frame) | legs peak cat / hare |
|---|---|---|
| air | 2.2 / 1.7 | 0.8 / 1.1 |
| bush_land | 71.0 / 70.7 | 1.0 / 1.6 |
| cheer | 38.6 / 39.0 | 0.7 / 1.3 |
| idle_start | 0.0 / 0.0 | 0.0 / 0.0 |
| land | 5.5 / 25.4 | 1.8 / 12.3 |
| look_back | 5.2 / 3.9 | 0.0 / 0.0 |
| pedal | 4.2 / 15.0 | 9.6 / 14.4 |
| pump | 9.0 / 8.8 | 2.3 / 2.2 |
| ready | 1.9 / 0.5 | 0.4 / 0.4 |
| spot_left | 38.0 / 38.2 | 0.0 / 0.0 |
| spot_right | 38.2 / 37.9 | 0.0 / 0.0 |
| stand | 2.9 / 0.4 | 1.0 / 0.3 |
| takeoff | 11.2 / 23.8 | 4.6 / 7.3 |
| trick_360 | 37.7 / 24.5 | 0.0 / 0.0 |
| trick_backflip | 7.5 / 0.0 | 0.0 / 0.0 |
| trick_nohander | 46.8 / 46.4 | 0.0 / 0.0 |
| trick_superman | 32.3 / 38.6 | 37.3 / 36.4 |
| trick_tabletop | 92.2 / 69.2 | 48.8 / 16.1 |
| tuck | 1.9 / 1.3 | 0.4 / 0.3 |
| wobble | 7.8 / 6.1 | 4.8 / 4.8 |

The let-go moves are back at hare's speed: nohander 46.8 / 46.4, superman arms 32.3 / 38.6 and legs 37.3 / 36.4, cheer
38.6 / 39.0, spot_left 38.0 / 38.2, spot_right 38.2 / 37.9, bush_land 71.0 / 70.7 (pass 1: 1.1-1.6x). Still faster than
hare: **trick_tabletop** (arms 92 / 69, legs 49 / 16: the clearance push lifts the body over the top tube while the bike
is thrown, and the arms snap where hare's do) and **trick_360** (arms 38 / 25, the reach lean while re-grabbing);
backflip 7.5 vs hare's 0 (the head-clear lean). `qa/cat_pop.json` (s15b, worst per bone) is refreshed too.

### blender-asset-qa (`qa/cat-assetqa.json`; posed rider + bike, stand@0, ready@30, pedal@12)
Body: no errors (pass 2 rerun, same as pass 1). Warnings explained: 1,465 "duplicate" vertices = UV-seam splits (glTF
needs them); pass 1's hidden back-to-back pair body / pedal_L is gone (the sole now sits on the pedal top). Bike: "no UV map" errors and duplicate
verts on all 7 bike parts = hare's bike as it is (vertex colours, no picture; the contract keeps its geometry).
Hare's own run (`qa/hare-assetqa.json`) has the same bike items plus body winding / z-fighting errors.

### three.js load test (`s18_loadtest.mjs`, penalty/lib three + MeshoptDecoder)
Both files: LOAD OK, 20 clips with hare's names and durations, all 20 played frame by frame (finite), 1 skinned mesh,
65 bones, `mtb_bike` scale 1.05, every hare node name present, triangles 7,940 (body 5,912 + bike 2,028; hare 8,009).

## Previews (`previews/`)
`side_pedal.jpg`, `side_ready.jpg`, `front34_pedal.jpg`, `front34_ready.jpg`, `chase_pedal.jpg` (game camera),
`head_closeup.jpg`, `sheet_20clips_mid.jpg` (all 20 clips at mid-time, in the clip order of the table above),
`closeup_seat_hands_feet.jpg` (pass 2: seat / hands / feet close-ups, pedal f12 top row, superman f20 bottom row).
`head_closeup.jpg` and `sports/snow/ui/mtb/head-cat.webp` are pass 1's (the head did not change).

## Not done / notes
- No `-k` / `-kl` / `-kp` variants (the brief asks only for the full and `-m` files).
- The scripts keep absolute paths for the scratch folder (`T = ...a-tmp`, `CAT_WORK`) and the Tripo source; change them
  to rebuild elsewhere. The big intermediates (decoded Tripo, bake .blends, jpegs, cat_mesh/rig json) are not in git.
- Pass 2: trick_tabletop and trick_360 still turn their arms faster than hare at single frames (tabletop arms 92 vs 69
  deg/frame, legs 49 vs 16; 360 arms 38 vs 25), backflip has a 7.5 deg/frame lean hare does not have. The cat follows
  hare's snaps at the same frames; shorter arms on pinned grips give bigger angles. All surface limits pass.
- Pass 2 pads (`s20`/`s21`) change rest vertices of the shorts and paws only; the head picture, UVs, weights, bones
  and node tree are unchanged.
