# Ollie the otter: MTB class race rider (key `otter`)

Built by Blender lane C on 2026-12-06 from `Blender Lanes/work/mtb-riders/tripo/otter-tripo.glb` (Tripo, textured, T-pose,
~5M tris) for the brief `Blender Lanes/work/mtb-riders/BRIEF.md`. Template: `sports/snow/models/mtb/hare-ride.glb`.

## Files
| file | bytes | what |
|---|---|---|
| `sports/snow/models/mtb/otter-ride.glb` | 1,856,336 | full file: body colour 2048 jpeg + normal 2048 jpeg, hare's bike, 20 clips |
| `sports/snow/models/mtb/otter-ride-m.glb` | 474,084 | Low graphics: same, body colour 1024 jpeg only |
| `sports/snow/ui/mtb/head-otter.webp` | 3,488 | 96x96 icon, transparent, 3/4 front, helmet on |

- Body: one skinned mesh `otter_body`, one material `otter_body` (baseColor + normal, metallic 0, roughness 0.8),
  **5,916 triangles**, 4,902 vertices, smooth shading, 65 joints (hare's names and hierarchy), 4 weights per vertex.
- Standing height 0.981 m (bind pose). Packed with gltfpack 1.3 `-cc -kn -km -ke` (meshopt + KHR_mesh_quantization);
  the named nodes' TRS are put back bit for bit after gltfpack.
- Bike: hare's bike, geometry untouched. **`mtb_bike` scale 1.0** (hare 0.902; k = 1.0 / 0.902 = 1.109), translation
  y -0.1656 so it scales about the same ground point as the rider. `fork_bars` geometry not changed.
- Node tree, clip names, durations, loop behaviour, track counts and the trick / crank / pedal / bike channels are
  hare's own (checked by ot_loadtest.mjs).
- Helmet colour in the colour picture (median over the helmet top, sRGB): **#01CCB3** (teal).

## How to rebuild
`WD=<scratch> SRC=<.../tripo/otter-tripo.glb> bash run.sh all` (Git Bash; Blender 5.2; node; the GPU for the bake).
`bash run.sh anim` reruns only animation, pack and QA. Steps:
1. `ot_mesh.py` (`OT_VGF=1`, target 5400): Tripo mesh turned to face -Y, the tail bent up and back (it hung behind the
   legs, through the saddle and rear wheel). Voxel remesh 3 mm, weighted collapse decimate (head/helmet, hands, elbows,
   knees keep more), arms and legs rebuilt as 8-sided ring tubes with enough loops at elbow, wrist and knee to bend.
   5,934 tris.
2. `ot_bake.py`: Smart UV (head islands x1.8, hand islands x1.3), Cycles bake (selected to active, cage 12 mm) of the
   Tripo colour (DIFFUSE colour) and tangent normal at 2048; 1024 colour for the -m file.
3. `ot_rig.py`: the 65 Mixamo joints from `joints_bw.json` (hand-placed on the T-pose), hare's parents
   (`hare-joints.json`, from `ot_hare_joints.mjs`); bone-heat weights, the tail on Hips only (the clips never rotate
   the Hips, so the tail keeps its bent-up shape), the piece behind the helmet on Head, nearest-vertex fill, top 4
   weights. Slivers that would turn degenerate after quantization are collapsed (-18 tris: 5,916).
4. `ot_anim.py`: retargets hare's 20 clips (rest-relative: bind = frame-aligned hare rest, so the local rotations are
   hare's), then per key:
   - seat: hips = k x hare's hips; on seated frames (hare's hips < 12 cm from the saddle top, fading out by 15 cm)
     hare's own hips-to-saddle offset, unscaled; the crotch then rests 2.6 mm into the saddle top (hare's sinks 8.6 mm).
   - spine sat up 35 deg (Spine 15 % / Spine1 25 % / Spine2 60 %, neck gives it back): the otter's torso is long and
     hare's bars are at its chest height. Where hare pulls the bars into its chest (takeoff, air, land, tuck, backflip,
     360) an extra sit-up (up to 26.5 deg in takeoff) keeps the bar 2 cm clear of the skinned body; it eases in and out
     over +-3 keys.
   - hands: two-bone hinge IK (no twist flips) to hare's palm point with hare's unscaled offset from the grip, 2.5 mm
     outward along the bar (keeps the hand off the grip flange: z-fight); hand rotation = hare's world rotation.
     Contact weight from hare's palm-to-grip distance (1 below 3 cm, 0 above 6 cm), dilated and averaged over +-2 keys
     so let-go / grab blends over a few frames; elbows out (attack position) on the bars, the FK elbow off them.
   - feet: two-bone IK to the pedal top + hare's unscaled ToeBase offset, wherever hare's foot is within 6.5 cm (fading
     to 10 cm); foot rotation = hare's.
