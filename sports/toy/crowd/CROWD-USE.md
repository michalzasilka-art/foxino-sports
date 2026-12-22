# The crowd, for every game (Blender H, branch kit/h, folder sports/toy/crowd/)

Take two files: `toycrowd.js` and `crowddata.js` (64 kB, about 45 kB sent). No model file, no loader. `crowd-test.html` is a local test page (`node blender/crowd/serve.cjs 5289`).
Twelve people, six in summer clothes and six in winter clothes: cap, sun hat, sunglasses, long hair, bun, bobble hat, warm band. They have two poses in one: quiet, and cheering with their arms up. One material for all.

```js
import { makeCrowd, rows, bank, table, group, steps } from '/sports/toy/crowd/toycrowd.js?v=1';
const SIDE = [[-20, 1.2, -30], [20, 1.2, -30]], how = { rows: 9, side: -1, rise: 0.55, aisle: [9.4, 1.1] };
const seats = [...rows(SIDE, { ...how, team: 0 }), ...rows(BEND, { ...how, team: 1 })];
scene.add(new THREE.Mesh(steps(SIDE, how), toyMaterial('plastic', { vertexColors: true })));     // the stand under them, if your Blender lane doesn't build one
const CR = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: 'penalties', low });     // E needs only E.scene
CR.build([[0, 2, 6]]);                      // while loading: the places of the lens. Else the first picture takes 15 to 30 ms longer
CR.update(dt, camera, him);                 // every frame, after the camera is set. him = a point they turn to (ball, boat, hero) or null
```

## Who sits where
A seat is `{ x, y, z, face, u, team }`: y = the feet, face = the way they look (0 = towards +z, PI / 2 = towards +x), u = 0 to 1 along the stand for the wave. Make your own list, or use these:

| Call | For |
|---|---|
| `rows(path, { rows, side, gap, depth, rise, first, base, full, aisle, look, team })` | a stand of ANY shape. path = the line along its front edge, `[[x, y, z], ...]`: two points = straight, ten = a bend, closed = a bowl. side 1 = the rows climb to the right of the way you walk along the path, -1 = to the left. They look at the path, or at `look: [x, z]` |
| `bank(path, (x, z) => height, { side, rows })` | a river bank, a hillside, the side of a trail: loose, on the ground |
| `table(x, y, z, { length, turn, look, sides })` | a long table; they sit 0.34 m lower. `look: [x, z]` = everybody looks at the stage |
| `group(x, z, n, r, { ground, look })` | a loose group |

`gap` 0.95 m is a full stand, 0.86 very full. `full: 0.94` leaves a few seats empty. `team` is a number, or `(u, row) => number`.
Look at the first picture: if you see their backs, change the sign of `side`. For Blender's own stands: rows at the height of the steps, `depth` and `rise` = the steps'.

## Colours
`colors: 'penalties'` (team 0 orange, 1 turquoise) · `'tennis'` (purple, yellow) · `'paddling'` (purple, coral, green, ice blue = the four boats) · `'darts'` (mixed) · `'halfpipe'`. Or your own: `{ share: 0.8, teams: [{ coat: [0x..], hat: [0x..], accent: [0x..] }, ...] }`. share = how many wear the team's colours; the others wear quiet ones, so the stand doesn't become one flat colour. No `team` on the seats = mixed by chance.
`season: 'winter'` or `'summer'`. A little Christmas: summer game with `season: 'winter'` in 20 of 100 seats = two crowds from two lists.

## What they do
| Call | |
|---|---|
| `CR.cheer(1)`, `CR.cheer(1, 0)`, `CR.cheer(0.6, null, 1.5)` | all jump up with their arms in the air; only team 0; smaller and shorter |
| `CR.mood(k, team)` | how lively they are all the time: 0 all quiet, 0.14 a few wave (as it starts), 0.5 half of them, 1 all. For a long rally or the last metres raise it slowly |
| `CR.wave(5)` | the wave runs once along u in 5 seconds; `CR.wave(5, 2)` twice. In a bowl give u once round the whole bowl |
| `CR.sing(true)` | all in one beat, half the arms up |
| `CR.hush(true)` | nobody moves: before the last kick, match point, the last dart |

## What it costs
| Shape | Triangles for one person | From, High / Low |
|---|---|---|
| near | 140 to 200 | 0 to 12 m / never; people seen from the SIDE: to 16 m / 8 m (the middle ones are flat) |
| middle | 21 to 23 | to 42 m / 0 to 26 m |
| far | 4 | to 130 m / to 75 m |
| dot | 1 | beyond |

The backs come on top only where the lens can see them, by itself. Change the distances with `dist: { near, side, mid, far }`. Example: 2,890 people, lens 16 m from the first row: 17k triangles, 34 draws, of which 2,000 people far away are 8k. Right after `update()`: `CR.tris`, `CR.draws`. The code itself takes 0.03 ms a frame.
Too many triangles: first `near: 8`, then `mid: 30`.
Same person near and far, so nobody changes when the lens comes closer. No shadows are cast; put a dark strip under a front row that stands on open ground.
`size: 1.1` makes all bigger. They are 1.8 m tall (children 1.3), Foxino's shipped body beside them: check it in your game.

## Rules
Import it once, with one `?v=` number, and give it the `toyMaterial` of the toykit your game uses (else the light doesn't fit). Don't call `applyToy` on `CR.root`. `CR.dispose()` when the game is left.
In Node pictures (sim.cjs) they stand in their cheering pose: the movement is in the shader. `atob` and `fetch` are there in Node; patch the three.js import as you do for toykit.
Something missing (a pose, a hat, a drum, a flag without a sign)? Write to Blender H.

## A dark hall with moving spotlights

`const light = makeHallLight(0x7a6cc0); makeCrowd(E, seats, { ..., hall: light });` dims everybody to that colour. `light.uSpot.value[i].set(x, z, radius, strength)` and `light.uSpotC.value[i].set(colour)` (i 0 to 5) brighten the people where a light cone lands. `inHall(toyMaterial('wood', { vertexColors: true, own: true }), light)` gives tables and stands the same light. Used by the Darts hall (`sports/snow/dt2hall.js`).
