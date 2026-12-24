# The parcel kit and the folding sheet (Blender C, 24 Dec 2026)
A floor in two halves that folds up along the line between the two players, and everything a parcel station needs. Made for planet 3, CARGO MOON, but nothing in it knows that planet: names say what a piece IS, colours come from the level.

| file | what |
|---|---|
| `tinyteam2/models/parcels.glb` | all pieces, near and far form (materials as in the platform kit: shell, colour, ground, dark, metal, glow, use, way) |
| `tinyteam2/models/parcels.json` | per piece: tris, min, max, tint, kids (moving nodes and where they sit), moves, spots, grips, tray, lift. The table at the end of this page is made from it |
| `blender/tf-c/planet3/fold.js` | the folding sheet. For `shared/future/`; needs only THREE and a kit from kit.js |
| `blender/tf-c/planet3/cg_scenes.js` | an example level (`layout`), the home planet (`makeHome`), the giant parcel (`makeGiant`). To copy from, not a finished level |
| `blender/tf-c/planet3/page.html` | the test page behind all pictures |

Axes: y up, metres, players walk to +z, **+x is on their LEFT = side 1 = VOLT**, -x = side -1 = PIX.

## The folding sheet
```js
import { makeKit } from './kit.js'; import { makeFold, play } from './fold.js';
const g = await loader.loadAsync('./models/parcels.glb'), J = await (await fetch('./models/parcels.json')).json();
const K = makeKit(g.scene, { low }), F = makeFold({ THREE, K, z0: -8, z1: 88 });     // panels, hinges, outer flaps, tape and cut ends, in steps of 16 m
F.add('block', { x: 7, z: 12, color: 0xe2a869 });                                    // like K.add, always at its FLAT place; the half comes from x
F.add('tile-2', { x: 3.4, y: 1.2, z: 73, way: 3 }, K2);                              // from another kit: platforms turn with their half too
const c = K.thing('crane', { colour: 0xffd21c }); c.position.set(-10.4, 0, 16); F.group(-1).add(c);     // pieces with moving nodes
scene.add(K.done(), F.group(1), F.group(-1));  F.calm(DAY.sky);  F.calm(homePlanet);
F.to(1);  F.to(0);                                                                   // folds up / lies flat in F.secs = 2.6 s
F.update(dt); K.update(dt, flatPlaces, lenses);                                      // every picture, in this order
```
- **Everything is worked out flat.** Walking, jumping, floors (`K.at`), collisions, words: use the flat places on both devices. Only the picture turns: lens, figures, round shadows and what they carry are multiplied by `F.mat(side)`. One number, `F.k`, says how far; so one number goes over the net.
- Figures: put them into `F.group(side)` and call `F.asFlat(() => FIG.a.update(...))`, so that hands on a thing are worked out while both halves lie flat. Sun shadows fall right on both halves.
- Going from one half to the other (x = 0) while it is folded: the core turns the lens (agreed with Coder 2). My page did not test that.
- 45 degrees for each half, never more: then the other half stands upright like a wall and one sees the friend walking on it. At a word gate the sheet goes back to flat.
- While it moves both stand still. The horizon stays calm in both pictures (`F.calm`).
- `slide: { x, y, tilt, late }` in `F.add`: a loose piece lies there when the sheet is folded (the small parcels roll into the fold).
- `F.close(k)`: the outer walls come up until the box is shut, for an ending.
- Road: 5 m on each side of the tape stay free. The sheet is 14 m wide on each side, then the outer flap.

## Parcels in the hands
`parcel-s`, `parcel-m` for one, `parcel-l` for two (one at each end). The rubber grips sit where the hands of the tray of `touch.glb` are. No new pose is needed:
```js
const t = FIG.thing('tray', 'a'), p = K.thing('parcel-m', { colour: 0x2fae62 }), j = J['parcel-m'];
t.mesh.traverse((m) => m.layers.disableAll());                                       // the tray is there, but nobody sees it
p.position.set(...j.tray.front.map((v) => -v)); t.mesh.add(p);                       // front: the one who looks to +z. back: the one at the other end
FIG.a.both(t);  FIG.a.both(null);
```
`lift` = how high its bottom is over the floor while it is carried. `parcel-x-face` is a flat field on both long sides with uv 0 to 1 for a picture sign.
Tested with VOLT and PIX, each of the three sizes, flat and folded: the hands are exactly where they are on the tray, wrists 12 cm from the middle of the rubber. Two at one `parcel-l` were tested flat only.

