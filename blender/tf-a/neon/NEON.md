# TINY TEAM 2 · planet 7 NEON CANYON: the fine kit (Blender A, 24 Dec 2026)
THE MOTH WHO LOVES LIGHT: a big soft moth carries both. It flies to every lamp, that is why rings of light pull it in. Rings with words, traffic with faces, a bridge made of a sentence, and the biggest lamp of the world at the end: the northern lights.
Files: `tinyteam2/models/neon.glb`, `neon.json` (sizes, triangles, names of the parts) and four small helpers without imports, ready to copy to `shared/future/`: `canyon.js` (walls out of one line, and `dress`: everything beside the way), `moth.js` (everything the moth does), `traffic.js` (vehicles that make room and hoot), `aurora.js` (northern lights).
Axes as in the platform kit: y up, metres, players go to +z, **+x is on their LEFT**. Things with a face or a word look to -z (to the players); the moth and the vehicles look to +z (they go there).
No word, letter or sign is in the file, no name of a hero or planet: every piece can be used in every other game.

## Load
```js
import { makeKit } from '/shared/future/kit.js?v=1'; import { lowForms } from '/shared/future/zip.js?v=1'; import { line } from '/shared/future/rail.js?v=1'; import { makeMoth, lowSet } from '/shared/future/moth.js?v=1'; import * as F from '/shared/future/future.js?v=1';
const g = await loader.loadAsync('./models/neon.glb?v=1'); if (low) lowSet(lowForms(g.scene));      // in this order
const K = makeKit(g.scene, { low, accent: 0xa9efc6, ground: 0xa84a80 });
const L = line(THREE).go(70).turn(26, 120).go(16).turn(-52, 110).go(20);          // the way: soft bends, radius 110 m and more
const C = canyon(THREE, F, L, { low }); scene.add(C.root);                        // walls, ledges, one line of light, mist: one drawing for every 64 m
const Y = dress(K, C, { to: L.len - 10, low, arches: [150], strings: [112], free: (s) => s > 200 && s < 240 });      // rocks, houses, pictures of light; nothing where the station is. Y.update([sA, sB]) in every picture
const p = C.at(84, 1, C.wall(84, 1, 0) + 1, 0); K.add('rock-1', { ...p, color: 0xa84a80 });      // one more rock by hand at metre 84, 1 m inside the left wall
const M = makeMoth(THREE, K.thing('moth', { colour: 0xa9efc6 })); scene.add(M.root);
const T = traffic(THREE, K, C, { n: 24, len: L.len, low }); scene.add(T.root); K.done();
```
Numbers with two lenses together (planet alone, without heroes, packed file, 12 places of the flight):

| | goal | High | Low |
|---|---|---|---|
| triangles, heaviest place | 50,000 / 28,000 | 50,118 | 25,616 |
| triangles, average | | 39,700 | 23,400 |
| drawings for each lens, most | 60 | **74** (62 on average) | 57 |

What High draws: moth 24 parts, walls 9, two talking vehicles 7 each, three rings 6. Cheapest way to 60: `talk: 1` in traffic (7 less) and the next gate only from 50 m on.
Asset check in Blender (blender-asset-qa, 72 pieces): no faces in the same plane, nothing turned inside out. A few faces hidden between two blocks lie back to back (rocks, body of the moth), nobody sees them. It lists "no UV map" for every piece, that is on purpose (the kit has colours, no pictures; only `ring-face` has one), and parts that hang free in the air: hover pads, moons on the wings, the picture in its frame.

Use the packed file (`models/neon.glb`): in the unpacked one every material is its own drawing. `K.add` stretches only to the sides (`s` leaves the height as it is), so take the pieces in their own size.

## Colours
Tints that look good in this light: mint `a9efc6` · honey `ffb06a` · violet `9a6ce0` · rose `ff9ab8` · berry `c42a68` · rock `a84a80` and `7f4f9c` (calmer than the things one meets). Red and blue lines belong to VOLT and PIX: no red or blue vehicle. Mint is where one can go: roofs, wings and the ledge at the height of the flight. All other ledges and rock tops are pale rose, the ground is a pale mist that climbs up the walls: the way in the middle stays calm.
Fixed second colours can be changed in `K.thing` with `colours: { 2: fur, cushion · 3: dark parts · 4: walls of the houses · 5: rims, lids · 7: the bright light · 8, 9: eyes }`. Turquoise (`F_Use`) is only where hands go.

