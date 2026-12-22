# The mountain in the game: parts 1 and 2 (Blender F, 22 Dec 2026)

Models: `sports/snow/models/hp3/*.glb` (14 files, 544 KB) and `far.webp` (204 KB, the light of the far mountains). Helper: `sports/snow/hp3mountain.js`. Built against COURSE.json 1.2 (hp3/c4 `07fbf9d`), checked again in hp3/c4 `c851a1d` with the new snow and the kits.

Pictures: `previews/pieces-ride.png` (the game's cameras, made without a browser) and `previews/pieces-start-screen.jpg` (real browser: the start screen with the helicopter).

## New, late on 22 Dec

1. **The ring of far mountains** (`far`): a real range, with the evening sun, its shadows, snow and rock baked into one small picture. In the game four thin walls carry it, cut along the crests. It follows `W.night`: gold, blue hour with pink last light, night. At most 1,322 triangles in one picture. New above, old below: `previews/far-ring-new-above-old.png`. **It is switched on by the word `'far'` in the `only` list of `addMountain` in hp3.js.**
2. **The breaking face** (`slabs`): 231 thick plates with deep blue walls and dark cracks. A plate bursts out as soon as nobody has to ride over it any more, beside every line at once, on a line right behind the last board. Near the lens it stays down.
3. **What whips past him** (`close`): 20 rock teeth and snow fins in the first 110 m. The nearest passes him at 1.5 m; closer is not possible, the others ride 1.3 m beside him.
4. **The helicopter**: a cabin with seats, harness, light and windows, a rescue winch, intakes, blade holders and links.

5. **The two breaking edges** (`cornice` s 14, `cliff-1` s 120): where the four fly through, the snow stands on a ledge about 0.9 m under the edge. Before, it covered the board (Coder 5 measured it). Now at least 0.18 m of air under each board, on the cliff 0.40 m, all right, all wrong and mixed: `FRAMES=edge.cjs`. Picture: `previews/edges-free-board.png`.

Checked in hp3/c4 `c22d3f2`: every frame from the start to s 122, nobody touches a tooth or a plate (least 0.19 m free), nothing stands between him and the lens (`FRAMES=touch.cjs`).

## Part 2 twice: mine and Blender D's

The lead gave the ravine to Blender D while mine was already done. `addMountain(E, T, W, { low, part2: false })` leaves out river-1, river-2, ice-fall, gorge, tunnel and the crags from s 300 on, and does not touch their stand-ins, so `addRavine()` of Blender D (`hp3ravine.js`) can come right after it. Both in one picture: `previews/ravine-two-versions.png` (top mine, bottom Blender D). My advice: take Blender D's, it is a real ravine with tall walls on both sides.

Test: `PART2=0 RAVINE=1 node ingame.cjs ...` with hp3ravine.js in the game folder and the rv-*.glb beside my models.

## Into the game: one line, right after makeWorld()

```js
import { addMountain } from './hp3mountain.js?v=5';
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
| cornice | the breaking edge at s 14, with the notch they fly through | 744 / 130 |
| slabs | `Plates_I` (on the run), `Plates_O` (beside), `Cracks`; the helper finds the single plates again | 12,096 + 5,786 in the file, 3,200 to 7,100 in one picture |
| close | `tooth_a` to `tooth_c`, `fin_a`, `fin_b`; places in `NEAR` | 108 to 218 each |
| cliff-1 | rock face of the 9 m drop, s 120 | 1,200 / 460 |
| towers | `Tower_L`, `Tower_R` (the gap is 4.5 m free on each side) | 615 + 599 / 474 |
| crags | `crag_a` to `crag_d` | 290 to 500 / 70 to 160 |
| crevasse | s 282, with ice towers and snow bridges beside his flight. The wall he jumps at stands in storeys of old ice, each its own blue, snow on the ledges (`layers=` in `chasm()`) | 3,403 / 1,785 |
| river-1, river-2 | the two canyons with broken ice | 2,306 and 2,312 / 1,158 and 1,049 |
| ice-fall | the frozen waterfall | 705 / 211 |
| tunnel | `Ice`, `Snow`, `Rail_L`, `Rail_M`, `Rail_R` | 1,852 |
| gorge | the way out of part 2 | 1,593 / 703 |
| helicopter | `helicopter_body`, `Rotor` (turns around y), `TailRotor` (turns around z) | 2,466 |
| far | four walls in 12 pieces + the valley floor, `far.webp` 3,072 x 1,024 | 2,966, at most 1,322 in one picture |

The whole picture with everything, measured over a ride of 749 m in Edge with hp3/c4 `c22d3f2` and all my pieces switched on: at most 70,337 triangles and 68 draws (at s 85), 56 frames per second, no errors (limit 100,000).
Over the lead's limit for one piece: slabs (1,200), cliff (700), river canyons, crevasse and tunnel (1,200). They fill the picture where they stand, and both parts stay under their total.

## For the action (Coder 5)

- `M.slabs.plates[i] = { s, d, k }` (no object of its own any more), `M.slabs.pose(i, k)`: k 0 = lies in the snow, 1 = broken out. `M.slabs.front(s)`: how far down the break has run; which plate then bursts out is decided in `ride()`.
- `M.slabs.auto = false`: then only you move it.
- Room for the cloud, measured: left s 58 to 110 (5 to 25 m) and both looks back are free. In the gorge five low rock teeth stand on the edge at s 566, 572, 590, 597, 604, 12 to 15 m on his right. Their tops stay below the run, the last one is about 0.6 m above it.
- Helicopter: x = forwards, riders stand on the skid at z 0, the cabin wall is 0.35 m behind them. The second skid is at z -2.72, not -1.9.

## Tools

- `blender -b --factory-startup -P pieces.py -- <game>/blender/hp3 <out> [jobs]`, `heli.py -- <out>`, `far.py -- <out>`, then `node pack.cjs <out>`
- `qa.py`: the asset check. `check.cjs`: every point against the course's own keep-out rules.
- `foot.cjs`: does every rock stand in the snow, also where the hill falls 45 degrees along the run.
- `touch.cjs`: the near-miss check. `ALL=1 SHOTS=122 SW=20 SHH=40 COLS=1 SS=1 MODE=right FRAMES=<full path>/touch.cjs node ingame.cjs <game folder> <folder with the .glb files> <picture.png>`. MODE is right, wrong or mix (his answers). It prints the smallest gap between each rider or the lens and the teeth, fins and plates up to s 125; riders in the air are left out.
- `edge.cjs`: the air between each board and the snow of the two edges, called the same way (`SHOTS=128`).
- `FAR=1 FARDIR=<out folder of far.py>` in front of `ingame.cjs` draws the ring as well.
- `ingame.cjs`: pictures from the game's cameras without a browser. `serve.cjs`: the real game with these pieces for a browser.
- gltfpack needs `-kn -km`. It sorts the triangles anew: the helper sorts the cracks again after loading.

## What the asset check still lists, and why it stays

- slabs: the cracks of two plates overlap by millimetres, dark on dark. `close`: the pieces "z-fight" only in the file, where all of them stand on one spot; in the game each has its own place. Helicopter: three windows of the cabin are single faces before the wall.
- river-1, river-2: ice plates "float" (they lie on the game's water plane).
- Open undersides below the ground everywhere: nobody can see them.
