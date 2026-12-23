# TINY TEAM 2 · planet 2 HOT & COLD: the fine kit (Blender C, 23 Dec 2026)
The level is a zip that is the line of the split screen. Before the slider it is closed, behind him it is open. At the end it is closed, and the line between the two pictures falls.
Files: `tinyteam2/models/hotcold.glb` (749 kB, 48 pieces and 44 far forms), `hotcold.json` (sizes, triangles, names), `tinyteam2/zip.js` (closes the zip in the game). Pictures: notes `tinyteam/future/c/planet2/2-level.jpg`, `3-pieces.jpg`.
Axes as in the platform kit: y up, metres, the players walk to +z, **+x is on their LEFT = hot = Foxino**, -x = cold = Rob. Names: `hot-…` and `cold-…`, far form `…-far`.

## Load
```js
import { makeKit } from './kit.js?v=1'; import { makeZip } from './zip.js?v=1';
const g = await loader.loadAsync('./models/hotcold.glb?v=1');          // not loadKit(): it keeps ONE file for all levels and would give you the platform kit
const HC = makeKit(g.scene, { low });
HC.add('hot-mesa-2', { x: 20, z: 24 }); HC.add('cold-mesa-2', { x: -20, z: 24 });
const zip = makeZip(HC, ['start', 'closed', 'closed', 'bend-left', 'closed', 'closed', 'end'], { z: -6, low });
scene.add(HC.done(), zip.root);
const slider = HC.thing('slider', { colours: {} }); scene.add(slider);
zip.set(p); const s = zip.place(p); slider.position.set(s.x, s.y, s.z); slider.rotation.y = s.turn;     // p goes from zip.first to zip.last
```
**One line in `future.js` is needed first (Coder 3):** a material with a number keeps its own colour. In `meaning()`: `own = f[2] ? o.colours && o.colours[f[2]] : kind === 'colour' ? o.colour : kind === 'matt' ? o.ground : null`. Without it `HC.add` paints sand, stone and snow in the ground colour.

## The zip
- Pieces: `zip-start`, `zip-closed`, `zip-open`, `zip-end` are 4 m long (z -2 to 2), `zip-half`, `zip-bend-left`, `zip-bend-right` 8 m (z -4 to 4). A bend goes 4 m to its side; its ground is as wide as both its ends together. Every piece has two children, `…-hot` and `…-cold`.
- Closed: the hems lie at x = ±2, one can walk over everything. Open: each side is 4 m further out, 8 m of nothing between the tapes. The ground ends at x = ±8 (there `hot-ground` goes on). Walls go 5.6 m down.
- `zip.js`: `set(p)` moves only the two or three pieces near the slider (0.1 ms, at most 3.4 ms on this PC), `gap(z)` = how far each side is away, `line(z)` = where the line is, `hole(x, z)` = true where nobody can stand. The first piece must be `start`, the last `end`; the zip closes again by itself towards the end piece.
- `zip-half` is for still pictures. In the game `zip.js` makes the half itself.

## The slider (2,846 triangles, far 524)
He looks at the players; the closed zip comes out under his chin. 5.2 m wide, 5.3 m long, eyes 3.4 m high.
| node | moves | values |
|---|---|---|
| `slider-body` (upper half with everything on it; hinge at the back) | rotation.x | 0 shut · 0.10 friendly · 0.30 laughs |
| `slider-jaw` | lies on the zip | |
| `slider-ring` | rotation.x | 0 stands · 0.5 somebody pulls |
| `slider-stalk-1` (hot), `-2` (cold) | rotation.z | outwards -0.12 / +0.12 · hang inwards +0.2 / -0.2 |
| `slider-eye-1`, `-2` | rotation.y, rotation.x | ±0.4 looks round |
| `slider-eye-N-upper` | rotation.x | 0 · wide +0.12 · tired -0.55 · blink -0.80 |
| `slider-eye-N-lower` | rotation.x | 0 · wide -0.35 · blink +0.50 |
| `slider-grip-1` (Foxino), `-2` (Rob) | position.x | ±2.24 · pulled out ±2.42 |