## The moth: 5,900 triangles in High and Low, far 1,500
Plush collar, big shining eyes with lids, a small smile, feathery feelers, short fat legs. y = 0 is the middle of its body; standing on a floor it is 1.25 m over it. 7.5 m wide, 6.7 m long. `moth.js` moves all of it: fly, bend, look at a lamp, blink, hug, shake itself, sleep. Whoever wants to do it alone:
| node | moves |
|---|---|
| `moth-wing-1`, `-2` (1 = left) › `moth-wingtip-1/2` | the front wings in two parts: z up and down (the tip comes later), y folds them back. They have a turn of their own: multiply onto it |
| `moth-hind-1/2` › `moth-ribbon-1/2` › `moth-ribbontip-1/2` | the back wings and their long tails: x waves, y swings |
| `moth-moon-1 … -4` | `visible`: a moon shines on the wing. One for every right word, both see it from behind |
| `moth-collar`, `moth-lamp` (under `moth-tail`) | scale 0.80 … 1.10 and 0.85 … 1.5: the light in the plush and at the tail grows with every right word (`M.light(n)`) |
| `moth-head` › `moth-lids` (x: 0 open, 80° shut, -14° wide), `moth-horn-1/2` › `moth-horntip-1/2` | y and x: where it looks; the feelers bend in the wind |
| `moth-arms` | x: -62° and 0.62 m ahead = arms round a lamp |
| `moth-tail` | y wags, x up and down |
| `moth-legs` | scale.y 0.4 = it lies down |
| `moth-wheel` | z ±60°: VOLT, left and right. `M.stand.a` (0.44, 0.60, -0.14), `FIG.a.both(M.grip.a)` |
| `moth-lever` | x -0.38 … 0.18: PIX, up and down. `M.stand.b` (-0.44, 0.60, -0.15), `FIG.b.both(M.grip.b)` |
Wheel and lever have exactly the measures of `wheel` and `lever` in `shared/future/models/touch.glb`. They stand on its back, nobody sits.

## What they meet in the air
| piece | nodes | |
|---|---|---|
| `ring`, free inside 7.4 m, its middle = y 0 | the whole ring (swell it when one flies through), `ring-face` (one picture 3.7 × 1.2 m, it can be read from both sides) | the word stands over the ring, 6 m above its middle |
| `spark` | | K.add; leads from ring to ring, 4 m apart |
| `car` 3.5 m, `bus` 9.3 m, `lorry` 7.1 m, `snail` 4.6 m, y = 0 = middle | `…-lid-1/2` (x: 80° shut, 12° awake, -14° wide), `…-lid-3` (both mirrors, the other way round: -80° shut, -12° awake; not in the light form, so not in Low), `…-horn` (squash it), `lorry-cushion` (scale.y 0.6 … 1.15), `snail-stalk-1/2` | `traffic.js` does it. From behind they are alive too: eyes in the mirrors, rosy rear lamps, a smile |
| `moon`, radius 10 m, scale it | `moon-asleep`, `moon-awake` (switch one off), `moon-smile` | the biggest lamp of the world: its face looks to -z |
| `signal` | `signal-lid-1/2/3`: x 0 = open, the lamp shines, -80° = shut, it is out; 1 stop, 2 wait, 3 go | hangs over a crossing |

## Where they run
| piece | measures |
|---|---|
| `bus` | the roof: 3.2 × 8.4 m, top at y 1.62 |
| `lorry` | the cushion: middle at (0, 0.40, -1.30), radius 1.6, oval |
| `board` | `board-flap`: x 0 = stands with its word (`board-face` 2.3 × 1.25 m), 90° = lies ahead as a piece of the way, 2.7 × 3.0 m, top at y 0. Next hinge 3.25 m further |
| `lamp` (middle of the ball 1.95 m high), `lamp-post` (5.5 m) | `lamp-ball`, `lamp-cap`. The moth hugs `lamp`: M.root 3.2 m from its middle and 1.25 m over the floor, looking at it |
| `lantern` | to carry: 0.86 m high, origin = its foot, `r` 0.32 |
| floors | `K.floor` of the shared kit; the back of the moth is 0.60 over its middle, its wings are not for walking |

## What stands in the canyon
`rock-1/2/3` (33, 42, 29 m high, y 0 = height of the way; the foot gets thin at the lowest ledge and goes back into the wall, so put them at a wall and not on open ground) · `shelf` (balcony, top y 0) · `arch` (26 m wide and 17 m high inside, over the way) · `house-1` stands, `house-2` hangs from y 0 · `light-moon`, `-cup`, `-note`, `-leaf`, `-fish`: pictures of light, 4 m, on a beam that reaches into the wall · `lanterns`: 36 m across the canyon · `mesa-1/2`: far away behind everything. All of them as instances with `K.add`.

Build: `bash go_neon.sh <work folder>`. Look: `see.py` (without a browser), `page_n.html` + `scenes_n.js` (in the light of the game, through `../planet5/serve5.cjs`).
