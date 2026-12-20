# Jungle Climb greenery for the four worlds (B2, 20 Dec 2026)

Briefs:
- The lead's "more leaves" job (20 Dec): a lush leafy layer, lit low-poly look, each piece ≤ 600 tris (curtains and drapes ≤ 900), instancing-friendly.
- night/briefs/CLIMB-JUNGLE-PLAN.md, "v177+ FOUR WORLDS": world 1 nature hill (light-grey rock, lots of green), world 2 desert canyon (the peach rock), world 3 snowy mountain (dark-grey rock, snowy pines), world 4 ice wall (none of B2's here).

Builders:
- **build_leaf.py**: worlds 1 and 2. Its primitives come from the canyon plant kit (../plants/build_canyon.py).
- **build_snow.py**: world 3. It imports build_leaf.py.
- **render_leaf.py**: the review renders.
- QA: ../plants/qa_plants.py runs blender-asset-qa on every piece, as imported from the GLB. Reports are in qa/.

Packed with `gltfpack -cc -kn -km -ke` into sports/snow/models/climb/.

## Rules for every piece
- glTF +Y up, **+Z out of the wall**, metres.
- **One mesh, one material, identity node transform**, so the game can instance or merge them as they are.
  - Material M_Leaf (worlds 1 and 2) or M_SnowPlant (world 3): opaque, double-sided, roughness 0.9.
  - Extras {"lowpoly": true, "canyon": true, "leaf": true}. climb.js lights kit materials by the lowpoly flag; under the canyon look that is a smooth Lambert.
- Smooth-shaded. Colours are in COLOR_0 (linear) as soft gradients. No texture, no UVs, no alpha.
  - World 1: three greens #2f6e3c / #4f9a3f / #8ccb4a and one accent, pink #ff5a8c blooms.
  - World 2: dry greens #56682a / #7a8f3a / #9aab6a, straw #d9c27a and ochre #e0b84a blooms (the canyon kit's palette).
  - World 3: pine greens #1e3d31 / #2d5a44 / #4d7f5f with the snow painted in white #f4f8fd and blue-white #c9d8ea.
- Pivots:
  - **Hanging** pieces: the top attach point, back on the wall plane (z = 0). The piece hangs in front of it.
  - **Drapes** and the grass strip: the ledge lip's front-top edge. The strands or roots lie back over the lip top (−Z, y > 0) and spill down the face.
  - **Ground** pieces: the base, on the ground (y = 0); the litter's pivot is its patch centre.
  - **Tree tops**: the crack on the wall plane; they lean out (+Z) and up.
- The QA gate is blender-asset-qa (game profile), and every piece passes: no z-fighting, nothing floating, normals consistent.
  - The builder moves near-parallel crossing leaves 1.6 mm apart.
  - Every leaf starts on its stem's axis, inside the stem.

## World 1, nature hill: 8717 tris in 7 files
Files: climb2-leaf-vines.glb 50 KB, climb2-leaf-moss.glb 12 KB, climb2-leaf-creepers.glb 11 KB, climb2-leaf-bushes.glb 23 KB, climb2-leaf-trees.glb 10 KB, climb2-leaf-litter.glb 4 KB, climb2-leaf-grass.glb 15 KB

| Piece | File | Tris | What | Pivot |
|---|---|---|---|---|
| SM_Leaf_Vine_2m | climb2-leaf-vines.glb | 104 | hanging vine 2 m | hanging: top attach point on the wall plane |
| SM_Leaf_Vine_3m | climb2-leaf-vines.glb | 156 | hanging vine 3 m | hanging: top attach point on the wall plane |
| SM_Leaf_Vine_4m | climb2-leaf-vines.glb | 200 | hanging vine 4 m | hanging: top attach point on the wall plane |
| SM_Leaf_Curtain_1 | climb2-leaf-vines.glb | 670 | leaf curtain 1.2 m wide, strands to 2.5 m | hanging: top attach point on the wall plane |
| SM_Leaf_Curtain_2 | climb2-leaf-vines.glb | 884 | leaf curtain 1.8 m wide, strands to 3.6 m | hanging: top attach point on the wall plane |
| SM_Leaf_Drape_1 | climb2-leaf-vines.glb | 600 | drape over a ledge lip, 1 m wide, to 2 m below the lip | drape: the lip front-top edge |
| SM_Leaf_Drape_2 | climb2-leaf-vines.glb | 860 | drape over a ledge lip, 1.6 m wide, to 3.2 m below the lip | drape: the lip front-top edge |
| SM_Leaf_MossTuft_1 | climb2-leaf-moss.glb | 176 | hanging moss tuft S, about 0.35 m wide | hanging: top attach point on the wall plane |
| SM_Leaf_MossTuft_2 | climb2-leaf-moss.glb | 304 | hanging moss tuft M, about 0.6 m wide | hanging: top attach point on the wall plane |
| SM_Leaf_MossTuft_3 | climb2-leaf-moss.glb | 448 | hanging moss tuft L, about 0.9 m wide | hanging: top attach point on the wall plane |
| SM_Leaf_Creeper_1 | climb2-leaf-creepers.glb | 270 | flowering creeper 1.6 m down, pink blooms | hanging: top attach point on the wall plane |
| SM_Leaf_Creeper_2 | climb2-leaf-creepers.glb | 404 | flowering creeper 2.4 m down, pink blooms | hanging: top attach point on the wall plane |
| SM_Leaf_Fern_1 | climb2-leaf-bushes.glb | 548 | big fern clump, about 1.4 m across | ground: the base |
| SM_Leaf_Fern_2 | climb2-leaf-bushes.glb | 344 | fern clump, about 1 m across | ground: the base |
| SM_Leaf_Bush_1 | climb2-leaf-bushes.glb | 320 | broad-leaf bush, about 0.9 m | ground: the base |
| SM_Leaf_Bush_2 | climb2-leaf-bushes.glb | 480 | broad-leaf bush, about 1.3 m | ground: the base |
| SM_Leaf_TreeTop_1 | climb2-leaf-trees.glb | 304 | leafy tree top leaning out of a crack, about 1.0 m up, 0.8 m out | crack on the wall plane |
| SM_Leaf_TreeTop_2 | climb2-leaf-trees.glb | 498 | bigger leafy tree top with a side branch crown, about 1.3 m up, 1.0 m out | crack on the wall plane |
| SM_Leaf_Litter_1 | climb2-leaf-litter.glb | 149 | fallen-leaf scatter for a ledge top, 1.3 x 0.6 m, a few pink petals | ground: the base |
| SM_Leaf_Grass_1 | climb2-leaf-grass.glb | 92 | grass tuft for a ledge top, about 0.5 m | ground: the base |
| SM_Leaf_Grass_2 | climb2-leaf-grass.glb | 140 | wide grass tuft, about 0.9 m | ground: the base |
| SM_Leaf_GrassStrip_1 | climb2-leaf-grass.glb | 294 | grass along a ledge lip, 1.6 m, spilling over the edge | drape: the lip front-top edge |
| SM_Leaf_Flowers_1 | climb2-leaf-grass.glb | 180 | pink flower clump, about 0.45 m | ground: the base |
| SM_Leaf_Flowers_2 | climb2-leaf-grass.glb | 292 | bigger pink flower clump, about 0.6 m | ground: the base |

Previews: previews/w1-nature-sheet.jpg (every piece on light-grey rock, the game's 60° lens from a little below and to the side) and previews/w1-nature-wall-mock.jpg (a dense 9:16 wall at about game distance, grey stand-in holds).

## World 2, desert canyon: 2400 tris, climb2-leaf-desert.glb 35 KB
A smaller dry-green subset; the canyon plant kit (climb2-plants.glb) covers the rest.

| Piece | File | Tris | What | Pivot |
|---|---|---|---|---|
| SM_LeafDry_Vine_3m | climb2-leaf-desert.glb | 156 | dry-green hanging vine 3 m | hanging: top attach point on the wall plane |
| SM_LeafDry_Curtain_1 | climb2-leaf-desert.glb | 524 | dry-green leaf curtain 1.2 m wide, to 2.5 m | hanging: top attach point on the wall plane |
| SM_LeafDry_Drape_1 | climb2-leaf-desert.glb | 470 | dry-green drape over a ledge lip, 1 m wide, to 2 m | drape: the lip front-top edge |
| SM_LeafDry_MossTuft_2 | climb2-leaf-desert.glb | 272 | dry-green hanging tuft, about 0.6 m | hanging: top attach point on the wall plane |
| SM_LeafDry_Creeper_1 | climb2-leaf-desert.glb | 254 | dry-green creeper 1.6 m, ochre blooms | hanging: top attach point on the wall plane |
| SM_LeafDry_Bush_1 | climb2-leaf-desert.glb | 288 | dry-green broad-leaf bush, about 0.9 m | ground: the base |
| SM_LeafDry_Fern_2 | climb2-leaf-desert.glb | 344 | dry-green fern clump, about 1 m | ground: the base |
| SM_LeafDry_Grass_1 | climb2-leaf-desert.glb | 92 | dry grass tuft, straw tips, about 0.5 m | ground: the base |

Preview: previews/w2-desert-sheet.jpg (on the peach rock, under the warm canyon sun).

## World 3, snowy mountain: 2280 tris
Files: climb2-snow-pines.glb 14 KB, climb2-snow-shrubs.glb 13 KB

| Piece | File | Tris | What | Pivot |
|---|---|---|---|---|
| SM_Snow_Pine_S | climb2-snow-pines.glb | 212 | small snowy pine, 1.3 m tall | ground: the base |
| SM_Snow_Pine_M | climb2-snow-pines.glb | 308 | medium snowy pine, 2.3 m tall | ground: the base |
| SM_Snow_DwarfPine_1 | climb2-snow-pines.glb | 378 | dwarf-pine clump for a ledge, about 0.9 m wide | ground: the base |
| SM_Snow_DwarfPine_2 | climb2-snow-pines.glb | 586 | wider dwarf-pine clump for a ledge, about 1.5 m wide | ground: the base |
| SM_Snow_Shrub_1 | climb2-snow-shrubs.glb | 136 | snow-dusted shrub, about 0.8 m | ground: the base |
| SM_Snow_Shrub_2 | climb2-snow-shrubs.glb | 220 | bigger snow-dusted shrub, about 1.2 m | ground: the base |
| SM_Snow_Fern_1 | climb2-snow-shrubs.glb | 440 | frosted fern clump, about 1.2 m across | ground: the base |

Preview: previews/w3-snow-sheet.jpg (on dark-grey rock with a snowy ledge, under a cool light).

## Re-make
```
blender -b --factory-startup --threads 4 -P build_leaf.py -- --out <tmp>
blender -b --factory-startup --threads 4 -P build_snow.py -- --out <tmp>
blender -b --factory-startup -P ../plants/qa_plants.py -- --glb <tmp>/climb2-leaf-vines.glb --skills ~/.claude/skills --out qa.json   (per file)
gltfpack -i <tmp>/climb2-leaf-vines.glb -o sports/snow/models/climb/climb2-leaf-vines.glb -cc -kn -km -ke   (per file)
blender -b --factory-startup --threads 4 -P render_leaf.py -- --dir <tmp> --glob 'climb2-leaf-*.glb' --skip desert --rock '#b4b5b1' --light nature --mode sheet|mock --out x.jpg
blender -b --factory-startup --threads 4 -P render_leaf.py -- --dir <tmp> --glob 'climb2-leaf-desert.glb' --rock '#f7dcc0' --light canyon --mode sheet --out x.jpg
blender -b --factory-startup --threads 4 -P render_leaf.py -- --dir <tmp> --glob 'climb2-snow-*.glb' --rock '#585c62' --light snow --snow --mode sheet --out x.jpg
```
