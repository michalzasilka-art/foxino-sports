# Halfpipe EXTREME, part 2: the ravine (Blender D, 22 Dec 2026)

Narrow walls of rock and ice, two rivers with broken ice, the frozen waterfall, the snow tunnel with its steel bars, the last gorge. s 306 to 625 of the course. The rock is Blender F's (`../hp3-mountain/vol.py, mt_lib.py, stone.py`, unchanged copies), so both halves look like one mountain.

## Into the game
```js
import { addRavine } from './hp3ravine.js?v=1';
MT = await addMountain(E, T, W, { low: LOW, part2: false, only: [...] });   // Blender F's helper on hp3/f: leaves out his river-1, river-2, ice-fall, gorge, tunnel and the crags from s 300
await addRavine(E, T, W, { low: LOW, shade: SH });                            // once, after makeWorld() and after addMountain()
```
Nothing else is needed. It puts the pieces in the place of the stand-ins, melts them with `W.melt`, joins far stretches into one mesh per material (it wraps `W.draw` for that), takes the forest away where rocks stand (`W.field.pieces`) and plants its own there: 1,085 of Blender G's spruces on top of the walls and in the gaps, only where the lens can see them (every third one is left out on Low). `shade: SH` gives them their shadows on the snow; without it they stand without. On Low the last gorge is left out. Without `W.melt` it works too, with more draws.

## Files
| | |
|---|---|
| `rv_lib.py` | the straight space (x = metres to his left, height over the line, metres along) and `bend()` onto the course; ice sheets, icicles, bars, keep-out check |
| `tunnel.py` | tunnel s 506 to 566: plates of ice and rock, arches, three holes in the roof, both mouths, snow hill, three bars |
| `gorges.py` | river-1, river-2, frozen waterfall, last gorge |
| `walls.py` | the walls between them, each in two halves |
| `forest.py` | the places of the spruces: foot on rock or snow, out of the keep-outs, seen by the lens |
| `ravine.py` | `blender -b --factory-startup -P ravine.py -- <out> [tunnel gorges walls]` |
| `pack.cjs` | `node pack.cjs <out>`: gltfpack into `sports/snow/models/hp3/rv-*.glb` and the places of the rocks and spruces into `hp3ravine.js` |

After a change of COURSE.json: build, pack, raise `V` in `hp3ravine.js`.

## Numbers (game in Node, hp3/c4 210b676 with Blender G's village + hp3/f a1fe674 + this)
- The nine files: 588 KB packed.
- All of the ravine in one view: at most 16,639 triangles (s 400, limit 18,000), on Low 14,807.
- The forest on the walls is not in that number: its trees belong to the game's field and keep to its budget (at most 15,600 for all trees and small rocks in one view).
- Whole picture between s 308 and 604: at most 69,762 (right answers), 83,970 (wrong answers, with rivals). On Low 51,304 and 67,591.
- Draws in the whole picture: 84 to 95.
- Nothing of it comes between him and the lens in either ride.

## Checked
- Asset QA of every file. No empty faces, no NaN. What it still lists:
  - "floating part": snow caps, ice floes, icicles (meant so)
  - overlapping pairs: 1 in cave_a, 3 in wall_1a, 2 in wall_2a, all at the foot of ice curtains or plates and facing away from each other; 2 edges with inconsistent winding in cave_b
  - shading normals against the face on ribs of the ice curtains (up to 43 in one wall)
- Backs of faces seen from the real lens: 0.07 % in both rides.
- Nearest to the lens: 0.56 m (snow at the edge of river-2, s 458), and 0.53 m (end of the right bar, s 549, only with wrong answers; the bar ends 0.5 m before the place in COURSE.json, measured in hp3/c4 49dddf1).

## Not checked
In a browser, on a phone, with the real frame rate.

## Good to know
- With right answers the lens hangs on his left and looks to the right and down: the far wall on the right (d +3 to +13) is what one sees at the big gap, so the waterfall hangs there, not at d −17.
- After the tunnel no lens looks into the last gorge on his right today.
- `stone.build` leaves out faces that look down. What one sees from below needs `Roof` (rv_lib.py).

## 23 Dec 2026

The rocks end at s 594.5 (`VILLAGE` in `walls.py`), where the first houses stand: 148 rocks and 1,110 spruces. Only `rv-walls-4.glb` and the places in `hp3ravine.js` have changed.
