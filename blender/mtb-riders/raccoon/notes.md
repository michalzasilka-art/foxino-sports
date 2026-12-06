# Rico the raccoon: MTB class-race rider (`raccoon`)

Lane B, 2026-12-06. A drop-in ride file built like `hare-ride.glb`. It has the same node tree, the 65 `mixamorig:*` joints, hare's 20 clips, and hare's bike at its own scale.

## Files
| file | size | what |
|---|---|---|
| `sports/snow/models/mtb/raccoon-ride.glb` | 1,865,124 B | full file: body 6,000 tris, one material, colour 2048 JPEG + normal 2048 JPEG; meshopt + KHR_mesh_quantization |
| `sports/snow/models/mtb/raccoon-ride-m.glb` | 566,028 B | Low graphics: the same, but the body has only its colour picture at 1024 (no normal map) |
| `sports/snow/ui/mtb/head-raccoon.webp` | 4,012 B | 96x96 head icon, transparent, 3/4 front, helmet on |

## Numbers
- Body: 6,000 triangles (5,610 verts), one skinned mesh, one material, smooth shading. 65 joints, at most 4 weights per vertex.
- Standing height: 0.981 m (Tripo source scaled as delivered).
- Bike: hare's bike, geometry unchanged. `mtb_bike` uniform scale is **0.767** (hare 0.902). The bars (`fork_bars`) are not changed.
  The raccoon has short legs (hips 0.326 m above the ground vs hare's 0.373) and a long torso. At 0.767 the leg reach at the bottom pedal is 0.94–0.965 of full leg length, so the bike can't be any bigger.
- Helmet colour (sRGB, median of the helmet's main area in the colour picture): **#EE530E**.
- Tail: kept. It is pitched up 35 degrees about its root (`tail.py`) and skinned to Hips. It stays clear of the rear wheel and the frame in every clip (see QA).

## Contacts vs hare (worst over all frames of all clips, on hare's own contact frames)
Measured with `cmp_contacts.mjs`, which uses `blender/mtb-bike/contact.mjs`: palm to grip centre, ToeBase to pedal-top centre, Hips to saddle top.
A contact frame is one where hare's own distance is below the threshold: hand < 30 mm, foot < 75 mm, seat < 115 mm.

| contact | raccoon worst | hare worst |
|---|---|---|
| hand to grip | 11.6 mm (trick_tabletop) | 27.3 mm |
| foot (ToeBase) to pedal top | 44.2 mm | 74.3 mm (58.7 mm outside superman) |
| pelvis (Hips) to saddle top | 98.4 mm (ready) | 113.6 mm |

The foot number is mostly the ball-of-foot joint's height above the sole: 28.5 mm up, and 30 mm out from the crank so the big shoes clear the crank and chainstays.
The full per-clip table is in `qa/contacts-vs-hare.txt`.

## Body inside the bike (mtb-ready/rd_qa_run.py, every frame of every clip)
The raccoon is at or under hare in every clip and part, with one exception: `trick_tabletop` saddle, 48 verts at most 1.5 cm deep (hare: 14 verts at most 3.1 cm deep).
- No hits on the rear wheel. The tail is clear.
- The `fork_bars` hits are the gloves closing round the grips: 2.1–3.0 cm, against hare's 3.7–8.0 cm.
- Hare's `bars_by_head_or_chest` hits in trick_360 are gone.

The raw data is in `qa/raccoon-qa.json` and `qa/hare-qa.json`.

## Asset QA (blender-asset-qa, profile game, posed rider + bike at stand@0, ready@30, pedal@12)
Run with `rac_assetqa.py`. The raccoon body has no errors: no inverted or inconsistent normals, no z-fighting, no non-manifold edges, no floating parts.
- Error "no UV map" on the 7 bike parts. This comes from hare's bike, which by contract is vertex colour only with no picture; hare gets the same error.
- Warning "duplicate verts" on every part. These are the vertices glTF splits at UV seams and hard normals (body 2,206; hare's body 4,262).

Hare's body, by comparison, has 17 inconsistent-winding edges, 12 non-manifold edges, 3 z-fight pairs and 21 back-to-back face pairs.

## three.js load test (`loadall.mjs`)
Both files load with GLTFLoader + MeshoptDecoder, and all 20 clips play (21 samples each) with every bone finite.
- Clip names and durations match hare's.
- 1 skinned mesh, 65 bones, mtb_bike.scale.x = 0.767.
- Triangles: body 6,000 + bike 2,028.

## Animation method (`anim.py`)
1. **Retarget.** Each of hare's 18 animated bones keeps hare's world rotation. Bones hare doesn't animate (shoulders, toes, fingers) stay fixed to their parent as in the raccoon's bind pose.
2. **Bike scale.** The bike is scaled to 0.767 about the ground point; Hips = K × hare's Hips (K = 0.767/0.902), plus a seat offset (−3 cm back, +2 cm up).
3. **Per-key posture solve.**
   - Hips drop toward the pedals, so the contact legs need at most 0.965 of their full reach.
   - Then a Viterbi search for the smoothest path through the spine pitch (−85..+50 deg) and the "hips slide back" (0..8 cm). It keeps the arm ratio near 0.7 × hare's and never below 0.45, so the arms are never crushed: the raccoon's torso is long for this cockpit.
4. **Two-bone IK, hands.** Palm to grip, keeping half of hare's palm-to-grip offset. The elbow bend plane blends from hare's to a fixed chest-frame pole by the contact weight. The forearm comes from the raccoon's bind relation and turns about the hinge axis, and takes 60% of the hand's twist. Angles are unwrapped across keys.
5. **Two-bone IK, feet.** Feet follow the pedals: ToeBase on the pedal top, the foot matching the pedal's own rotation. The knee pole is the bike's forward direction.
6. **Contact weights.** Contact is on where hare's own hand or foot is within 3/7 cm (feet 7.5/12 cm). The weights are widened so that each grab or release ramps over about 7 keys.

## Known limits
- These are bigger per-key rotation steps than hare's, during hare's own fast moves or a grab/release. The worst are listed below, as raccoon / hare in degrees per key:

  | clip | bone | raccoon | hare |
  |---|---|---|---|
  | trick_tabletop | RightForeArm | 106 | 65 |
  | trick_360 | LeftForeArm | 86 | 28 |
  | trick_superman | Legs | 70 | 34–45 |
  | cheer / spot_* / nohander / bush_land | ForeArm | 36–55 | 7–18 |

  None is a visible flip in the renders; they read as quick arm throws. `pops.py` lists them.
- The riding posture is upright with bent elbows, not hare's forward reach, because the raccoon's torso (shoulders 0.245 m above the hips) is long for the small bike.

## How to rebuild
The source is `Blender Lanes/work/mtb-riders/tripo/raccoon-tripo.glb`; decode its meshopt with `mtb-ready/decode.mjs` first. All Blender runs are headless: `blender -b --factory-startup -P <script> -- args`.

1. `prep.py`: import the Tripo, apply transforms → rac_hi.blend.
2. `tail.py RacHi rac_hi2.blend -35`: tail up.
3. `low.py 0.003 6000 rac_low0.blend`, then `tail.py` on the low mesh (adds the TailMask group) → rac_low1.blend.
4. `rig.py hare_dec.glb joints_rac.json rac_low1.blend rac_rig.blend rig.json`. `hare_dec.glb` is hare-ride.glb decoded by `blender/mtb-bike/glbio.mjs decode`. `joints_rac.json` holds the hand-placed joints in Tripo coordinates.
5. `uvbake.py rac_hi2.blend <dir> 2048 2.2`: UVs with the head at 2.2× texel density, then Cycles bakes colour + normal.
6. `dump.py rig.json <dir>`: mesh.json + JPEGs. For the -m file, also save the colour at 1024.
7. `anim.py hare_dec.glb rig.json hare_points.json params.json anim.json`. `hare_points.json` comes from `blender/mtb-bike/points.mjs` on hare-ride.glb.
8. `node assemble.mjs hare-ride.glb mesh.json rig.json anim.json color2048.jpg normal2048.jpg raccoon-ride.glb --name raccoon` (gltfpack 1.3 -cc; restores node TRS).
   For the -m file: `... color1024.jpg - raccoon-ride-m.glb`.
9. QA:
   - `rd_qa_run.py` (mtb-ready) and `cmpqa.py`
   - `cmp_contacts.mjs hare-ride.glb raccoon-ride.glb` (THREE_DIR = penalty/lib)
   - `pops.py`
   - `rac_assetqa.py`
   - `loadall.mjs <three lib + meshopt decoder dir> hare-ride.glb raccoon-ride.glb raccoon-ride-m.glb`

   `build.sh` chains steps 7–9 (its paths point at the lane-B scratch folder).
10. Previews and icon:
    - `prev.py` (views side / front34 / head) and `mtb-ready/mont.py` for the 20-clip sheet (each clip at mid-time).
    - `icon.py <decoded ride> head-raccoon.webp big.png 60 0.5 0.03`
    - `helmet.py` for the helmet hex.