## Colours and tints
- `color` in `F.add` / `K.add` (`colour` in `K.thing`) dyes the body of a piece marked "color" in the table; "ground" pieces take the ground colour of the kit. Without it a piece takes the `accent` of makeKit; the card of the sheet is `ground: 0xdc9c5f`.
- Card tones for heaps: 0xe2a869 0xd39355 0xe9b87f 0xc98a50 0xd8a06a. Strong: green 0x2fae62, orange 0xff8a1e, violet 0x7d55e0, lemon 0xffd21c. Strong colours only on parcels of the task.
- **White heroes with a red and a blue line:** no white ground, no big white walls behind them, no pure red or blue. The light pieces are pearl grey-violet (0xcac7df) on purpose.
- Glow as everywhere: turquoise = one can use it, warm yellow = the way.

## Places for words
`spots` in the json: in, on, under, between, next to, behind, in front of, each a place in the piece's own axes. "Under" and "on" are true in the half of the one who looks for it: so ask for places in ONE half only.

## Moving nodes
`play(root, J.carton.moves, 'carton-wall', k)`: k 0 = as in the file, 1 = the other end. The table shows node, axis, from and to.
- **carton**: first the four walls, then lids 1 and 3, then 2 and 4 on top. Closed: 2.2 m outside, no gap.
- **stamp**: its head has to stop on the parcel: `stamp-head` y = top of the parcel + 0.374. The 2.14 of the table is a parcel-m on the belt (belt top 0.92).
- **snail**: `snail-tape-flat` is seen while the sheet is flat, `snail-tape-fold` while it is folded (switch `visible` in the middle). Its roll has a radius of 1.62 m: `snail-roll` rotation.x = - way / 1.62.
- **crane**: `crane-top` turns, `crane-hook` goes 5.0 to 3.0 m; the magnet is turquoise at its ends. Rails are 8 m long.
- **eyes** (crane, snail): `…-eye-N` rotation.y / .x looks, `…-eye-N-upper` rotation.x is the lid (0 as in the file, wide +0.12, tired -0.55, shut -1.25: more than on the slider of planet 2, because the lower lid does not move here).
- **giant**: 30 m high. `makeGiant` opens it and lets its parcels fly (`open(k)`, `fly(t)`); 1,200 parcels in High, 400 in Low.

## What it costs (the example level with all kinds of pieces, with shadow picture, without heroes)
| | two lenses, worst place | one lens |
|---|---|---|
| High | 38,277 flat with the word gate · 29,473 folded | 24,314 |
| Low | 29,783 flat with the word gate · 29,758 folded | 17,789 |
| last picture, 1,200 / 400 parcels | | 27,219 / 17,761 |

Limits were 55,000 and 30,000. Low has nearly no room left at the word gate, and the example is fuller than a room should be: at most about 15 kinds of pieces in one room (the example shows up to 143 drawings in one picture; with 15 kinds it stays under 120). The word gate is the heaviest thing (3,734 near, twice, and its shadow): no platforms and no crane next to it. If things threw their shadow with the far form in Low, every gate would save about 2,200 triangles.

## All pieces
Size = width x height x depth in metres; "bottom" only where it is not on the ground. Tint: what `color` or the ground colour dyes.

