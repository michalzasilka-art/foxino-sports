# Paddling, the new one: models of Blender D
Everything is made by script, in the game's own metres (x = to his LEFT, y up, z ahead, water y 0). No Blender window needed.

| file | what |
|---|---|
| `boats.py` | the five dragon boats → `sports/snow/models/paddling2/boats.glb` |
| `hull.py` / `heads.py` | hull with scales in relief, rail, decks, benches, drum / the five heads and tails |
| `pdl.py`, `vol.py` | mesh tools and the direct GLB writer / Blender F's volumes (soft shapes that grow into each other) |
| `qa.py` | blender-asset-qa for every root node, and the numbers of the boats against the plan |
| `rock.py` (with `stone.py`) | the fangs of the rapids and the walls of the narrows → `rapids.glb`, `narrows.glb` |
| `wood.py` | footbridge, boathouse with slipway, jetty → `bridge.glb`, `boathouse.glb` |
| `land.py` | the course and Coder 1's ground for the scripts above; `look/land.cjs <out>/land.glb` writes that ground first |
| `pack.cjs` | gltfpack (meshopt, names stay) |
| `look/pic.cjs` | a picture of any of these GLBs in the fjord's light without graphics card (`friend: 1` = Coder 1's colour change) |

    blender -b --factory-startup -P boats.py -- <out>            # all five and boats.glb (names behind it: only those)
    blender -b --factory-startup -P qa.py -- <out>/boats.glb boats
    node pack.cjs <out> boats

## boats.glb
`Boat_<team>` (fox, bear, hare, rob, owl) at the origin, bow +z, with the children `Head_<team>` > `Jaw_<team>`, `Tail_<team>`, `Drum_<team>`; `Boat_<team>_far` is one mesh. Pivots: head = foot of the neck (0, 0.92, 4.80), jaw = its hinge, tail (0, 0.86, −4.80), drum = its foot on the floor. The jaw is modelled wide open; `jaw.rotation.x` about −0.30 closes it nearly, +0.10 is a roar.
Triangles near / far: fox 4,508 / 1,020 · bear 3,573 / 912 · hare 3,685 / 892 · rob 2,716 / 990 · owl 3,787 / 890. Materials `M_ToyShiny` and `M_ToyWood` (floor, benches, ribs).
QA: no z-fighting on fox, bear, hare, owl (rob: one pair of triangles inside his closed jaw), nothing loose; edges that three faces share (scales, rail and plates meet in one line) are counted by the script as "winding", there is no face that looks the wrong way. The far boats carry their scales as colour cells 5 cm in front of a plain side.

## The fjord: rapids.glb, narrows.glb, bridge.glb, boathouse.glb
Every root node already has its place in the game (`position` = where the course is at its own s, no turn): add the scene as it is. `<name>_far` is the light one of the same piece at the same place: show one of the two. The far ones are close enough to the near ones for the whole Low setting.

| node | where | triangles near / far |
|---|---|---|
| `Rapids_L`, `Rapids_R` | s 163 to 207; nearest rock to the middle 11.1 / 10.9 m; tops lean out to 9.8 m, but only over 5 m height. Left bank free from s 183.4 to 192.6 (waterfall) | 2,132 / 923, 2,710 / 1,178 |
| `Narrows_L`, `Narrows_R` | s 330 to 397; nearest rock 12.7 m; highest 27.5 m. Right bank free from s 347 to 353 (waterfall) | 3,669 / 1,306, 3,020 / 1,077 |
| `Footbridge` | s 366; lowest point (lanterns) 9.17 m over the water. Its floor: height 10.02 + 0.85 (1 - (d / 14.9)^2), 1.6 m wide between the rails, d from -13 to 13 | 2,332 / 1,020 |
| `Boathouse` | left, s 55 to 70, house 7 m high from d 20.2, slipway to d 15.5, jetty to d 12.9 at s 69 | 1,994 / 836 |

Materials: `M_ToyStone`, `M_ToySnow`, `M_ToyShiny` (wet foot, ice, paint), `M_ToyWood`, `M_ToyGlow` (lanterns, window).
QA: narrows, footbridge, boathouse and the far rapids pass. `Rapids_R` has one "floating" part: a boulder that stands alone in the water (its foot is 1.3 m under it).
