# The fjord's ice and gates (Blender C, 23 Dec 2026)

Everything is written in numbers (numpy); Blender only gives its Python and its rays. All in game metres with the place already in: x = left, y up, z ahead.

| File | What |
|---|---|
| `ice.py` | `ice.glb`: Ice_1 to 3 (s 236 to 330, right shore), the tower Calf_1 to 3 (s 278, d -20.5), Scar behind it |
| `gates.py` | `gates.glb`: Gate_start (s 0), Gate_finish (s 450), Pontoon_start (five pieces behind the boats, middle at s -15) |
| `fj_lib.py` | convex bodies that can be cut, split and get soft edges; the course; shade in the corners; hidden faces away; GLB writer |
| `qa.py` | blender-asset-qa on every node, both levels |
| `pack.cjs` | gltfpack, then packed = built (boxes, triangles, places) |
| `land.mjs` | the game's own land worked out in Node, as background for pictures |
| `look/pic.cjs` | pictures in the game's light without graphics card (Blender D's tool; new: land, places as { s, d, y }, lod) |

```
blender -b --factory-startup -P ice.py -- raw.glb        (about 1.5 minutes)
blender -b --factory-startup -P qa.py -- raw.glb
node pack.cjs raw.glb ../../../sports/snow/models/paddling2/ice.glb
node land.mjs land.json && node look/pic.cjs scene.json out.png
```

Triangles High / Low (`_LOD1`): Ice_1 1,839 / 556 · Ice_2 2,279 / 646 · Ice_3 2,339 / 718 · Scar 470 / 118 · Calf_1 256 / 108 · Calf_2 276 / 56 · Calf_3 366 / 128 · Gate_start 2,780 / 1,448 · Gate_finish 2,392 / 1,368 · Pontoon_start 928 / 158.

Traps: hidden faces of the ice are taken away for places on the water only (s 60 to 431, d -9 to 9, up to 5 m high), so a camera behind or high above the glacier sees holes; flat discs get the shiny highlight all over (eyes: normals like on a ball); the white squares and the star glow, because he comes from the shady side.
