# The giant and his workshop (Blender C, 24 Dec 2026)
A friendly giant who sits on his bench and sleeps, a lamp shade on his head, and everything around him. Made for planet 6, GIANT'S WORKSHOP, but no name in it knows that planet: names say what a piece IS, colours come from the level.

| file | what |
|---|---|
| `shared/future/models/giant.glb` (moved on 24 Dec 2026) | all pieces, near and far form (613 KB). The giant has a third form for Low (`-low`) |
| `shared/future/models/giant.json` | per piece: tris, min, max, tint, kids, moves, hold, walk, what. Also `poses`, `walk` (41 surfaces on him) and `spots` (jelly places on the soles, the place of the cord) |
| `blender/tf-c/planet6/giant.js` | `makeGiant`, `makeCord`, `jellyBeat`, `boned`. For `shared/future/`: needs only THREE, a kit from kit.js and the json |
| `blender/tf-c/planet6/gw_scenes.js` | an example (`layout`): bench, tools, jelly on all ledges, cord. To copy from, not a finished level |
| `blender/tf-c/planet6/look.html` | the test page behind all pictures (`?low=1` = Low) |
| `go_gw.sh <work folder>` | builds, checks, packs, writes this page |

Axes: y up, metres, players walk to +z, **+x is on their LEFT = VOLT**. The giant looks to -z, at the players. His side 1 is +x, side 2 is -x. Asleep he is 57 m high with his hat, his soles are at z = -35, his back at z = +9.

Colours that mean something: **light matt green = here one stands or walks, yellow seams = the way, turquoise = can be used.** Jelly is violet. Red and blue stay with the heroes.

## The giant
```js
import { makeKit } from './kit.js'; import { makeGiant, makeCord, jellyBeat } from './giant.js'; import { lowForms } from './zip.js';
const g = await loader.loadAsync('/shared/future/models/giant.glb'), J = await (await fetch('/shared/future/models/giant.json')).json();
if (low) lowForms(g.scene);                                       // before makeKit
const K = makeKit(g.scene, { low }), G = makeGiant({ THREE, K, J, low });  scene.add(G.root);
G.update(dt, lenses);  K.update(dt, places, lenses);              // every picture, in this order. lenses = one or two
```
| call | what he does |
|---|---|
| by himself | breathes (4.4 s), snores, twitches with a finger or a foot now and then |
| `G.deep = 0..1` | breathes deeper. **At 1 the top of his belly rises from 15.5 to 19.5 m, exactly the height of the pocket (19.4): a lift** |
| `G.scratch(side)`, `G.sneeze()`, `G.twitch()` | small things for a laugh. A sneeze is a fine reason for `G.launch` |
| `G.dream(1)` | a cloud comes out of his head; `G.cloudAt()` = the place for a word card before it. `G.dream(0)` = gone |
| `G.wake()`, `G.sleep()` | the cord switches everything on in 2.8 s: 0 s the lamp in his hat, 0.45 s the first eye, 0.7 to 1.7 s the second eye flickers and stays on, the lids go up, his smile lights up, last the hat lifts. `G.on.awake()` tells when he is awake. Asleep his eyes and his smile only glimmer, brighter and darker with his breath (his eyes are two lamps, no extra work for the game) |
| `G.look(place)` | head and eyes go there; `null` = straight on |
| `G.hand(side, place, { palm, open, secs })` | the hand goes there, `place` = the middle of the palm in the world. `palm: 'up'` = flat, one can stand on it. `null` = back |
| `G.wave(side, true)` | waves |
| `G.pose('sleep', 'sit' or 'stand', secs)` | the whole body. Standing he is 89 m high: only for the end picture |

