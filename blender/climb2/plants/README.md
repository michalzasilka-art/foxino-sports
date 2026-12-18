# Jungle Climb plant kit: `climb2-plants.glb` (B2, 18 Dec 2026)

The vegetation the climb game scatters on the jungle wall, beside the hold ladder (never on it).
`sports/snow/models/climb/climb2-plants.glb`, meshopt (`gltfpack -cc -kn -km -ke`), one 1024 px WebP atlas inside.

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
