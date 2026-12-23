# The crowd, for every game (Blender H, folder sports/toy/crowd/)

There are two editions. New games take the second one: `toycrowd2.js`. The first one (`toycrowd.js` + `crowddata.js`) stays for the games that still use it; its page is the second half of this file.

# Second edition: people like good vinyl toys (branch fans2/h, 23 Dec 2026)

```js
import { makeCrowd, loadFans, rows, bank, table, group, steps } from '/sports/toy/crowd/toycrowd2.js?v=3';
loadFans('summer', low);                     // optional, as early as you like: the pictures already come while the rest loads
const CR = makeCrowd(E, seats, { toyMaterial, season: 'summer', colors: 'penalties', low });
await CR.ready;                              // BEFORE the loading screen goes. Then nobody pops in. E needs E.scene and E.renderer
CR.update(dt, camera, him);                  // every frame, once. him = a point they turn to (ball, boat, hero) or null
```

All seat makers and calls (`cheer`, `mood`, `wave`, `sing`, `hush`, `hall`, `size`, `parent`, `seed`, `colors`) are the same as before. So a game changes one import line. What is different:

| | |
|---|---|
| `await CR.ready` | new. The people are pictures of fine models, laid on arms, legs, body and head that really move; the pictures have to be there |
| `calm: 0.5`, `CR.calm(k)` | new. 0 = the whole stand in full light, 1 = the rows from the fourth upwards darker and softer, so that ball, bubbles and hero stand out. 0.5 as it starts. The first row always has full light |
| `haze: 0x7a68c4` | new. The colour the upper rows go towards. Take the colour of your stand's shadow |
| `row` on a seat | new, optional. `rows()` writes it. In your own lists it is found from the heights |
| after a cut | who is in the picture is chosen again right before every picture, for the lens that draws. No second `update()` needed |
| `CR.build()`, `dist` | do nothing any more; you may leave them in |
| Low | half-size pictures come by themselves on Low and on every phone. Show all seats, there is no need to leave some out |

What it costs: 22 triangles for every person, near or far, one draw for a whole crowd. Tennis, the lens at the serve, 2000 x 866: 9.4k triangles instead of 19k. Memory on the graphics chip for one season: 38 MB, on phones and Low 7.9 MB. Files: 1.2 MB, small 0.5 MB.
Points painted for the people, 390 x 664 on Low in tennis: 14 % of the picture, each 1.05 times (first edition 15 %, 1.09 times). They are drawn as solid things, the nearest first, after all other solid things.

16 heads in summer (4 children), each with several hair colours; 8 tops; shorts, trousers, dresses. In their hands: foam hand, plain striped flag, scarf, popcorn, binoculars. The same face, hair and shirt never sits beside itself. Ten ways to move, each in his own time.
`kinds: { 4: 0, 5: 0 }` changes how often a way is taken: 0 claps, 1 claps over the head, 2 waves, 3 fists, 4 foam hand, 5 flag, 6 scarf, 7 popcorn, 8 binoculars, 9 points.

Limits: they are flat pictures that turn to the lens. Good down to about 2 m and to a lens 40 degrees above them; not for a lens straight above or somebody who walks through them. In Node pictures (sim.cjs) they are not drawn.
The models and how to build the pictures: `blender/fans/` (people.py, atlas.py, pack.cjs; see.js = test pictures in the browser).

---

# First edition (toycrowd.js)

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
