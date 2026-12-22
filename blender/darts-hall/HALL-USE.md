# The show hall of the new Darts: how to use it

Branch `dt2/h` (it already contains `kit/c3` and the crowd kit `kit/h`). New files only: `sports/snow/dt2hall.js`, `sports/snow/models/dt2/` (board.glb 161 kB, hall.glb 145 kB, two json), `blender/darts-hall/`. Look at it: `node blender/darts-hall/serve.cjs 5290`, then `http://127.0.0.1:5290/sports/snow/dt2hall-test.html?cam=up` (also `side`, `wide`, `walk`, `enter`, `fly`, `dart`, `rear`, `cup`, `hall`; `&show=wild`, `&low`, `&sign=TEXT`, `&words=She,You,I`).

```js
import { hallLight, makeHall, HALL_SUN } from './dt2hall.js?v=1';
hallLight(WORLDS, MOODS);                       // before the engine makes its light: adds world 'hall' and mood 'toy-hall'
const H = await makeHall(E, K, { low });        // K = the toykit module; E = { scene, camera, renderer }. No crowd: { crowd: false }
H.show('walk', { at: foxinoPosition });         // the show, see below. `at` = whom the lamps follow (H.at.copy(p) every frame while he moves)
H.update(dt, camera);                           // every frame. Third argument = a point: the crowd turns its heads to it (the dart in the air)
```

## Places (metres, y up, the player looks towards -z)

| what | where |
|---|---|
| middle of the board | `H.board` at 0, 1.52, 0, front towards +z. Play area radius 0.63 (same numbers as today's game) |
| throw line | z 2.37, on the stage (height 0) |
| stage | round, middle z 1.0, radius 4.4 |
| walk-on | gate at z 16.6, ramp z 16.4 to 5.1, 2.5 wide, height 0: he can walk straight on along x = 0 |
| hall floor | height -0.9 |
| cup | `H.cup` at -1.75, 0, -0.30 (stand and trophy, move or hide it as one) |
| good place for Foxino while he throws | x -0.75 to -0.95, z 2.45: he never covers the board |

Lens that I tested: **upright** eye 0.32, 1.62, 3.55, looks at 0, 1.5, 0, angle 50: the board fills 90 % of the width, the sign stands above it. **Sideways** eye 0.55, 1.6, 2.6, looks at 0.2, 1.5, 0, angle 42.

## The board, the answers, the darts

- `H.target(k, x, y)`: k 0 pink triangle, 1 gold circle, 2 blue square, 3 turquoise star. x, y from the middle of the board. Outer radius 0.208, rings 0.1755, 0.1365, 0.091, bull 0.040. Returns the group (turn, scale, remove it as you like).
- `H.plate(x, y)`: the white plate for the word, 0.50 x 0.125. Put it **below** its target: `H.plate(tx, ty - 0.25)`, size 1.0, then all three rings stay whole. It hangs in front of the gold rim (z 0.16). Three places that fit on the board with their plates: `[[-0.3,-0.14],[0,0.36],[0.3,-0.14]]`, `[[-0.3,0.24],[0,-0.3],[0.3,0.24]]`, `[[-0.31,0.03],[0.21,0.355],[0.21,-0.225]]`, also mirrored; move them by 1 cm at most. Your text goes on a plane at z 0.0225 inside the plate.
- `H.dart(who)`: `foxino`, `rob`, `bruno`, `holly`, `friend`. The soft tip is at 0, 0, 0 and it flies towards -z, 0.345 long. It changes to its light model by itself when it is far away.
- `H.ring(colour)`: the ring of light round the board, white; green or coral for right and wrong (always together with your tick or cross).
- `H.sign('3 IN A ROW!')`, `H.sign('')`: words on the screen above the board.

## The shows

The light of the stage falls on the first rows (`front` in SHOW: calm 0.5, aim 0.34, last 0.05).

| name | use it for | what happens |
|---|---|---|
| `calm` | between the throws | cones wander over the crowd, a few people wave |
| `walk` | moment (a), the walk-on | every third lamp follows `at`, the others colour the crowd, everybody sings |
| `aim` | he aims | the hall gets dark and quiet, the lamps lie on the board |
| `hit` | a good hit | flash, the cones run outwards, a cheer; goes back to `calm` by itself after 1.8 s (`{ sec }`) |
| `wild` | moment (c), three in a row | all colours, all jump, a wave runs round the hall |
| `last` | moment (d), the last dart | nearly dark, two cones on `at`, silence |
| `dark` | before the walk-on | no cones |

`H.crowd` is the crowd kit (`cheer`, `wave`, `sing`, `hush`, `mood`): see `sports/toy/crowd/CROWD-USE.md`. `H.show(name, { again: true })` starts the same show once more.

## Numbers

Whole test picture with four darts and three answers, no players: upright 60k triangles, sideways 67k, from the ramp 76k (High); 50k (Low). Draws 100 to 145 High, 91 Low. Shadows come from simple hidden shapes. `look.js` switches shadows on for all meshes; the darts and the glass refuse them on purpose. Not measured: frame rate on a phone.