5. `ot_pack.mjs`: writes the GLB from hare-ride.glb's own file (keeps everything not listed above), then gltfpack.
6. QA: `ot_fitcmp.mjs` (contacts vs hare), `mtb-ready/rd_qa_run.py` (body in bike, every frame), `ot_assetqa.py`
   (blender-asset-qa on the posed rider + bike: stand@0, ready@30, pedal@13 = mid), `ot_loadtest.mjs` (three.js).
7. `ot_icon.py` (icon, bind pose, ortho camera, film transparent) and `ot_shots.py` (previews).

## Bike fit (mm, worst frame per clip, contact frames only = frames where hare itself is on the contact)
Metric of `mtb-bike/contact.mjs`: hand = palm (half way wrist -> middle knuckle) to grip centre; foot = ToeBase to pedal
top centre; seat = Hips joint to saddle top. Values: otter / hare. Last column: deepest body-in-bike intrusion
(rd_qa_run.py, every frame), otter / hare.

| clip | hand L | hand R | foot L | foot R | seat | body in bike, worst part (otter / hare) |
|---|---|---|---|---|---|---|
| stand | 17.2 / 19.5 | 19.4 / 20.6 | 58.6 / 58.5 | 58.6 / 58.6 | 105.2 / 105.2 | 7.3 frame_other / 44.6 fork_bars |
| pedal | 18.9 / 21.7 | 19.7 / 20.6 | 58.6 / 58.5 | 58.7 / 58.6 | 101.2 / 101.2 | 9.1 saddle / 82.2 bars_by_head_or_chest |
| tuck | 17.0 / 19.7 | 19.7 / 20.6 | 58.6 / 58.5 | 58.5 / 58.6 | 84.2 / 84.2 | 6.0 frame_other / 74.4 fork_bars |
| pump | 19.2 / 21.9 | 19.8 / 20.6 | 58.6 / 58.5 | 58.6 / 58.6 | 101.2 / 101.2 | 7.1 frame_other / 73.4 fork_bars |
| takeoff | 19.0 / 21.7 | 19.7 / 20.6 | 58.5 / 58.5 | 58.5 / 58.6 | 109.6 / 109.6 | 7.1 frame_other / 83.5 bars_by_head_or_chest |
| air | 17.3 / 19.7 | 19.2 / 20.4 | 58.6 / 58.6 | 58.6 / 58.6 | 119.0 / 119.0 | 7.1 frame_other / 67.0 fork_bars |
| land | 23.1 / 25.7 | 20.1 / 21.0 | 58.6 / 58.5 | 58.6 / 58.5 | 105.5 / 105.4 | 15.6 saddle / 79.1 fork_bars |
| trick_tabletop | 24.5 / 27.3 | 21.0 / 21.0 | 58.6 / 58.5 | 58.6 / 58.6 | 109.4 / 109.4 | 7.7 fork_bars / 52.2 fork_bars |
| trick_nohander | 19.5 / 21.4 | 21.1 / 21.7 | 58.5 / 58.4 | 58.5 / 58.4 | 105.5 / 105.4 | 7.3 frame_other / 82.8 bars_by_head_or_chest |
| trick_superman | 17.2 / 19.5 | 19.6 / 20.6 | 58.5 / 58.4 | 58.6 / 58.4 | 105.5 / 105.5 | 10.1 frame_other / 39.2 fork_bars |
| trick_360 | 24.4 / 27.0 | 25.3 / 26.2 | 58.4 / 58.4 | 58.4 / 58.5 | 89.4 / 89.4 | 6.3 frame_other / 79.7 fork_bars |
| trick_backflip | 16.8 / 19.4 | 19.6 / 20.5 | 58.5 / 58.5 | 58.6 / 58.5 | 84.7 / 84.6 | 6.0 frame_other / 96.7 bars_by_head_or_chest |
| wobble | 17.2 / 19.7 | 19.6 / 20.7 | 58.6 / 58.6 | 58.7 / 58.7 | 101.2 / 101.2 | 7.1 frame_other / 60.4 fork_bars |
| bush_land | 22.2 / 24.3 | 21.0 / 21.3 | 58.5 / 58.5 | 58.6 / 58.6 | 101.2 / 101.2 | 7.3 saddle / 67.1 bars_by_head_or_chest |
| cheer | 20.2 / 21.7 | 19.2 / 20.6 | 58.5 / 58.5 | 58.5 / 58.5 | 105.5 / 105.4 | 7.3 frame_other / 42.4 fork_bars |
| idle_start | 16.8 / 19.2 | 19.1 / 20.4 | 58.5 / 58.4 | 58.5 / 58.4 | 105.5 / 105.4 | 7.3 frame_other / 36.9 fork_bars |
| spot_left | 22.5 / 23.7 | 19.3 / 20.6 | 58.5 / 58.5 | 58.3 / 58.4 | 101.2 / 101.2 | 7.1 frame_other / 57.5 bars_by_head_or_chest |
| spot_right | 17.1 / 19.6 | 23.7 / 23.4 | 58.5 / 58.5 | 58.3 / 58.4 | 101.2 / 101.2 | 7.1 frame_other / 46.9 bars_by_head_or_chest |
| look_back | 17.2 / 19.6 | 19.6 / 20.6 | 58.5 / 58.5 | 58.3 / 58.4 | 101.2 / 101.2 | 7.1 frame_other / 44.0 fork_bars |
| ready | 17.1 / 19.5 | 19.4 / 20.5 | 58.6 / 58.5 | 58.5 / 58.4 | 113.6 / 113.6 | 8.1 frame_other / 22.2 crank |

