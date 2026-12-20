# Jungle Climb plant kit: `climb2-plants.glb` (B2, 18–20 Dec 2026)

The vegetation the climb game scatters on the jungle wall, beside the hold ladder (never on it).
`sports/snow/models/climb/climb2-plants.glb`, meshopt (`gltfpack -cc -kn -km -ke`), one 1024 px WebP atlas inside.

## v175 Sunlit Canyon kit (current, 20 Dec 2026)
Brief: night/briefs/CLIMB-JUNGLE-PLAN.md, section "v175 SUNLIT CANYON REDO" (lead: sparse canyon life plus a few generic props, smooth-shaded, muted). Built by **build_canyon.py**; build_lowpoly.py is the v173 kit (db9aca5).
- Smooth-shaded, soft and stylised. Shrubs are clusters of 8-segment domes (pole out of the wall, 32 tris each), which read rounder than icospheres of the same cost. Grass, agave and yucca are folded blades out of a small base clump. Vines, rope, trunks and roots are tubes with parallel-transport frames, so they never twist.
- Colours are per vertex in COLOR_0 (linear) as soft gradients: olive #7a8f3a, sage #9aab6a and dark olive #56682a on the plants, dry grass #d9c27a on the blade tips, ochre #e0b84a / lilac #b9a3c9 blooms, bark #8a6a4a, wood #a27347, rope #c9a46a, cloth dusty teal #7fa59e. No texture, no UVs, no alpha.
- Two opaque materials, roughness 0.9, metal 0, extras {"lowpoly": true, "canyon": true}. climb.js (C3, climb2/c3) lights kit materials by the lowpoly flag; under its canyon look that is a smooth Lambert.
  - M_Plant: single-sided, closed shapes.
  - M_Plant_Leaf: double-sided, blades, cloth, petals and wings.
- The 23 old names are kept and mapped onto canyon pieces. Three new prop names are added.

| Name | Now | Tris |
|---|---|---|
| Fern_1 / 2 / 3 | dry grass tufts: full / tall / small | 64 / 56 / 44 |
| Bromeliad_1 | small agave in a crack | 60 |
| Moss_1..4 | round olive shrubs, 0.34 / 0.67 / 1.05 / 1.55 m wide | 64 / 96 / 160 / 192 |
| Vine_1..3 | hanging vines 1 / 2 / 3.5 m | 36 / 50 / 80 |
| Liana_1 | rope swag, 3 m to +X on two pegs, sags 0.75 m | 132 |
| FlowerOrange_1 / FlowerBlue_1 | shrubs with ochre / pale lilac blooms | 144 / 144 |
| Leaf_1 | low sage bush | 96 |
| Monstera_1 | yucca rosette for the wall foot | 116 |
| Palm_1 | small hardy tree clinging to the rock, about 1.3 m | 210 |
| Roots_1 | roots down the rock, 1.9 m | 102 |
| Butterfly_1 | pale ochre moth, the same hinge on x = 0 | 8 |
| Card_1..4 | foreground grass / hanging vine / thin grass fan / shrub lumps, same 1 x 1 m box and anchor corners | 72 / 32 / 88 / 96 |
| **SM_Prop_Plank_1** (new) | wooden plank ledge 1.2 x 0.53 m with beams and braces; its top surface is at the origin height | 84 |
| **SM_Prop_RopeCoil_1** (new) | rope coil on a wooden peg; hangs about 0.43 m below the origin | 172 |
| **SM_Prop_Banner_1** (new) | plain dusty-teal cloth banner (no text, no pattern) on a 1.9 m pole 0.15 m out from the wall; origin at the pole foot | 96 |

Whole kit: 2,494 tris and 45 KB packed (gltfpack -cc -kn -km -ke). Shrub backs and the tree's roots reach up to 0.28 m into the wall (z < 0), hidden in the rock. The previews are sheet.jpg and sheet-far.jpg (560 px, the 6–10 m read). render_plants.py --canyon gives orange sandstone, a pale sky and a low warm sun.

## v173 bright LOW-POLY kit (previous, db9aca5)
Brief: night/briefs/CLIMB-JUNGLE-PLAN.md, section "v173 LOW-POLY REDO". Built by **build_lowpoly.py**. build_plants.py is the older painted/toon kit, kept for history: the toon version is 197b9b9.
- The same 23 object names, conventions and attach points. Solid geometry only, with no alpha cards. Pieces are flat leaf blades and fans (2–8 tris a blade), low-poly icosphere clusters (moss, flower bushes), prisms (stems, trunks, roots) and 5-petal star flowers.
- Flat-shaded, one normal per face. Colours are per face in COLOR_0 (linear): leaves #3fae5a / #6cc644 / #2f9a4e, moss tops lime #8fd14f (faces looking up), flowers orange #ff8a1f / pink #ff6fa8 with yellow #ffd23a centres, bromeliad heart red / amber, bark #a8794a.
- There's no texture, no UVs and no painted light; the game lights them.
- Two opaque materials, roughness 0.9, metal 0, extras {"lowpoly": true} (three.js material.userData.lowpoly):
  - M_Plant: single-sided, closed shapes.
  - M_Plant_Leaf: double-sided, blades, leaves, petals and wings.
