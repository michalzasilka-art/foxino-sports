# MTB bike: low-poly, faceted, one vertex-colour material (Blender Lane A, 2026-12-06)

The new bike for the four Mountain Bike riders (`sports/snow/models/mtb/{foxino,rob,bear,hare}-ride.glb`).
It is a full-suspension trail bike in the reference's style:
- frame and swingarm with a rocker and a shock (purple spring rings);
- black fork with a crown and arch, a riser stem, bars, grips and brake levers;
- faceted chunky tyres with a rim band, 10 flat spokes, a hub, disc rotors and calipers (the calipers sit on the frame or fork, not on the wheel);
- chainring, chain, cassette, derailleur and flat pedals.

The bike has no text, letters or symbols.

## Files
| file | what |
|---|---|
| `build_bike.py` | builds the bike in Blender 5.2, live or headless. It reads `old-<rider>.json` and exports `bike-<rider>.glb`, then saves the .blend. |
| `mtb-bike.blend` | the four built bikes, one collection per rider (`Bike_foxino`, `Bike_rob`, `Bike_bear`, `Bike_hare`). Objects are named `<node>.<rider>`. |
| `keepswap.mjs` | **the swap tool**: `node keepswap.mjs <ride.glb> <bike.glb> <out.glb>` puts the bike into any ride file and keeps every other byte (see below). `keepcheck.mjs A B` proves it. |
| `swap.mjs` | the first swap: a full decode + gltfpack re-pack (re-encodes clips, makes sparse morphs dense). Kept for reference; the "What the swap does" list below describes it. |
| `glbio.mjs` | GLB reader/writer and meshopt decoder (vendored `lib/meshopt_decoder.module.js`, MIT). `node glbio.mjs decode in.glb out.glb` writes a plain GLB for Blender. |
| `points.mjs`, `measure.mjs` | the contact points of a ride file, in bike-local space. |
| `contact.mjs` | qa_anim-style contact distances over every clip. `--cmp old.glb new.glb` gives the worst change. |
| `semcmp.mjs` | proves the rider is unchanged: node names, parents and TRS; the clips; posed body vertices; and the morph names. |
| `three_node.mjs` | loads a GLB with the repo's own three.js GLTFLoader + MeshoptDecoder in node, the same path as the game. |
| `qa_bike.py` | blender-asset-qa (`qa_check.run`) on one rider's bike. It applies the node TRS on copies and turns the UV check off (vertex colours, no picture). It also lists where any z-fight is. |
| `render_previews.py` | the preview sheets in `blender/previews/mtb-bike/`. |
| `run.sh` | the whole pipeline: `bash run.sh <workdir> [riders]`, about 40 s for all four. |

Tools: Blender 5.2, node, and gltfpack 1.3 from the npx cache (`GLTFPACK=` overrides it). No npm install is needed.

## keepswap.mjs: the swap that keeps every rider byte (used for foxino-ride.glb on top of db4a717)
Lane B's foxino-ride.glb (db4a717) has two new things:
- 5 sparse face morphs (MouthClosed, MouthSmile, EyesClosed, EyeClosedL, EyeClosedR);
- a 20th clip, "ready".

A full gltfpack re-pack (`swap.mjs`) would cause two problems:
- It re-encodes all clips: named nodes drift up to 0.9 mm.
- It makes the sparse targets dense.

There was also a bug: `glbio.mjs` read a sparse accessor with no bufferView as zeros, which silently emptied the morphs. That is fixed; sparse is now read.

`keepswap.mjs` instead:
- packs only the bike with gltfpack;
- copies the bike's compressed bufferViews and accessors into the ride file;
- points each part's mesh at them, and sets the unnamed mesh node's dequantisation T,S;
- drops whatever nothing uses;
- repacks the BIN view by view, copying each view's bytes verbatim.

`keepcheck.mjs A B` proves it, byte for byte. It compares every clip, the body mesh (attributes, indices, sparse morph targets, target names), the skin, every named node's TRS and the body pictures.

One cost: the old bike's vertices sit inside the vertex views it shares with the body, so about 30 KB of unused bytes stay in the file.

Results for foxino-ride.glb, new vs db4a717:
- **File size:** 1,675,144 → 1,700,512 bytes.
- **keepcheck:** ok.
  - 20 of 20 clips byte-identical.
  - The 5 morph names are the same, and all 10 target accessors (position + normal) are still sparse, with identical bytes.
  - Body, skin and the 77 named nodes are identical.
