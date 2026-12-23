# Paddling, the new one: models of Blender D
Everything is made by script, in the game's own metres (x = to his LEFT, y up, z ahead, water y 0). No Blender window needed.

| file | what |
|---|---|
| `boats.py` | the five dragon boats → `sports/snow/models/paddling2/boats.glb` |
| `hull.py` / `heads.py` | hull with scales in relief, rail, decks, benches, drum / the five heads and tails |
| `pdl.py`, `vol.py` | mesh tools and the direct GLB writer / Blender F's volumes (soft shapes that grow into each other) |
| `qa.py` | blender-asset-qa for every root node, and the numbers of the boats against the plan |
| `pack.cjs` | gltfpack (meshopt, names stay) |
| `look/pic.cjs` | a picture of any of these GLBs in the fjord's light without graphics card (`friend: 1` = Coder 1's colour change) |

    blender -b --factory-startup -P boats.py -- <out>            # all five and boats.glb (names behind it: only those)
    blender -b --factory-startup -P qa.py -- <out>/boats.glb boats
    node pack.cjs <out> boats

## boats.glb
`Boat_<team>` (fox, bear, hare, rob, owl) at the origin, bow +z, with the children `Head_<team>` > `Jaw_<team>`, `Tail_<team>`, `Drum_<team>`; `Boat_<team>_far` is one mesh. Pivots: head = foot of the neck (0, 0.92, 4.80), jaw = its hinge, tail (0, 0.86, −4.80), drum = its foot on the floor. The jaw is modelled wide open; `jaw.rotation.x` about −0.30 closes it nearly, +0.10 is a roar.
Triangles near / far: fox 4,488 / 1,012 · bear 3,573 / 912 · hare 3,685 / 892 · rob 2,716 / 990 · owl 3,787 / 890. Materials `M_ToyShiny` and `M_ToyWood` (floor, benches, ribs).
QA: no z-fighting on fox, bear, hare, owl (rob: one pair of triangles inside his closed jaw), nothing loose; edges that three faces share (scales, rail and plates meet in one line) are counted by the script as "winding", there is no face that looks the wrong way. The far boats carry their scales as colour cells 5 cm in front of a plain side.
