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