- **semcmp:** max node diff 0; posed body vertices 0 mm.
- **three.js:** the morph deltas load identically (725 / 890 / 370 / 185 / 185 vertices).
- **contact.mjs, worst over 20 clips incl. ready:**
  - hands +2.5 (look_back, trick_360);
  - feet -1.3 (trick_superman);
  - seat -2.0 (trick_tabletop).
- **Preview:** `blender/previews/mtb-bike/rider-foxino-ready-pedal.jpg`.

rob, bear and hare-ride.glb (5cf2270) were made with `swap.mjs`, before they had sparse morphs. Lane C has since injected a "ready" clip into them, on top of this bike.

## Re-running on a new foxino-ride.glb (face morphs and new clips from the other lane)
```
bash blender/mtb-bike/run.sh <workdir> foxino     # measures the file in the repo, builds, QA, keepswap, keepcheck, semcmp, contacts
cp <workdir>/foxino-ride.glb sports/snow/models/mtb/foxino-ride.glb
```

What the swap does:
- decodes meshopt and dequantises;
- replaces only the meshes under the bike nodes;
- makes `Bike` a white material with no picture and drops the BikePalette picture;
- packs with `gltfpack -cc -kn -km -ke`, which gives the same tree as before (named node > mesh node);
- copies the named nodes' TRS back from the source, bit for bit.

The body, skin, clips, other nodes and morph targets go through unchanged. The only change is that gltfpack re-quantises them: `semcmp.mjs` measures the body vertices posed in every clip, and the worst difference is 0.065 mm.

Two traps:
- On a skinned mesh, gltfpack folds the dequantisation T,S into the inverse bind matrices (bone × IBM = T,S at rest). `glbio.mjs` therefore bakes T,S into the positions and multiplies the IBMs by inverse(T,S). If you only bake the positions, the body collapses to a point.
- A decoded file whose mesh nodes stay unnamed children gets one extra node level from gltfpack. `collapseMeshNodes()` folds them into their named parent first.

## Contact points (bike-local space = mtb_bike's frame before its scale; old = the v146 files, new = this bike)
- The grip and saddle centres are area-weighted centroids of the bar-end triangles (|x| > 70% of the bar half-width, top 6 cm) and of the saddle top, so tessellation does not move them.
- The bars are per rider: each rider's grips sit where their old grips were. Rob's bars are on a tall riser; bear's are low.
- The frame, wheels, crank and pedals are the same for all four riders.
- The head-tube axis is unchanged: fork_bars turns about (0, 0.941, 0.337). The fork legs are built along the axle's line (0, 0.9409, 0.3386) through the fork_bars origin.
- Wheel radius is 0.190 (tread vertices). The axles, crank and pedal axles are the untouched node origins.

| point | foxino old → new (mm) | diff |
|---|---|---|
| grip L | (-177.7, 321.8, -174.4) → (-180.9, 321.8, -174.6) | 3.2 |
| grip R | (178.5, 321.0, -150.6) → (181.7, 321.0, -150.4) | 3.2 |
| saddle top | (-1.6, 160.9, 164.0) → (0.9, 160.9, 163.4) | 2.6 |
| crank axle | (0, -117.7, 67.5) → same | 0.0 |
| pedal L / R axle | (∓72.0, -117.7, 152.5 / -17.5) → same | 0.0 |
| pedal platform centre L / R | (∓109.0, -117.7, …) → (∓107.2, -117.6, …) | 1.8 |
| pedal top y | -108.6 → -108.6 | 0.0 |
| front / rear axle | (0, -99.2, -306.7) / (0, -98.7, 307.2) → same | 0.0 |
| wheel radius F / R | 189.6 / 190.0 → 190.0 / 190.0 | ≤ 0.4 |
| ground y | -288.7 → -289.2 | 0.5 |

Rob, bear and hare give the same diffs; only the grip y and z differ per rider:
| rider (bike scale) | grip L old → new | grip R old → new |
|---|---|---|
| rob (0.66) | (-177.7, 521.8, -134.4) → (-180.9, 521.8, -134.6) | (178.5, 521.0, -110.6) → (181.7, 521.0, -110.4) |
| bear (0.825) | (-177.6, 261.8, -204.4) → (-180.9, 261.8, -204.6) | (178.5, 261.0, -180.6) → (181.7, 261.0, -180.4) |
| hare (0.902) | (-177.7, 441.8, -134.4) → (-180.9, 441.8, -134.6) | (178.5, 441.0, -110.6) → (181.7, 441.0, -110.4) |