- **The hand carries.** Side 1 reaches flat and exactly to: beside the pocket (3, 19.7, -13), the hem (3.4, 25.4, -12.8), the shoulder (8.9, 32.3, -5), the brim (11.5, 41.7, -19.8). Side 2 with -x. Both heroes stand on one palm (radius about 2.3 m).
- **The ground that moves:** `G.ground('belly')` = `{ at, yaw, w, d, tilt, up }` now, in the world; also `G.node(name)` and the corners in `J.walk` in the metres of that node. `G.t` is his clock: with the same `G.t` and `G.deep` he breathes the same on both devices, so only those two go over the net.
- One drawing for each third of him, although 40 parts move. Do not move the nodes of the giant yourself, only through `G`.
- **Sun from behind the players** (day `[0xffecc8, 2.35, -28, 48]`), else his face is in the shade. His hat throws no shadow on purpose.
- On the shoulders the lens behind a hero would be inside his head: use a lens at the side or in front there.

## The cord of his lamp
```js
const C = makeCord({ THREE, K, J, length: 21 }), top = J.spots.find((s) => s.id === 'cord');  scene.add(C.root);
C.update(dt, G.at(top.node, top.at));      // every picture. C.ball.y = 0 of the ball is where they stand, C.along(m) = a place on the cord
C.push(vx, vz);  C.pull = 0..1;            // a swing; pulled down up to 0.7 m = the lamp goes on
```

## Jelly
Clear, so it works only with `K.thing('jelly-1')`, not with `K.add`. When somebody lands: `t` from 0 to 1 in 0.7 s, `g.scale.set(...jellyBeat(t))`, and `G.launch(w, high, dir)` of the game at `t = 0.2`. On each ledge of the soles stands one `jelly-1` (`J.spots`, `tread-1-1-jelly` and so on, side 1 and 2). The ledges are 2.475 m apart: a jump of 1.25 m is not enough, the jelly is needed.

## Triangles, two lenses, with the giant, bench, tools, 16 jelly steps, cord and both heroes
| place | High, both halves with shadow | Low, both halves |
|---|---|---|
| start on the bench | 22,230 | 11,634 |
| in front of the soles | 21,269 | 13,805 |
| on the ledges | 23,821 | 21,019 |
| on the toes | 23,938 | 18,976 |
| on the legs | 38,984 | 17,088 |
| belly and pocket | 35,712 | 21,694 |
| shoulders | 40,092 | 19,236 |
| brim of the hat | 29,568 | 16,032 |

## All pieces
Size = width x height x depth in metres. Tint: what `color` / `colour` dyes. Three numbers in "far" = far / Low far (only the giant).