| piece | near | far | size | bottom | tint |
|---|---|---|---|---|---|
| `panel` | 14 | same | 14 x 0.51 x 8 | -0.5 | ground |
| `panel-end-1` | 78 | 6 | 14 x 0.5 x 0.02 | -0.5 | own colours |
| `panel-end-2` | 78 | 6 | 14 x 0.5 x 0.02 | -0.5 | own colours |
| `panel-flap` | 132 | 20 | 14 x 0.51 x 16 | -0.5 | ground |
| `hinge` | 16 | 10 | 0.98 x 0.49 x 8 | -0.49 | own colours |
| `hinge-end` | 7 | 4 | 0.98 x 0.49 x 0 | -0.49 | own colours |
| `tape` | 4 | same | 0.86 x 0 x 4 | 0.03 | own colours |
| `tape-line` | 4 | same | 4.28 x 0 x 4 | 0.05 | own colours |
| `post` | 88 | 25 | 0.48 x 1.26 x 0.48 |  | own colours |
| `crater-1` | 180 | 45 | 5.5 x 0.24 x 5.5 |  | own colours |
| `crater-2` | 180 | 45 | 3.25 x 0.24 x 3.25 |  | own colours |
| `print-arrow` | 5 | same | 2.8 x 0 x 2.32 |  | color |
| `print-star` | 8 | same | 2.6 x 0 x 2.74 |  | color |
| `print-heart` | 12 | same | 2.6 x 0 x 2.67 |  | color |
| `parcel` | 60 | 14 | 1.23 x 1.11 x 1.23 |  | color |
| `parcel-flat` | 60 | 14 | 1.83 x 0.71 x 1.33 |  | color |
| `parcel-tall` | 60 | 14 | 1.03 x 1.91 x 1.03 |  | color |
| `bit` | 16 | 12 | 1 x 0.91 x 1.01 |  | color |
| `block` | 156 | 42 | 4 x 2.42 x 4.03 |  | color |
| `block-low` | 156 | 42 | 4 x 1.22 x 3.63 |  | color |
| `heap-1` | 384 | 120 | 6.55 x 2.98 x 6.52 |  | color |
| `heap-2` | 180 | 60 | 5.12 x 2 x 3.86 |  | color |
| `heap-3` | 336 | 100 | 3.89 x 2.01 x 9.12 |  | color |
| `open-box` | 84 | 82 | 4.21 x 2.23 x 3.37 |  | color |
| `shelf` | 180 | 68 | 4.4 x 3.55 x 1.71 |  | color |
| `table` | 140 | 32 | 4 x 1.7 x 2.1 |  | color |
| `buggy` | 770 | 158 | 2.3 x 2.34 x 4.01 |  | color |
| `belt` | 98 | 34 | 2.1 x 1.1 x 4 |  | own colours |
| `belt-end` | 126 | 30 | 2.08 x 0.64 x 0.35 | 0.46 | own colours |
| `belt-mark` | 4 | same | 0.92 x 0 x 0.56 | 0.92 | own colours |
| `rail` | 12 | same | 1.9 x 0.17 x 8 |  | own colours |
| `parcel-s` | 394 | 40 | 0.82 x 0.51 x 0.93 |  | color |
| `parcel-m` | 394 | 40 | 0.98 x 0.86 x 1.19 |  | color |
| `parcel-l` | 394 | 40 | 1.38 x 1.06 x 1.39 |  | color |
| `puzzle` | 248 | 64 | 1.39 x 1.39 x 0.34 | 0.03 | color |
| `carton` | 136 | 104 | 8 x 0.11 x 7.78 |  | color |
| `scan-gate` | 364 | 110 | 5.66 x 3.95 x 1.24 |  | own colours |
| `stamp` | 726 | 155 | 4 x 4.76 x 1.51 |  | color |
| `crane` | 1,984 | 326 | 2.52 x 8.46 x 9.09 | 0.2 | color |
| `snail` | 2,272 | 350 | 3.85 x 4.88 x 7.46 | -0.38 | own colours |
| `giant` | 1,506 | 642 | 30.06 x 30.03 x 30 | -15 | ground |

## Nodes that move
Angles in radians. "Sits at" = the axis, in the piece's own metres.

