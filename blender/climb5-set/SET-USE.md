# Summit Club: everything that isn't the wall (Blender H)

Branch `cl5/h` in `night/cl5h` (made from `cl5/f`, so it has Blender F's walls 1 and 4). Nothing of the game itself is changed: `climb.js` is as it was.

| File | What |
|---|---|
| `sports/snow/climbset.js` | the only code you need: load, dress, camp, summit |
| `sports/snow/models/climb5/set-gear.glb` 181 KB | holds, answers, ice pieces, axes, karabiner, quickdraws, anchor, knot, chalk bag, broken pieces |
| `set-board.glb` 72 KB | the question board, wide and small, with ropes and snow |
| `set-camp.glb` 165 KB | base camp with nine people, loaded with wall 1 |
| `set-summit.glb` 240 KB, `set-summit-low.glb` 194 KB, `set-heli.glb` 27 KB | the summit, the sea of clouds, the peaks, the helicopter. `addTop(…, { low: true })` loads the low one: same names, same places |
| `sports/snow/climbwall.js` | Blender F's file with three small edits: a wall may have more than two files, and wall 1 loads `set-camp` |

See it in the real game: `node blender/climb5-set/serve.cjs 5398`, then
`http://127.0.0.1:5398/sports/snow/index.html?sport=climb&seed=7&q=high&bot=1&botms=900&pat=rrrrrr&wall=14`

## Hook it up (this is all `serve.cjs` does)

```js
import { loadSet, dressGame, campLife, addTop } from './climbset.js?v=1';
import { addWalls, WALLS } from './climbwall.js?v=1';

// after buildHolds, buildQSlab, buildShards and after S.all is filled
const W    = await addWalls(E, S, { low: LOW, THREE, worlds: [1, 2, 3, 4] });
const SET  = await loadSet({ THREE, R: E.renderer, W, WALLS });
const dress = dressGame(THREE, E, S, KIT, SET, { AS });
const life  = campLife(THREE, E, W.list.find((x) => x.world === 1).root, { low: LOW });
const top   = await addTop(THREE, E, S, SET, { low: LOW });
S.podSpots = [1, 2, 3, 4].map((k) => top.pt('Podium_' + k)); S.podSpot = top.pt('Podium_Spot'); S.pod = null;

// every frame, last thing before the picture is drawn (after the camera and the game's own lights)
dress(); life.tick(dt); top.tick(dt);
```

`life.cheer()` makes the people at the camp jump for about two seconds: call it at GO and when he gives a right answer in world 1.

## What `dressGame` changes

- **Holds**: three shapes for the six places of today, near and far. The grip points in `KIT.grip` are set to the new shapes. The colours stay the game's own.
- **Answers**: left triangle, middle circle, right square, each with its glowing rim and a small sign of its shape. In the ice they are clear ice and leave a hole when he pulls.
- **The hold where he lands** (`S.jugIM`): a wide hold in his colour. It stays hidden while the answer itself is still there.
- **Axes** in the hands of all four, same size and grip as before. The handle has the climber's colour, the head is dark so that it reads on light ice, the point is bright. They are dressed in the first frame after a climber gets them, so it does not matter whether `S.all` is filled before or after `dressGame`.
- **Axes in the ice:** the game leans the shaft into the wall, which buried the head up to the hammer. The tick of `dressGame` turns the wrist back until only the point is in (5 cm) and puts a star of cracks round it. It needs `W.depth` (`loadSet({ W })`) and must run after the climbers are posed. Leave `aimAxe` as it is.
- **Question board**: wood frame, smooth light stone, two ropes. Snow and small icicles from world 3 up. The board changes size with `U.MS` as today.
- **Broken answer**: seven real pieces of the right shape instead of the grey shards.

Also in `set-gear.glb`, not placed by code: `Karabiner`, `Quickdraw_0/1`, `Anchor`, `Knot`, `ChalkBag`, `Stone_0..2`, `IceChunk_0..2`, `IceCrack`. Take one with `new THREE.Mesh(SET.geo('Anchor'), SET.mats('Anchor'))`; a rope starts at `SET.pt('Rope_Anchor')`. The knot belongs at his harness, the end of the rope at the top.

## The summit

`addTop` puts it at 70 m and shows it only when the lens is higher than 64 m. While it shows:

- the game's old summit things and its green valley are hidden, and the sun comes from behind the peak,
- cloud and mountain quarters behind the lens are left out (about 6,000 triangles less),
- the helicopter flies a circle of 105 m; both flags wave.

Points: `Podium_1` … `Podium_4` (tops of the steps), `Podium_Spot` (the middle, on the snow).

Cameras that look good (X right, y up, d out of the wall; the game's x = −X, z = −d):

| Moment | Lens | Looks at |
|---|---|---|
| over the edge, both formats | .38, 72.1, 4.2 | 2.28, 72.1, −5.6 |
| podium, phone upright | .1, 77.15, −12.1 | −.5, 73.65, −2.8 |
| podium, sideways | 0, 73.1, −10.2 | −.1, 71.15, −3 |
| deck and helicopter | 2.6, 72.4, −4.6 | 6.8, 71.3, −9.4 |

## Triangles in the picture (whole game, old bricks already taken away)

Highest count of each phase, measured on 23 December, 04:20, in Coder 4's game (95695bc) with all four climbers:

| Phase | High, sideways | High, upright | Low, sideways | Low, upright |
|---|---|---|---|---|
| start | 56k | 46k | 50k | 39k |
| climbing, with a question | 65k | 58k | 54k | 44k |
| world 4, near the edge | 66k (was 81k) | 56k | 54k | 41k |
| on the edge, sun behind him | 47k (was 62k) | 37k | 40k | 27k |
| podium | 50k (was 62k) | 56k | 43k | 48k |

Aims: 75k High, 55k Low. What a piece costs now: question board with ropes 1,880 (was 4,762), with snow 2,291; ice axe 514 for him, 180 for the three others (`IceTool_Far`, `IceToolGrip_Far`; `dressGame` picks them); summit file 32,300 (was 46,800), low 23,700. Faces that no lens can see are cut out (`seen` in `set_lib.py`): the places a lens can be stand in `summit.py` and `board.py`. A camera from somewhere else (behind the board, high over the peak, inland of the horn) needs its place added there and a new build.

## Please take away in the game

1. The old bricks (`SC_*`): 3–33k triangles that nobody sees behind the new wall.
2. The old waterfall and its drops: they lie over Blender F's pine at the right of the camp and splash in front of the people.
3. **A bug of today's game, also live:** `makeClimber` starts before `loadKit` has the ice axe. In two of six loads nobody had axes: holds stood in the ice and all four climbed it with bare hands. Cure: in `makeClimber`, wait for the axe before `giveTools` (for example `KIT.icetool ??= (await itP)?.scene`, with `itP` outside `loadKit`).

## Build again

`sh run.sh gear board camp summit` builds, packs and compares. The check: `blender -b --factory-startup -P set_qa.py -- "<h-tmp>/climb" gear board camp summit`.

What the check still lists and why it is fine: broken pieces and ropes have cut ends ("winding"); the answer's body is open under its rim, which covers it; eyes, soles and snow caps are separate parts that touch (gaps of 1–2 mm); the flag is seen from both sides on purpose.