Turquoise on him means: here one can hold on.

## Pairs: one outline, hot and cold
| hot | cold | name |
|---|---|---|
| sandstone hill with a vein of lava | snow hill with a vein of clear ice | `mesa-1` (2.6 m high), `-2` (5.2), `-3` (10.4). The top is flat: one can stand on it |
| volcano | ice volcano | `volcano` (11 m), `volcano-small` (2.6 m) |
| lava lake with plates of crust | ice lake with floes of snow | `pool`, `pool-small`. The plates are 15 cm high |
| hot stones | crystals | `stones-1`, `stones-2` |
| sand dune | snow cushion | `dune-1`, `dune-2` |
| lava fall | frozen fall | `fall`: 5.2 m high, fits `mesa-2`, its back is at z = 0.3, it comes out to -z |
| drops of lava | icicles | `drips`: y = 0 is the edge they hang from |
| geyser | frozen fountain | `geyser`; child `…-jet`: scale.y 0 to 1 lets the water rise (6.4 m) |
| land | land | `ground` (16 x 16 m), `shore` (16 m, the edge of the small planet, falls away to the outside), `hills` (64 m of far land, background only) |

The land pieces have the same points on both sides, the halves of the planet are mirror images.

## First and last picture
- First: `planet-hot` at x = +17, rotation.y = -0.95; `planet-cold` at x = -17, rotation.y = +0.95 (radius 15). Between them `heart` (radius 3.3) at z = -7, scale 1.25, `heart-awake` hidden. Lens (0, 9, -62) looks at (0, 1, 0), 42 degrees.
- Last: both halves at 0 without a turn: the teeth lock. `planet-face` on top, `planet-face-asleep` hidden, and `rainbow-ring` at y = -1.2, rotation (-0.42, 0, 0.20), so that it passes under the smile. The ring and the arch are seen from both sides.
- `heart` has the children `-hot`, `-cold`, `-ring`, `-asleep`, `-awake`; `rainbow-arch` (radius 27) stands on y = 0 over the closed zip.

## Rules
- Doors of the word gate neutral on this planet: warm pearl grey `0xd6cbbf` for all three (`colours: { 1: 0xd6cbbf, 2: 0xd6cbbf, 3: 0xd6cbbf }`). A red door under the word cold would teach the wrong thing.
- Lava glows orange and is the only extra light here. Nothing on the land is turquoise.
- Light 1, the numbers for the sky are in `IDEAS.md`.

## Triangles (packed file, test level of 48 m, kit.js picks near and far)
| | one view | split screen, both halves together |
|---|---|---|
| this kit, High | 14,590 | 28,398 |
| this kit, Low | 9,694 | 22,828 |
| with gate, platforms, Foxino and Rob, High | 46,593 | 90,824 |

Shadows are not in these numbers. First picture 14,046, last picture 13,644.

## Build
`bash go_hc.sh <work folder>` builds, checks (joints, pairs, teeth, triangles), packs and writes this file. `hc_lib.py` colours and shapes, `hc_zip.py`, `hc_slider.py`, `hc_land.py`, `hc_planet.py`, `build_hc.py`, `check_hc.py`; `hc_scenes.js`, `page.html`, `page-start.js` = the test pictures.

