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
| `front.py -- <boats.glb>` | is there a hole in a boat? (rays from all round) |
| `pack.cjs` | gltfpack (meshopt, names stay) |
| `look/pic.cjs` | a picture of any of these GLBs in the fjord's light without graphics card (`friend: 1` = Coder 1's colour change) |

    blender -b --factory-startup -P boats.py -- <out>            # all five and boats.glb (names behind it: only those)
    blender -b --factory-startup -P qa.py -- <out>/boats.glb boats
    node pack.cjs <out> boats

## boats.glb
`Boat_<team>` (fox, bear, hare, rob, owl) at the origin, bow +z, with the children `Head_<team>` > `Jaw_<team>`, `Tail_<team>`, `Drum_<team>`; `Boat_<team>_far` is one mesh. Pivots: head = foot of the neck (0, 0.92, 4.80), jaw = its hinge, tail (0, 0.86, −4.80), drum = its foot on the floor. The jaw is modelled wide open; `jaw.rotation.x` about −0.30 closes it nearly, +0.10 is a roar.
Triangles near / far: fox 4,508 / 1,080 · bear 3,573 / 960 · hare 3,685 / 944 · rob 2,716 / 1,058 · owl 3,787 / 1,188. Materials `M_ToyShiny` and `M_ToyWood` (floor, benches, ribs).
QA: asset QA still says FAIL for every boat, for two reasons that were looked at: (1) edges that three or more faces share (scales, rail and plates meet in one line) are counted as "winding"; (2) rob: one pair of triangles inside his closed jaw. Nothing is loose. Because the script cannot tell such an edge from a real hole, `front.py` shoots 40,000 rays at each boat from all round and counts where one sees the back of a face with nothing right behind it: under 0.9 % everywhere (0.3 to 0.4 % on the near boats), most of it single rays at edges and spikes; the pictures from all round show no hole. The first far boats had 3 to 6 % there and real holes (bear's forehead, hare's crown, slits under the rail): Decimate's symmetry folds one side when there are few triangles, so the far heads are now one closed half and its mirror image.

## The fjord: rapids.glb, narrows.glb, bridge.glb, boathouse.glb
Every root node already has its place in the game (`position` = where the course is at its own s, no turn): add the scene as it is. `<name>_far` is the light one of the same piece at the same place: show one of the two. The far ones are close enough to the near ones for the whole Low setting.

| node | where | triangles near / far |
|---|---|---|
| `Rapids_L`, `Rapids_R` | s 162 to 207, back to 24 m from the middle; nearest rock to the middle 11.1 / 10.9 m; tops lean out to 9.8 m, but only over 5 m height. Left bank free from s 183.4 to 192.1 (waterfall) | 2,127 / 921, 2,710 / 1,178 |
| `Narrows_L`, `Narrows_R` | s 323 to 400.5, back to 32 m from the middle; nearest rock 12.7 m; highest 27.5 m. Right bank free from s 347.7 to 352.4 (waterfall) | 3,669 / 1,306, 2,935 / 1,046 |
| `Footbridge` | s 366; lowest point (lanterns) 9.17 m over the water. Its floor: height 10.02 + 0.85 (1 - (d / 14.9)^2), 1.6 m wide between the rails, d from -13 to 13 | 2,332 / 1,020 |
| `Boathouse` | left, s 58 to 70.6, back to d 29, house 7 m high from d 20.2, slipway to d 15.5, jetty to d 12.9 at s 69 | 2,106 / 880 |

Materials: `M_ToyStone`, `M_ToySnow`, `M_ToyShiny` (wet foot, ice, paint), `M_ToyWood`, `M_ToyGlow` (lanterns, window).
QA: narrows, footbridge, `Rapids_L` and both far rapids pass. `Rapids_R` has one "floating" part: a boulder that stands alone in the water (its foot is 1.3 m under it). `Boathouse` 4 and `Boathouse_far` 3 "winding" edges: places where three faces meet.