- Moss has no fringe any more: round lumps hang off the lower edge. Its top faces are lime.
- **FlowerBlue_1 is now PINK** (the brief's palette is orange, pink and yellow); the name is kept for climb.js.
- The cards (Card_1..4) are solid leaf geometry in the same 1 x 1 m box, facing +Z, origin at the anchor corner.
- The butterfly keeps its hinge on x = 0, now with shaped fore and hind wings (8 tris).

| Piece | Tris |
|---|---|
| Fern_1 / 2 / 3 | 72 / 56 / 24 |
| Bromeliad_1 | 52 |
| Moss_1..4 | 60 / 100 / 200 / 300 |
| Vine_1..3 | 28 / 40 / 66 |
| Liana_1 | 84 |
| FlowerOrange_1, FlowerBlue_1 (pink) | 96 / 96 |
| Leaf_1, Monstera_1 | 72 / 108 |
| Palm_1 | 122 |
| Roots_1 | 102 |
| Butterfly_1 | 8 |
| Card_1..4 | 24 / 24 / 48 / 30 |

Whole kit: 1,812 tris and 55 KB packed (gltfpack -cc -kn -km -ke). The previews are sheet.jpg and sheet-far.jpg (the same sheet at 560 px, to check how it reads from 6–10 m). render_plants.py --lowpoly gives warm rock, sky and the Khronos PBR Neutral view.

# Older notes (toon and painted kits)

## Conventions
- glTF +Y up, **+Z out of the wall**, metres, **origin at the attach point** (where it touches the rock).
- Every piece is a top-level node named `SM_Plant_<Kind>_<n>`. Scale them freely; sizes below are as built.
- One atlas, `T_Plants` (4 x 4 cells of 256 px, painted by `build_plants.py`), shared by three materials:
  - `M_Plant`: opaque, single-sided (moss cushions, roots).
  - `M_Plant_Leaf`: alpha **MASK 0.5**, double-sided (ferns, leaves, vines, liana, flowers, palm, butterfly).
  - `M_Plant_Soft`: alpha **BLEND**, double-sided (the out-of-focus foreground cards).
- `COLOR_0` is a soft AO, dark at the base and bright at the tips. three.js multiplies it in. Pieces that are all white
  (cards, butterfly) have none after gltfpack.
- `plants.json` lists every piece: tris, material and bounds in glTF axes.

## Cartoon-with-outline look (current)
Michal's art change (CLIMB-JUNGLE-PLAN.md, bottom section; refs `night/ref/climb-jungle/toon1-gameplay.png` and `toon2-zones-summit.png`).
`TOON = True` at the top of build_plants.py paints the atlas this way. Set it to False to get the painterly kit back:
- Leaves: a flat lit half and a flat shadow half split along the midrib, plus one darker vein line. Greens are pulled to the ref lime (#a6d93a lit, #3f8f2a shadow). There are no side veins, gloss or gradients.
- Ferns and palm have fewer, bigger leaflets, each one flat tone (lit on one side of the midrib, shadow on the other), so the outline pass doesn't turn them into stipple. Maidenhair has 7 big leaflets.
- Moss: a #9ccc3c cap with a scalloped edge on a #4f8a2a rim, with a few clean light puffs. The fringe is now a skirt of round-ended lime drips (lit and shadow halves).
- Flowers are flat 2-tone petals with no ribs. The hibiscus has a red centre and a yellow stamen; the blue flower has a white and yellow eye.
- Bark is flat tan with clean darker stripes and grooves. The butterfly has two flat blues and a hard dark border.
- Foreground cards: crisp toon leaves with hard alpha. They now use **M_Plant_Leaf (alpha-test)**, not M_Plant_Soft (BLEND), so they write depth and the screen edge pass outlines them. M_Plant_Soft is gone from the GLB.
- Vertex colours are white (no baked AO gradients). gltfpack drops COLOR_0 on these meshes; the shading comes from the atlas and the game's cel shader.
- All alpha edges are crisp (alpha-test), so the outline pass catches every leaf silhouette.

Review renders: `--toon` on render_plants.py and scene_plants.py applies toon_look.py. That gives a 2-step cel shade and an unlit texture under the Standard view, plus a compositor outline in #1d1a24 (Sobel on log depth and normals, dilated by 1 px), standing in for C3's screen edge pass. compare_refs.py writes previews/compare-toon-refs.jpg: the 9:16 ref, our 9:16 scene and our sheet on top, with the zones ref below.

## Pieces (triangles)
Target: `Main Session/night/ref/climb-jungle/ref10-plants-sheet.png` (plus ref7 canopy, ref8 wall foot).

| Piece | Tris | What |
|---|---|---|
| SM_Plant_Fern_1 | 220 | Boston fern: arching fronds all round, fuller above |
| SM_Plant_Fern_2 | 144 | bird's-nest fern: wide, wavy, glossy leaves in an upright fan |
| SM_Plant_Fern_3 | 72 | maidenhair fern: thin dark stems with round leaflets |
| SM_Plant_Bromeliad_1 | 200 | bromeliad rosette, green outer leaves and a red-orange heart; sits on a shelf or a moss cushion, faces out and up |
| SM_Plant_Moss_1..4 | 84 / 107 / 164 / 220 | puffy moss cushions 0.38 / 0.68 / 1.08 / 1.6 m wide, domed and lobed, light yellow-green top to a dark base, hanging fringe strands over the lower edge and sides (second material, alpha-tested); the under-ring is tucked 1.5 cm into the rock |
| SM_Plant_Vine_1..3 | 16 / 36 / 62 | hanging vines 1 / 2 / 3.5 m, from the top attach point down (−Y) |
| SM_Plant_Liana_1 | 208 | woody swag 3 m to +X (the far end is 0.25 m higher), sagging 0.85 m, leaf sprigs and short vines |
| SM_Plant_FlowerOrange_1, SM_Plant_FlowerBlue_1 | 144 / 144 | 6 blooms each (orange hibiscus-like 0.27 m / blue 0.24 m) on a mound of 9 glossy leaves, about 0.9 m across |
| SM_Plant_Leaf_1 | 168 | elephant ears: 3 big heart leaves on curved stalks, up to 0.85 m |
| SM_Plant_Monstera_1 | 168 | monstera: 3 giant split leaves on stalks, up to 1.05 m |
| SM_Plant_Palm_1 | 246 | small palm out of a crack or ledge, about 1.4 m, 9 fronds |
| SM_Plant_Roots_1 | 277 | tree roots down the rock, 1.9 m, three branches and rootlets at the end |
| SM_Plant_Butterfly_1 | 4 | morpho butterfly (blue, dark border, white spots, antennae): two wing quads hinged on the body line x = 0 (+Y = head); flap by rotating the verts with x ≠ 0 round the Y axis |
| SM_Plant_Card_1..4 | 2 each | 1 x 1 m soft leaf cards facing +Z for the screen corners. Their alpha reaches 0 before every edge except right at the anchor corner. 1, 3 and 4 have their origin at the bottom-left (leaves grow in from that corner); 2 at the top-left (leaves hang down). Mirror with a negative X scale for the right side |

Atlas cells (4 x 4 of 256 px): fern, brom (green | red strap), palm, leaf (elephant ear) / vine, heart, flower_o, flower_b /
moss, bark, butterfly, strap (bird's-nest) / cards (four cards, one quadrant each), maiden, fringe, monstera.

Whole kit: 23 pieces, 2,692 triangles, 202 KB. In the review scene (`previews/scene-9x16.jpg`, made by `scene_plants.py`) a lush wall
shows about 15k plant triangles in view, right at the 15k High budget; that wall is denser than the game needs. For Low, drop the flower beds and half of the ferns.

Previews: `previews/sheet.jpg` (every piece, front, ortho), `previews/scene-9x16.jpg` (in context: dressed wall, hold ladder kept
clear, soft cards in two corners), `previews/atlas.png` (the atlas as painted; the GLB carries it as WebP).

## Build and checks
```
B="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup --threads 4 -P blender/climb2/plants/build_plants.py  -- --out tmp/plants
"$B" -b --factory-startup --threads 4 -P blender/climb2/plants/qa_plants.py     -- --glb tmp/plants/climb2-plants.glb --skills ~/.claude/skills --out blender/climb2/plants/qa.json
"$B" -b --factory-startup --threads 4 -P blender/climb2/plants/render_plants.py -- --glb tmp/plants/climb2-plants.glb --out blender/climb2/plants/previews/sheet.jpg
"$B" -b --factory-startup --threads 4 -P blender/climb2/plants/scene_plants.py  -- --glb tmp/plants/climb2-plants.glb --out blender/climb2/plants/previews/scene-9x16.jpg
gltfpack -i tmp/plants/climb2-plants.glb -o sports/snow/models/climb/climb2-plants.glb -cc -kn -km -ke
```
blender-asset-qa (game profile, each piece on its own) passes on every piece. The only warning left is accepted: "not
resting on the ground plane", because the origins are wall attach points, not feet. The packed file was checked against
the raw one in three.js with the meshopt decoder: same triangles and the same bounds per piece, and the WebP and alpha
modes are kept.