## All pieces
| piece | near | far | size x, y, z |
|---|---|---|---|
| zip-closed | 468 | 96 | 16.00 x 5.72 x 4.00 |
| zip-open | 468 | 96 | 18.13 x 5.72 x 4.00 |
| zip-half | 1056 | 264 | 18.13 x 5.72 x 8.00 |
| zip-bend-left | 1056 | 264 | 20.00 x 5.72 x 8.00 |
| zip-bend-right | 1056 | 264 | 20.00 x 5.72 x 8.00 |
| zip-end | 424 | 118 | 16.00 x 5.84 x 4.00 |
| zip-start | 424 | 118 | 16.00 x 5.84 x 4.00 |
| slider | 2846 | 524 | 5.79 x 4.88 x 5.53 |
| hot-mesa-1 | 458 | 130 | 7.26 x 3.00 x 5.37 |
| cold-mesa-1 | 458 | 130 | 7.26 x 3.00 x 5.37 |
| hot-mesa-2 | 498 | 154 | 11.15 x 5.60 x 9.65 |
| cold-mesa-2 | 498 | 154 | 11.15 x 5.60 x 9.65 |
| hot-mesa-3 | 698 | 226 | 14.52 x 10.80 x 13.21 |
| cold-mesa-3 | 698 | 226 | 14.52 x 10.80 x 13.21 |
| hot-volcano | 780 | 170 | 18.25 x 11.33 x 17.47 |
| cold-volcano | 780 | 170 | 18.25 x 11.33 x 17.47 |
| hot-volcano-small | 684 | 164 | 4.68 x 2.68 x 4.75 |
| cold-volcano-small | 684 | 164 | 4.68 x 2.68 x 4.75 |
| hot-pool | 506 | 110 | 11.47 x 0.52 x 9.61 |
| cold-pool | 506 | 110 | 11.47 x 0.52 x 9.61 |
| hot-pool-small | 374 | 94 | 6.62 x 0.52 x 5.39 |
| cold-pool-small | 374 | 94 | 6.62 x 0.52 x 5.39 |
| hot-stones-1 | 270 | 45 | 3.14 x 3.35 x 2.15 |
| cold-stones-1 | 270 | 45 | 3.14 x 3.35 x 2.15 |
| hot-stones-2 | 216 | 45 | 1.61 x 1.65 x 1.19 |
| cold-stones-2 | 216 | 45 | 1.61 x 1.65 x 1.19 |
| hot-dune-1 | 142 | 38 | 6.25 x 1.10 x 4.60 |
| cold-dune-1 | 142 | 38 | 6.25 x 1.10 x 4.60 |
| hot-dune-2 | 142 | 38 | 10.38 x 1.60 x 5.82 |
| cold-dune-2 | 142 | 38 | 10.38 x 1.60 x 5.82 |
| hot-fall | 452 | 64 | 7.61 x 5.53 x 3.54 |
| cold-fall | 452 | 64 | 7.61 x 5.53 x 3.54 |
| hot-drips | 343 | 84 | 3.97 x 1.87 x 0.75 |
| cold-drips | 343 | 84 | 3.97 x 1.87 x 0.75 |
| hot-geyser | 958 | 185 | 3.98 x 6.88 x 3.92 |
| hot-ground | 2 | - | 16.00 x 0.00 x 16.00 |
| hot-shore | 40 | 6 | 10.81 x 8.00 x 16.00 |
| hot-hills | 868 | - | 43.17 x 19.57 x 61.09 |
| planet-hot | 4910 | 2426 | 17.50 x 31.57 x 31.12 |
| cold-geyser | 958 | 185 | 3.98 x 6.88 x 3.92 |
| cold-ground | 2 | - | 16.00 x 0.00 x 16.00 |
| cold-shore | 40 | 6 | 10.81 x 8.00 x 16.00 |
| cold-hills | 868 | - | 43.17 x 19.57 x 61.09 |
| planet-cold | 4910 | 2426 | 17.50 x 31.57 x 31.12 |
| heart | 2852 | 528 | 6.60 x 7.66 x 7.66 |
| planet-face | 804 | 276 | 21.17 x 9.82 x 4.87 |
| rainbow-ring | 1536 | 672 | 48.00 x 0.05 x 48.00 |
| rainbow-arch | 960 | 432 | 54.00 x 27.00 x 0.05 |