| piece | near | far | size | from y | tint | what it is |
|---|---|---|---|---|---|---|
| `giant-legs` | 5,164 | 2,468 / 776 | 27.11 x 37.58 x 23.62 | -35.48 | own colours | a third of the giant, only with giant.js |
| `giant-body` | 6,998 | 2,494 / 720 | 33.3 x 45.4 x 25.52 | -18.18 | own colours | a third of the giant, only with giant.js |
| `giant-head` | 5,714 | 2,098 / 643 | 34.44 x 29.06 x 34.98 | -4.54 | own colours | a third of the giant, only with giant.js |
| `cord` | 768 | 96 | 0.32 x 24 x 0.32 | -24 | own colours | the cord, hangs down from y = 0: 12 links of 2 m, link k + 1 hangs on link k (turn them a little, one after the other). In giant.js: makeCord() |
| `cord-ball` | 752 | 250 | 4.8 x 4.52 x 4.8 | -3.5 | own colours | the ball of the cord: y = 0 is the top they stand on, the cord ends 1 m over it |
| `jelly-1` | 580 | 89 | 1.64 x 0.42 x 1.57 | 0 | own colours | jelly step, 1.3 x 1.25 m, 0.42 m high. When it throws: scale y 0.45, then 1.25, then 1, x and z the other way round; size 1 fits on a ledge of his sole |
| `jelly-2` | 580 | 89 | 2.9 x 0.6 x 2.52 | 0 | own colours | jelly step, 2.3 x 2.0 m, 0.6 m high. When it throws: scale y 0.45, then 1.25, then 1, x and z the other way round; size 1 fits on a ledge of his sole |
| `jelly-3` | 580 | 89 | 4.28 x 0.81 x 3.78 | 0 | own colours | jelly step, 3.4 x 3.0 m, 0.8 m high. When it throws: scale y 0.45, then 1.25, then 1, x and z the other way round; size 1 fits on a ledge of his sole |
| `jelly-bridge` | 628 | 136 | 2.47 x 0.67 x 6 | -0.67 | own colours | jelly between two edges: 6 m along z, 2.4 m wide, the ends at y = 0. Scale z when he breathes in (0.8 to 1.4) |
| `feather` | 171 | 87 | 0.95 x 3.05 x 0.44 | -0.35 | color | a feather to tickle with, 3 m, stands on y = -0.35; both hands hold the quill between y -0.3 and 0.4. Colour = its colour |
| `lace-pull` | 592 | 226 | 1.66 x 1.6 x 1.26 | -0.8 | own colours | a lace that comes out of a brass eye on a wall (the wall is at z = 0, one pulls towards -z); the bar is for two hands |
| `cog-1` | 598 | 351 | 2.39 x 2.35 x 0.64 | -1.17 | color | a cog on a wall, it turns round z; the back at z = 0, it looks to -z. Teeth 10: two cogs fit when their places are 1.10 m + the other radius x 0.92 apart, speeds as 1 / teeth |
| `cog-2` | 758 | 479 | 4.39 x 4.35 x 0.86 | -2.18 | color | a cog on a wall, it turns round z; the back at z = 0, it looks to -z. Teeth 14: two cogs fit when their places are 2.02 m + the other radius x 0.92 apart, speeds as 1 / teeth |
| `cog-3` | 998 | 671 | 7.19 x 7.19 x 1.17 | -3.6 | color | a cog on a wall, it turns round z; the back at z = 0, it looks to -z. Teeth 20: two cogs fit when their places are 3.31 m + the other radius x 0.92 apart, speeds as 1 / teeth |
| `turntable` | 738 | 572 | 5.99 x 0.86 x 5.96 | 0 | color | a cog that lies: one stands on it, it turns round y |
| `coat-button-1` | 368 | 100 | 2 x 0.33 x 2 | 0 | color | a button of a coat as a step. Colour = its colour |
| `coat-button-2` | 368 | 100 | 3.4 x 0.4 x 3.4 | 0 | color | a button of a coat as a step. Colour = its colour |
| `pencil` | 246 | 110 | 2.8 x 2.77 x 17.45 | -0.17 | color | a pencil that lies along z: a beam 12 m long, its top is 2.42 m high and 1.4 m wide, the point looks to -z. Colour = its colour |
| `nut-1` | 116 | 30 | 2.6 x 0.6 x 2.25 | 0 | own colours | a nut as a step, 0.60 m high |
| `nut-2` | 124 | 30 | 4.4 x 1.1 x 3.81 | 0 | own colours | a nut as a step, 1.10 m high |
| `screw` | 664 | 135 | 3.2 x 4.34 x 3.15 | 0 | own colours | a screw that stands on its point (stuck in the wood): a pillar, 4.34 m high. Node = root: let it go up and down or turn round y |
| `spanner` | 126 | 72 | 4.8 x 0.62 x 15.47 | 0 | own colours | a spanner that lies along z: 15.4 m long, 0.6 m thick, handle 2.2 m wide. A bridge between two things, or a ramp / seesaw when you turn it round x |
| `shaving` | 68 | 32 | 2.61 x 2.08 x 2.14 | 0 | own colours | a curl of wood, 3 m, only to look at |
| `spool` | 840 | 180 | 3.52 x 2.73 x 3.52 | 0 | color | a spool of thread, 2.73 m high; it can roll when you lay it down. Colour = the thread |
| `toolbox` | 308 | 308 | 41 x 19.8 x 14.4 | 0 | own colours | his tool box: a big thing at the back, 40 x 20 x 14 m |
| `bulb-lamp` | 448 | 128 | 1.5 x 3.46 x 1.5 | 0 | own colours | a small lamp on a foot, 3.45 m; when a task is done it goes on |
| `bulb-string` | 405 | 149 | 8.02 x 1.54 x 0.39 | -1.5 | own colours | five little lamps on a wire, 8 m along x, the ends at y = 0 |
| `bench-12` | 18 | same | 12 x 0.07 x 12 | -0.07 | own colours | the wood of his bench, 12 x 12 m, its boards run along z; put them side by side |
| `bench-edge-12` | 8 | same | 12 x 3.3 x 0.55 | -3.3 | own colours | the front edge of the bench, 12 m along x, its top joins bench-12 at z = 0 and it looks to -z |
| `lung-room` | 830 | 240 | 19 x 9.91 x 19 | -0.07 | own colours | a round room inside him: 18 m wide, 9.7 m high, brass ribs, a light at the top. The walls are drawn only from inside: the lens may stand behind them |
| `bellows` | 676 | 212 | 3.6 x 1.64 x 2.8 | 0 | own colours | one of his lungs: a bellows 3.6 x 2.8 m. Jump on one and the other goes up |
| `porthole` | 408 | 60 | 3.4 x 3.4 x 0.41 | -1.7 | own colours | a round window with light behind it, 3.4 m; on a wall, it looks to -z |
| `dream` | 1,404 | 516 | 17.03 x 13.42 x 2.84 | -0.55 | own colours | his dream: starts at (0, 0, 0) beside his head and goes up to the left of the players; it looks to -z |