Rob's pegs (the e-bike foot plank on the down tube) are rebuilt in the same place:
- old: (-87, -2, -53)..(87, 31, 16);
- new: (-88, -1, -53)..(88, 32, 16).

The old plank was two overlapping boxes that z-fought; the new one is a single chamfered plank.

### All 19 clips (contact.mjs --cmp; world mm in the file, rider scale included; worst change of the distance)
- **hand:** palm (half way from wrist to middle knuckle) to the grip centre.
- **foot:** ToeBase to the pedal top.
- **seat:** Hips to the saddle top.

| rider | hands | feet | seat |
|---|---|---|---|
| foxino | +2.6 (look_back), +2.5 (trick_360) | -1.3 (trick_superman) | -2.0 (trick_tabletop) |
| rob | +2.1 (trick_tabletop), -2.1 (bush_land) | -0.9 (trick_superman) | -1.4 (trick_tabletop) |
| bear | +2.7 (trick_superman) | -1.1 (trick_superman) | -2.1 (trick_tabletop) |
| hare | +2.7 (trick_360) | -1.4 (trick_superman) | -2.2 (trick_tabletop) |

## Triangles (info.cjs on the final GLBs)
| part | old (v146) | new |
|---|---|---|
| frame (frame, rocker, shock, saddle, seatpost, chain, derailleur, rear caliper) | 1,292 | 620 |
| fork_bars (fork, crown, stem/riser, bar, grips, levers, front caliper) | 689 | 352 |
| wheel_front (tyre + rim band, 10 spokes, hub, flanges, rotor) | 1,515 | 388 |
| wheel_rear (the same + cassette) | 1,534 | 416 |
| crank (spindle, arms, toothed chainring, spider) | 361 | 156 |
| pedal_L / pedal_R | 44 / 44 | 48 / 48 |
| pegs (rob only) | 48 | 28 |
| **whole bike** | **5,479 (rob 5,527)** | **2,028 (rob 2,056)** |

File sizes:
| file | v146 bytes | new bytes |
|---|---|---|
| rob | 1,584,160 | 1,583,856 |
| bear | 1,663,772 | 1,663,060 |
| hare | 1,718,024 | 1,717,636 |
| foxino (local build) | 1,553,740 | 1,552,808 |

## Colours (COLOR_0, sRGB hex; material "Bike" base colour white, roughness 0.55, metal 0; flat normals)
| part | colour |
|---|---|
| frame, Foxino | #ECECEF (white, like the reference) |
| frame, rob / bear / hare | #F28A1E (orange) |
| fork, shock body, saddle, post, stem, bars, levers, calipers, derailleur | #2A2A30 |
| grips, stanchions, pedals, pegs | #3A3A42 |
| tyres | #303036 |
| rim band | #8C9099 |
| spokes | #B8BCC4 |
| rotors, chainring, cassette, shock shaft | #C4C8D0 |
| crank arms, flanges, pulley | #7E828C |
| chain | #5A5D66 |
| accent: shock spring rings + down-tube stripe | #7A2FB2 (Foxino purple) |

All four old ride files had the same 8x1 BikePalette PNG (md5 8f3058ca…) and the same frame UVs. Their frame's main colour, cell 0, is the orange sRGB (0.949, 0.541, 0.118) = #F28A1E. It covers 44% of the frame area; the purple swingarm covers 30%. So rob, bear and hare all get an orange frame: the hue their bikes had. They keep the purple accent the old bikes had.

## QA
- blender-asset-qa (`qa_bike.py`, profile game, no UV check): **pass** on all four bikes.
  - Errors, z-fighting, floating parts and back-to-back faces: none.
  - The spokes touch the hub and the rim; the calipers touch the fork leg and chain stay; the chain touches the chainring and cassette.
  - One warning is by design: the lowest point is at y = -0.289 in bike-local space, the old ground line. The bike sits under the mtb_bike node, not on z = 0.
- three.js GLTFLoader + MeshoptDecoder (the repo's penalty/lib) loads every new file. semcmp.mjs, new vs v146:
  - nodeErr [] (same names, parents, TRS);
  - 19 clips the same;
  - body tris the same, morph names the same;
  - posed body vertices within 0.065 mm.

## Notes
- The style follows the brief, low-poly and faceted (Michal: the MTB scene is low-poly and faceted), not MODEL-RULES' smooth rule.
- The far-away code tyre and rim (mtb.js `wheelLod`) still fit: the tyre outer radius is 0.190 and the tube about 0.026.
- The light whiteboard rider simplifies non-skinned meshes of 80 or more triangles. All bike parts except the pedals and pegs are above that; the pedals were below it before too.
