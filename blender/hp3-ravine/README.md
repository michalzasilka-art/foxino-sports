# Halfpipe EXTREME, part 2: the ravine (Blender D, 22 Dec 2026)

Narrow walls of rock and ice, two rivers with broken ice, the frozen waterfall, the snow tunnel with its steel bars, the last gorge. s 306 to 625 of the course. The rock is Blender F's (`../hp3-mountain/vol.py, mt_lib.py, stone.py`, unchanged copies), so both halves look like one mountain.

## Into the game
```js
import { addRavine } from './hp3ravine.js?v=1';
MT = await addMountain(E, T, W, { low: LOW, part2: false, only: [...] });   // Blender F's helper on hp3/f: leaves out his river-1, river-2, ice-fall, gorge, tunnel and the crags from s 300
await addRavine(E, T, W, { low: LOW });                                       // once, after makeWorld() and after addMountain()
```
Nothing else is needed. It puts the pieces in the place of the stand-ins, melts them with `W.melt`, joins far stretches into one mesh per material (it wraps `W.draw` for that), and takes the forest away where rocks stand (`W.field.pieces`, about 110 trees and stones). Without `W.melt` it works too, with more draws.

## Files
| | |
|---|---|
| `rv_lib.py` | the straight space (x = metres to his left, height over the line, metres along) and `bend()` onto the course; ice sheets, icicles, bars, keep-out check |
| `tunnel.py` | tunnel s 506 to 566: plates of ice and rock, arches, three holes in the roof, both mouths, snow hill, three bars |
| `gorges.py` | river-1, river-2, frozen waterfall, last gorge |
| `walls.py` | the walls between them, each in two halves |
| `ravine.py` | `blender -b --factory-startup -P ravine.py -- <out> [tunnel gorges walls]` |
| `pack.cjs` | `node pack.cjs <out>`: gltfpack into `sports/snow/models/hp3/rv-*.glb` and the places of the rocks into `hp3ravine.js` |

After a change of COURSE.json: build, pack, raise `V` in `hp3ravine.js`.

## Numbers (game in Node, hp3/c4 18dd959 + hp3/f 6660da7 + this)
- The nine files: 588 KB packed.
- All of the ravine in one view: at most 17,412 triangles (s 392, limit 18,000), on Low 15,271.
- Whole picture between s 308 and 604: at most 63,168 (right answers), 78,078 (wrong answers, with rivals). On Low 50,548 and 67,038.
- Draws in the whole picture, this ravine / the one before: s 240 77/83, s 340 86/86, s 392 100/97, s 440 90/90, s 465 88/87, s 505 95/84.
- Nothing of it comes between him and the lens in either ride.

## Checked
- Asset QA of every file. No empty faces, no NaN. What it still lists:
  - "floating part": snow caps, ice floes, icicles (meant so)
  - overlapping pairs: 1 in cave_a, 3 in wall_1a, 2 in wall_2a, all at the foot of ice curtains or plates and facing away from each other; 2 edges with inconsistent winding in cave_b
  - shading normals against the face on ribs of the ice curtains (up to 43 in one wall)
- Backs of faces seen from the real lens: 0.07 % in both rides.
- Nearest to the lens: 0.56 m (snow at the edge of river-2, s 458), and 0.28 m (end of the right bar, s 550, only with wrong answers; the place of the bar is from COURSE.json).

## Not checked
In a browser, on a phone, with the real frame rate.

## Good to know
- With right answers the lens hangs on his left and looks to the right and down: the far wall on the right (d +3 to +13) is what one sees at the big gap, so the waterfall hangs there, not at d −17.
- After the tunnel no lens looks into the last gorge on his right today.
- `stone.build` leaves out faces that look down. What one sees from below needs `Roof` (rv_lib.py).