## Nodes that move
"Sits at" = the place of the node in the metres of the whole piece while everything hangs straight. The nodes of the giant are moved by giant.js.

| piece | node | sits at | how it moves |
|---|---|---|---|
| `giant-legs` | `giant-legs-thigh-1` | (6.6, 0, 0) | giant.js |
| `giant-legs` | `giant-legs-shin-1` | (6.6, -12, 0) | giant.js |
| `giant-legs` | `giant-legs-boot-1` | (6.6, -24, 0) | giant.js |
| `giant-legs` | `giant-legs-thigh-2` | (-6.6, 0, 0) | giant.js |
| `giant-legs` | `giant-legs-shin-2` | (-6.6, -12, 0) | giant.js |
| `giant-legs` | `giant-legs-boot-2` | (-6.6, -24, 0) | giant.js |
| `giant-body` | `giant-body-torso` | (0, 0, 0) | giant.js |
| `giant-body` | `giant-body-heart` | (0, 22.43, -7.76) | giant.js |
| `giant-body` | `giant-body-button-1` | (6.3, 18.9, -7.36) | giant.js |
| `giant-body` | `giant-body-button-2` | (-6.3, 18.9, -7.36) | giant.js |
| `giant-body` | `giant-body-belly` | (0, -1.5, -4.5) | giant.js |
| `giant-body` | `giant-body-arm-1` | (12.3, 21.6, 0.3) | giant.js |
| `giant-body` | `giant-body-fore-1` | (12.3, 9.6, 0.3) | giant.js |
| `giant-body` | `giant-body-hand-1` | (12.3, -3.3, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-11` | (14.78, -10.65, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-11-tip` | (14.78, -14.03, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-12` | (12.3, -10.8, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-12-tip` | (12.3, -14.62, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-13` | (9.82, -10.65, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-13-tip` | (9.82, -14.03, 0.3) | giant.js |
| `giant-body` | `giant-body-thumb-1` | (8.7, -5.55, 0) | giant.js |
| `giant-body` | `giant-body-thumb-1-tip` | (8.7, -8.62, 0) | giant.js |
| `giant-body` | `giant-body-arm-2` | (-12.3, 21.6, 0.3) | giant.js |
| `giant-body` | `giant-body-fore-2` | (-12.3, 9.6, 0.3) | giant.js |
| `giant-body` | `giant-body-hand-2` | (-12.3, -3.3, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-21` | (-9.82, -10.65, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-21-tip` | (-9.82, -14.03, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-22` | (-12.3, -10.8, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-22-tip` | (-12.3, -14.62, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-23` | (-14.78, -10.65, 0.3) | giant.js |
| `giant-body` | `giant-body-finger-23-tip` | (-14.78, -14.03, 0.3) | giant.js |
| `giant-body` | `giant-body-thumb-2` | (-8.7, -5.55, 0) | giant.js |
| `giant-body` | `giant-body-thumb-2-tip` | (-8.7, -8.62, 0) | giant.js |
| `giant-head` | `giant-head-nose` | (0, 5.54, -9.93) | giant.js |
| `giant-head` | `giant-head-eye-1` | (4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-lid-1` | (4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-under-1` | (4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-eye-2` | (-4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-lid-2` | (-4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-under-2` | (-4.28, 8.57, -9.16) | giant.js |
| `giant-head` | `giant-head-smile` | (0, 3.86, 0) | giant.js |
| `giant-head` | `giant-head-mouth` | (0, 3.86, 0) | giant.js |
| `giant-head` | `giant-head-hat` | (0, 12.43, 0.5) | giant.js |
| `giant-head` | `giant-head-shine` | (0, 12.43, 0.5) | giant.js |
| `cord` | `cord-1` | (0, 0, 0) | makeCord |
| `cord` | `cord-2` | (0, -2, 0) | makeCord |
| `jelly-1` | `jelly-1-bubble` | (0, 0, 0) | stays (no shadow) |
| `jelly-2` | `jelly-2-bubble` | (0, 0, 0) | stays (no shadow) |
| `jelly-3` | `jelly-3-bubble` | (0, 0, 0) | stays (no shadow) |
| `feather` | `feather-tip` | (0, 1.6, -0.09) | rotation x -25 .. 40 degrees: it bends when it is moved |
| `lace-pull` | `lace-pull-rope` | (0, 0, 0) | scale z = -bar.position.z |
| `lace-pull` | `lace-pull-bar` | (0, 0, -1) | position z -1 .. -6: how far it is pulled |
| `bulb-lamp` | `bulb-lamp-off` | (0, 0, 0) | the other way round |
| `bulb-lamp` | `bulb-lamp-on` | (0, 0, 0) | scale 0.001 = off, 1 = on |
| `bellows` | `bellows-fold` | (0, 0.33, 0) | scale y = h, 0.35 .. 4 (metres) |
| `bellows` | `bellows-top` | (0, 1.33, 0) | position y = 0.33 + h |
| `dream` | `dream-1` | (0, 0, 0) | scale 0.001 .. 1 |
| `dream` | `dream-2` | (2, 1.9, 0) | scale 0.001 .. 1 |
| `dream` | `dream-3` | (9.2, 7.4, 0) | scale 0.001 .. 1: the big one, a picture stands at z = -1.7 before its middle |

## Places for both hands

| piece | hold |
|---|---|
| `feather` | [[0, 0.05, 0]] |
| `lace-pull` | [[0.36, 0, 0], [-0.36, 0, 0]] |

## Where one can stand
Of the pieces: metres in the piece, all corners are in the json (`walk`). Of the giant: where the middle is while he sleeps (`J.walk`, `G.ground(id)` gives it now).

| surface | part | asleep: x, y, z | wide x deep | tilt |
|---|---|---|---|---|
| `tread-1-1` | `boot-1` | (13.19, 2.5, -33.87) | 3.18 x 1.65 | 0 |
| `tread-1-2` | `boot-1` | (11.11, 4.98, -34.35) | 4.5 x 1.65 | 0 |
| `tread-1-3` | `boot-1` | (13.54, 7.46, -33.79) | 4.55 x 1.65 | 0 |
| `tread-1-4` | `boot-1` | (11.1, 9.93, -34.35) | 4.56 x 1.65 | 0 |
| `tread-1-5` | `boot-1` | (13.66, 12.4, -33.76) | 5.05 x 1.65 | 0 |
| `tread-1-6` | `boot-1` | (10.87, 14.88, -34.41) | 5.47 x 1.65 | 0 |
| `tread-1-7` | `boot-1` | (13.75, 17.36, -33.74) | 5.4 x 1.65 | 0 |
| `toe-1` | `boot-1` | (11.87, 20.09, -32.13) | 5.7 x 1.87 | 0 |
| `lace-1-1` | `boot-1` | (10.7, 15.78, -27.08) | 5.7 x 1.26 | 0 |
| `lace-1-2` | `boot-1` | (10.46, 13.08, -26.02) | 5.7 x 1.26 | 0 |
| `lace-1-3` | `boot-1` | (10.12, 10.38, -24.53) | 5.7 x 1.26 | 0 |
| `shin-1` | `shin-1` | (9.04, 10.08, -17.38) | 5.4 x 11.1 | 0 |
| `thigh-1` | `thigh-1` | (7.46, 10.08, -6.09) | 5.4 x 13.5 | 0 |
| `tread-2-1` | `boot-2` | (-13.19, 2.5, -33.87) | 3.18 x 1.65 | 0 |
| `tread-2-2` | `boot-2` | (-11.11, 4.98, -34.35) | 4.5 x 1.65 | 0 |
| `tread-2-3` | `boot-2` | (-13.54, 7.46, -33.79) | 4.55 x 1.65 | 0 |
| `tread-2-4` | `boot-2` | (-11.1, 9.93, -34.35) | 4.56 x 1.65 | 0 |
| `tread-2-5` | `boot-2` | (-13.66, 12.4, -33.76) | 5.05 x 1.65 | 0 |
| `tread-2-6` | `boot-2` | (-10.87, 14.88, -34.41) | 5.47 x 1.65 | 0 |
| `tread-2-7` | `boot-2` | (-13.75, 17.36, -33.74) | 5.4 x 1.65 | 0 |
| `toe-2` | `boot-2` | (-11.87, 20.09, -32.13) | 5.7 x 1.87 | 0 |
| `lace-2-1` | `boot-2` | (-10.7, 15.78, -27.08) | 5.7 x 1.26 | 0 |
| `lace-2-2` | `boot-2` | (-10.46, 13.08, -26.02) | 5.7 x 1.26 | 0 |
| `lace-2-3` | `boot-2` | (-10.12, 10.38, -24.53) | 5.7 x 1.26 | 0 |
| `shin-2` | `shin-2` | (-9.04, 10.08, -17.38) | 5.4 x 11.1 | 0 |
| `thigh-2` | `thigh-2` | (-7.46, 10.08, -6.09) | 5.4 x 13.5 | 0 |
| `pocket` | `torso` | (0, 19.38, -9.52) | 11.25 x 1.88 | 0 |
| `hem` | `torso` | (0, 25.23, -8.6) | 7.95 x 1.28 | 0 |
| `shoulder-1` | `torso` | (6.86, 32.13, 0) | 2.48 x 9 | 0 |
| `shoulder-2` | `torso` | (-6.86, 32.13, 0) | 2.48 x 9 | 0 |
| `belly` | `belly` | (0, 15.48, -10.61) | 11.1 x 3.98 | 0 |
| `palm-1` | `hand-1` | (21.34, 15.56, -20.36) | 3.96 x 3.9 | 3.5 |
| `palm-2` | `hand-2` | (-23.58, 13.81, -18.43) | 3.96 x 3.9 | 3.7 |
| `brim-1` | `hat` | (-1.16, 41.3, -18.11) | 12 x 2.08 | 5.6 |
| `brim-2` | `hat` | (9.3, 42.14, -14.52) | 12 x 2.08 | 5.6 |
| `brim-3` | `hat` | (14.12, 43.22, -4.6) | 12 x 2.08 | 5.6 |
| `brim-4` | `hat` | (10.48, 43.92, 5.84) | 12 x 2.08 | 5.6 |
| `brim-5` | `hat` | (0.51, 43.81, 10.69) | 12 x 2.08 | 5.6 |
| `brim-6` | `hat` | (-9.94, 42.97, 7.11) | 12 x 2.08 | 5.6 |
| `brim-7` | `hat` | (-14.76, 41.88, -2.81) | 12 x 2.08 | 5.6 |
| `brim-8` | `hat` | (-11.12, 41.19, -13.26) | 12 x 2.08 | 5.6 |