| piece | node | sits at | moves | from | to |
|---|---|---|---|---|---|
| `parcel-s` | `parcel-s-face` | (0, 0, 0) | picture sign | | |
| `parcel-m` | `parcel-m-face` | (0, 0, 0) | picture sign | | |
| `parcel-l` | `parcel-l-face` | (0, 0, 0) | picture sign | | |
| `puzzle` | `puzzle-face` | (0, 0, 0) | picture sign | | |
| `carton` | `carton-wall-1` | (1, 0.1, 0) | rotation.z | 0 | 1.57 |
| `carton` | `carton-wall-2` | (0, 0.1, 1) | rotation.x | 0 | -1.57 |
| `carton` | `carton-wall-3` | (-1, 0.1, -0) | rotation.z | 0 | -1.57 |
| `carton` | `carton-wall-4` | (0, 0.1, -1) | rotation.x | 0 | 1.57 |
| `carton` | `carton-lid-1` | (3, 0.1, 0) | rotation.z | 0 | 1.57 |
| `carton` | `carton-lid-2` | (0, 0.1, 2.89) | rotation.x | 0 | -1.57 |
| `carton` | `carton-lid-3` | (-3, 0.1, -0) | rotation.z | 0 | -1.57 |
| `carton` | `carton-lid-4` | (0, 0.1, -2.89) | rotation.x | 0 | 1.57 |
| `scan-gate` | `scan-gate-bar` | (0, 1.7, 0) | position.y | 0.4 | 3.2 |
| `stamp` | `stamp-head` | (0, 2.78, 0) | position.y | 2.78 | 2.14 |
| `stamp` | `stamp-face` | (0, 2.78, 0) | picture sign | | |
| `crane` | `crane-top` | (0, 0, 0) | rotation.y | -3.14 | 3.14 |
| `crane` | `crane-hook` | (0, 5, -6.42) | position.y | 5 | 3 |
| `crane` | `crane-eye-1` | (0.64, 8.05, -0.62) | rotation.y, .x (looks) | | |
| `crane` | `crane-eye-1-upper` | (0.64, 8.05, -0.62) | rotation.x (lid) | | |
| `crane` | `crane-eye-2` | (-0.64, 8.05, -0.62) | rotation.y, .x (looks) | | |
| `crane` | `crane-eye-2-upper` | (-0.64, 8.05, -0.62) | rotation.x (lid) | | |
| `snail` | `snail-roll` | (0, 2.2, -0.3) | rotation.x | 0 | -6.28 |
| `snail` | `snail-eye-1` | (1.28, 3.86, 1.95) | rotation.y, .x (looks) | | |
| `snail` | `snail-eye-1-upper` | (1.28, 3.86, 1.95) | rotation.x (lid) | | |
| `snail` | `snail-eye-2` | (-1.28, 3.86, 1.95) | rotation.y, .x (looks) | | |
| `snail` | `snail-eye-2-upper` | (-1.28, 3.86, 1.95) | rotation.x (lid) | | |
| `snail` | `snail-tape-flat` | (0, 0, 0) | visible | | |
| `snail` | `snail-tape-fold` | (0, 0, 0) | visible | | |
| `giant` | `giant-lid-1` | (11.4, 15, 0) | rotation.z | 0 | -1.9 |
| `giant` | `giant-lid-2` | (-11.4, 15, 0) | rotation.z | 0 | 1.9 |
| `giant` | `giant-lid-3` | (0, 14.52, 11.4) | rotation.x | 0 | 1.9 |
| `giant` | `giant-lid-4` | (0, 14.52, -11.4) | rotation.x | 0 | -1.9 |
| `giant` | `giant-light` | (0, 0, 0) |  | | |

## Grips for both hands
Four places of the rubber: left and right hand at the front (-z), then at the back (+z). Tray = where the origin of the tray of touch.glb sits in the parcel.

| piece | grips (x, y, z) | tray front | tray back | lift |
|---|---|---|---|---|
| `parcel-s` | (0.17, 0.25, -0.43) (-0.17, 0.25, -0.43) (0.17, 0.25, 0.43) (-0.17, 0.25, 0.43) | (0, 0.25, 0.23) | (0, 0.25, -0.23) | 0.41 |
| `parcel-m` | (0.17, 0.45, -0.56) (-0.17, 0.45, -0.56) (0.17, 0.45, 0.56) (-0.17, 0.45, 0.56) | (0, 0.45, 0.1) | (0, 0.45, -0.1) | 0.21 |
| `parcel-l` | (0.17, 0.55, -0.66) (-0.17, 0.55, -0.66) (0.17, 0.55, 0.66) (-0.17, 0.55, 0.66) | (0, 0.55, 0) | (0, 0.55, 0) | 0.11 |

## Places for words

| piece | places |
|---|---|
| `block` | on (0, 2.4, 0) · behind (0, 0, 2.9) · next to (2.9, 0, 0) |
| `block-low` | on (0, 1.2, 0) · behind (0, 0, 2.7) · next to (2.8, 0, 0) |
| `open-box` | in (0, 0.1, 0) · next to (2.1, 0, 0) · behind (0, 0, 2.2) · in front of (0, 0, -2.2) |
| `shelf` | on (0, 1.62, 0) · on top (0, 3.12, 0) · under (0, 0, 0) · next to (3, 0, 0) · behind (0, 0, 1.6) |
| `table` | on (0, 1.72, 0) · under (0, 0, 0) · between (0, 0, 0) · next to (2.8, 0, 0) · behind (0, 0, 1.9) |
| `buggy` | on (0, 1.12, 0.95) · under (0, 0, 0.1) · behind (0, 0, 2.9) · in front of (0, 0, -2.9) · next to (2, 0, 0) |
| `carton` | in (0, 0.1, 0) · next to (1.9, 0, 0) · behind (0, 0, 1.9) |