Worst over all clips, contact frames only: **hands 23.7 mm (hare 23.4; +0.3), feet 58.7 mm (hare 58.7; +0.1),
seat 119.0 mm (hare 119.0; +0.0)**. The 58 mm foot and ~100 mm seat values are the metric (ToeBase joint and Hips
joint, both inside the body), not gaps: hare has the same numbers; the otter matches hare frame by frame.
The 1.5 cm absolute target cannot apply to these two metrics (hare itself is at 58 and 105 mm).
Body in bike: never worse than hare except `trick_tabletop` pedal_R 4.4 mm vs hare 4.1 mm. The steady 7 mm
`frame_other` is a shoe heel grazing the chain stay at the back of the pedal stroke (hare: 17.6 mm). Saddle 15.6 mm
in `land` (hare 41.5 mm).
Off-contact frames (no-hander, superman legs, cheer, spot_*, bush_land) follow hare's retargeted limb directions with
the otter's limb lengths, so the hands/feet go further from the bike than hare's (e.g. nohander 456 vs 291 mm).
Arm motion: no flips; the fastest keys are in the trick let-go / grab blends, at most about 30 deg per key more than hare
itself in the same key (e.g. bush_land left arm 79 vs hare 47 deg at key 4).

## QA
- blender-asset-qa (posed rider + bike, stand@0 / ready@30 / pedal@13, both files): body clean (no z-fight,
  no degenerate or zero-UV faces, normals consistent). Remaining items, all explained:
  - 7 x "no UV map": hare's bike parts (vertex colours, no picture), unchanged, the same in hare's own QA.
  - "duplicate verts": the glTF vertex splits at UV seams and hard normals (body 1,684; bike as hare's).
  - "hidden back-to-back faces": 2-5 body self pairs (skin touching skin, hidden) and the shoe sole on the crank/pedal (contact).
- three.js (GLTFLoader + MeshoptDecoder, as the game): both files load, 20 clips played every 1/30 s (763 frames),
  bones finite, 65 bones, 1 skinned mesh, names/durations/track counts equal to hare's (`qa/loadtest.txt`).
- `ready` loop seam 0.0; hips height 0.540-0.550 over the loop.
- QA data in `qa/` (otter-qa.json, otter-assetqa.json, otterm-assetqa.json, otter-contact.json, loadtest.txt).

## Previews (`previews/`)
otter_side_pedal.jpg, otter_side_ready.jpg, otter_front34.jpg, otter_head_closeup.jpg, otter_hands_on_grips.jpg,
otter_contact_sheet_20clips.jpg (all 20 clips at mid-time, side), otter_head_icon_384.png (icon source).

## Known limits
- The head close-up shows a faint light bake seam across the cheek.
- No `-k` / `-kl` / `-kp` variants (not in the brief).
- `mtb-helmet.js` (HELM_SKIN) needs an `otter` entry from the main session if the game recolours helmets.
