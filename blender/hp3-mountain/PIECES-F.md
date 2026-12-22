# The mountain in the game: parts 1 and 2 (Blender F, 22 Dec 2026)

Models: `sports/snow/models/hp3/*.glb` (13 files, 439 KB). Helper: `sports/snow/hp3mountain.js`. Built against COURSE.json 1.2 (hp3/c4 `07fbf9d`), checked again in hp3/c4 `c851a1d` with the new snow and the kits.

Pictures: `previews/pieces-ride.png` (the game's cameras, made without a browser) and `previews/pieces-start-screen.jpg` (real browser: the start screen with the helicopter).

## Part 2 twice: mine and Blender D's

The lead gave the ravine to Blender D while mine was already done. `addMountain(E, T, W, { low, part2: false })` leaves out river-1, river-2, ice-fall, gorge, tunnel and the crags from s 300 on, and does not touch their stand-ins, so `addRavine()` of Blender D (`hp3ravine.js`) can come right after it. Both in one picture: `previews/ravine-two-versions.png` (top mine, bottom Blender D). My advice: take Blender D's, it is a real ravine with tall walls on both sides.

Test: `PART2=0 RAVINE=1 node ingame.cjs ...` with hp3ravine.js in the game folder and the rv-*.glb beside my models.

## Into the game: one line, right after makeWorld()

```js
import { addMountain } from './hp3mountain.js?v=1';
const M = await addMountain(E, T, W, { low: LOW });        // swaps the stand-ins, adds the rocks beside the run, the far mountains and the helicopter
```

It wraps `W.draw`, so nothing else is needed. It does four things you should know:

- **The frozen waterfall stands somewhere else:** s 455.4, d +13.2, on the far wall of the second river. At d -17 no camera ever saw it. The stand-in is emptied.
- **`W.far` is replaced completely**, the valley too. It has its own shader and follows `W.night` (gold, blue, night).
- **17 + 10 rocks beside the run** (`CRAGS` in the helper). About 15 trees have their foot inside a rock (s 320 to 335, s 398 to 428 and s 497 mostly). They are nearly all hidden; leave them out when you plant again.
- **Please plant fewer trees at s 562 to 604, d 6 to 30 on his right.** The forest hides the gorge there.

## What there is

| File | Nodes | Triangles near / far |
|---|---|---|
| cornice | the breaking edge at s 14 | 744 / 130 |
| slabs | 17 plates + `Cracks` | 935 + 1,464 |
| cliff-1 | rock face of the 9 m drop, s 120 | 1,338 / 468 |
| towers | `Tower_L`, `Tower_R` (the gap is 4.5 m free on each side) | 615 + 599 / 474 |
| crags | `crag_a` to `crag_d` | 290 to 500 / 70 to 160 |
| crevasse | s 282, with ice towers and snow bridges beside his flight. The wall he jumps at stands in storeys of old ice, each its own blue, snow on the ledges (`layers=` in `chasm()`) | 3,403 / 1,785 |
| river-1, river-2 | the two canyons with broken ice | 2,306 and 2,312 / 1,158 and 1,049 |
| ice-fall | the frozen waterfall | 705 / 211 |
| tunnel | `Ice`, `Snow`, `Rail_L`, `Rail_M`, `Rail_R` | 1,852 |
| gorge | the way out of part 2 | 1,593 / 703 |
| helicopter | `helicopter_body`, `Rotor` (turns around y), `TailRotor` (turns around z) | 1,720 |
| far | the ring in 12 pieces + the valley | 3,363, about 1,900 in one picture |

My pieces in one picture: at most about 11,900 in part 1 (limit 15,000) and 10,900 in part 2 (limit 18,000). The whole picture with everything: 67,000 to 74,000 at three places measured in a real browser (limit 100,000).
Over the lead's limit for one piece: cliff (700), river canyons, crevasse and tunnel (1,200). They fill the picture where they stand, and both parts stay under their total.

## For the action (Coder 5)

- `M.slabs.plates[i] = { o, s, d, k }`, `M.slabs.pose(i, k)`: k 0 = lies in the snow, 1 = broken out. `M.slabs.cracks(s)`: the cracks are seen down to s. `M.slabs.front(s)`: both together.
- By itself the break runs down the face ahead of him from s 38. `M.slabs.auto = false`: then only you move it.
- Room for the cloud, measured: left s 58 to 110 (5 to 25 m) and both looks back are free. In the gorge five low rock teeth stand on the edge at s 566, 572, 590, 597, 604, 12 to 15 m on his right. Their tops stay below the run, the last one is about 0.6 m above it.
- Helicopter: x = forwards, riders stand on the skid at z 0, the cabin wall is 0.35 m behind them. The second skid is at z -2.72, not -1.9.

## Tools

- `blender -b --factory-startup -P pieces.py -- <game>/blender/hp3 <out> [jobs]`, `heli.py -- <out>`, then `node pack.cjs <out>`
- `qa.py`: the asset check. `check.cjs`: every point against the course's own keep-out rules.
- `foot.cjs`: does every rock stand in the snow, also where the hill falls 45 degrees along the run.
- `ingame.cjs`: pictures from the game's cameras without a browser. `serve.cjs`: the real game with these pieces for a browser.
- gltfpack needs `-kn -km`. It sorts the triangles anew: the helper sorts the cracks again after loading.

## What the asset check still lists, and why it stays

- slabs: 17 plates "float" (they are separate, they lie on the game's snow). `Cracks`: 7 tiny faces are turned the other way, 4 pairs overlap by millimetres.
- river-1, river-2: ice plates "float" (they lie on the game's water plane).
- Open undersides below the ground everywhere: nobody can see them.
