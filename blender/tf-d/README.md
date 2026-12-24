# TINY TEAM 2: the flying van, the small planets, the Nest (Blender D)
Made by script (numpy, Blender's own python; no Blender window). x = to his LEFT, y up, z ahead, metres of the game (Foxino 1.55, Rob 1.6). Five materials with the names of `future.js`: `F_Shell`, `F_Colour`, `F_Dark`, `F_Metal`, `F_Glow` (colours are in the vertices), and `F_Glass` only on the van and on the drop of planet 5.

    python van.py <out>            python planets.py <out>            python nest.py <out>            node pack.cjs <out> van planets nest       (→ tinyteam2/models/, van, nest, gecko and rails → shared/future/models/)
    blender -b --factory-startup -P qa.py -- <out>/van.glb <out>/nest.glb        blender-asset-qa for every root, then: does any lens see the back of a face?

`shape.py` tools (round bodies, turned things, tubes, plates that lie on a body, the GLB writer) · `worlds.py` planets 2 to 8 · `vans.py` the three first designs of the sheet · `look/` a page for pictures with the real Foxino and Rob in the light of `future.js` (`day('diner')`, then `van.js`, `both.js`, `worlds.js`).

In the game: `fit(gltf.scene, { one: true })` of future.js = one drawing of every node (van 22, Nest 6, the planets 3 to 8, every far form 1). `look/one.js` loads the packed files that way.

## van.glb: a whale with wheels. Near 6,824 triangles, far 1,061
Ground = y 0, 2.6 m high, 3.1 m wide driving and 4.6 m flying, from z 1.7 to -3.7. Two trees in one file: `van` and `far_van` (the same names with `far_` in front; no door, lids, horn, seats). Show one of the two.

| node | what it does |
|---|---|
| `fold_FL`, `fold_FR`, `fold_BL`, `fold_BR` | driving 0, flying `rotation.z` = -PI/2 for the left ones, +PI/2 for the right ones: the wheel swings out and up, its hub looks down |
| `wheel_..` (in fold) | rolls round x |
| `jet_..` (in wheel, no mesh) | the middle of the ring of light in the hub; the jet blows along the van's -y when it is folded (in the node: +x left, -x right). Ring radius 0.32 |
| `tail_1` > `tail_2` > `tail_3` > `propeller` | the tail wags with `rotateY` (up to 0.35 each is without a gap), up and down with `rotateX`; the propeller turns round its z |
| `smile` | a line of light on the mouth; `scale.y` 1 = smile, 1.2 = laugh, 0.2 = straight; sad = -1 together with `position.z` + 0.08 (else the mouth hides its middle) |
| `lamp_L`, `lamp_R` > `lid_L`, `lid_R` | lamps = eyes. The lids turn round x: 0.5 more = sleepy, 1.1 more = shut (blink), 0.6 less = wide open |
| `horn` | squash it when they honk. `blow` (no mesh) = the hole on top: a whale blows (sparkles, a heart) |
| `door` | left side, hinge ahead: `rotation.y` 0 to -1.2 |
| `luggage` | hop, squash |
| `seat_a`, `seat_b` (no mesh) | the place for `pose = 'sit'` of figs.js (`pos` = this point) |

`tail_..`, `lamp_..`, `lid_..`, `luggage`, `horn`, `propeller` already have a turn of their own: multiply yours onto it (`rotateY(…)`, or keep the first quaternion).

## planets.glb: planet 1, SPACE DINER. Near 3,190 triangles, far 500
The middle of the ball is the origin, ball 9 m, the side one flies to = +z. `Diner` (`Diner_body`, `Diner_tray`, `Diner_ring` = drifting food, turns round its own y with `rotateY`, `Diner_land` = the place on the tray where the van stands, no mesh) and `Diner_far` (one mesh).

## planets.glb: planets 2 to 8. Near up to 3,000 triangles, far up to 450
For every planet two trees: `Name` (near) and `Name_far` (one mesh, does not move), and `Name_land` = where the van can stand on the plate (no mesh). The middle of the ball is the origin, ball about 9 m (4: 6.3 m and its rail 12 m), one flies to +z. Nothing comes nearer than 2.7 m to the middle of the plate, however the parts move.

**`look/moves.js` moves all of them**: a table for every planet, `const tick = life(THREE, near); … tick(seconds)`. It is tested on the page (`turning('t.jpg', url, [3, 8, 14.6])`). Every part has a turn of its own already: multiply yours onto it, as `part()` in space.js does.

| planet | names | what moves | near / far | drawings |
|---|---|---|---|---|
| 2 HOT & COLD | `Hot` | `Hot_fire`, `Hot_ice` (the halves; hinge behind, round y), `Hot_heart` (sleeps between them), `Hot_smoke` (in `Hot_fire`), `Hot_ring` (small sun and small moon), `Hot_pad` | 2,989 / 445 | 6 |
| 3 CARGO MOON | `Cargo` | `Cargo_crane_1`, `_2` round y with `Cargo_load_1`, `_2` in them (swing round z), `Cargo_ring` (drifting parcels: only sway, a whole turn would cross the plate) | 2,574 / 380 | 6 |
| 4 SKY RAIL CITY | `City` | `City_train` round y (it drives to where the angle grows) | 3,000 / 435 | 2 |
| 5 BUBBLE OCEAN | `Ocean` | `Ocean_orbit` round y > `Ocean_whale` > `Ocean_tail` round x; `Ocean_fish` round y; `Ocean_ring` (bubbles, up and down) | 2,996 / 418 | 7, one of them glass |
| 6 GIANT'S WORKSHOP | `Giant` | `Giant_finger_1` to `_4` and `Giant_thumb` round x (+ = they close), `Giant_gear` round y | 2,801 / 420 | 7 |
| 7 NEON CANYON | `Neon` | `Neon_gliders` round x (through the canyon and back over the top), `Neon_ring_1`, `_2` round y | 2,554 / 442 | 4 |
| 8 THE GRUMPY CLOCK | `Clock` | `Clock_hour`, `Clock_minute` round z (as built they are his moustache), `Clock_wheel_1` to `_3` and `Clock_key` round y, `Clock_hammer` round z (rings the bells) | 2,573 / 449 | 8 |

* **Planet 2 after the level** (idea: Blender C): `Hot_fire.rotation.y` = +36°, `Hot_ice.rotation.y` = -36° shuts the halves (`shut(scene, 0..1)` in moves.js). Then show the own tree **`HotDone`** (926 triangles, 2 drawings: `HotDone_smile`, `HotDone_rainbow`; let the rainbow grow from scale 0) at the same place and hide `Hot_heart`. Until then `HotDone` stays hidden.
* **Planet 5, one looks into the drop:** `Ocean_sea` is the drop turned inside out (only its far wall is seen, it shines a little), `Ocean_water` the clear glass in front (no shadow, last in the order). On Low `Ocean_water` can stay hidden, it still looks right.
* The rings of 7 and the rainbow of 2 dive under the plate in front, so the van stands free.

## nest.glb: THE NEST, the mother whale. Near 9,298 triangles, far 896 (`Nest_far`, one mesh)
The origin is the middle of the deck, its floor is y 0, flat and round, radius 12.8 m. Body from z 18.7 to -32, fins 53 m from tip to tip, the belly down to y -10.6. She looks to +z, the tail stands behind the deck (z < -15) up to 10 m. Ahead of z -5 m nothing is higher than 0.25 m over the deck. The four lanterns (z < -8) are 3.5 m high. `K` in nest.py = the size of everything.

| node | what it does |
|---|---|
| `Nest_body` | does not move (hull, deck, braided rim, windows, two round doors, jets, lamps, the smile = only a line of light) |
| `Nest_lids` | both eyelids: `rotateX` +1.1 = shut (blink), -0.6 = wide open |
| `Nest_fin_L`, `Nest_fin_R` | beat slowly with `rotateZ` (left +, right - = up; up to 0.25) |
| `Nest_tail_1` > `Nest_tail_2` | wag with `rotateY`, up to 0.2 each |
| places, no mesh | `Nest_land` (free inside the ring to 3.64 m), `Nest_a`, `Nest_b` beside the ring, `Nest_board` (back left, turned to the middle, 4 m wide free), `bip_01` to `bip_40` (planet p, number n = 5 (p - 1) + n, 1.36 m apart, on the mat in the colour of the planet), `Nest_blow` (hole on the forehead: sparkles), `Nest_jet_1` to `_4` (blow down) |

## clock.glb: THE GRUMPY CLOCKWORK, the boss of planet 8. Near 13,987 triangles (41 drawings), middle 4,912 (41), far 1,187 (19)
A twin-bell alarm clock on legs, 14.9 m high, feet on y 0, looks to +z. `grump.py` builds him, `look/grump.js` moves him (no imports, copy it into the game). One tree of joints; under every joint hang its shapes `<joint>_0` near, `_1` middle, `_2` far. Move only the joints.

```js
const s = gltf.scene; F.fit(s, { one: true });            // future.js, before grump()
const G = grump(THREE, s);                                // G.root = him, G.wheels = the three loose wheels
// in every picture:
G.far(d);                                                 // 0, 1, 2: only when it changes
G.feel('silly', 1 - Math.exp(-dt * 6));                   // or G.feel('silly') at once
G.p.wing = 40 + 32 * Math.sin(t * 9); G.p.cog += dt * 20; // whatever you want on top
G.set();                                                  // last: joints, spring arms, legs (0.2 ms)
```

| feeling | time | what one sees |
|---|---|---|
| `sleepy` | 7:25 | lids half shut, arms down to the ground, moustache hangs |
| `grumpy` | 8:20 | fists in his sides |
| `scary` | 8:20 | the first five seconds: bends forward, small pupils, claws up |
| `dizzy` | 4:52 | spirals for pupils, stars (`G.p.swirl`, `G.p.stars` = turns, let them run) |
| `silly` | 7:14 | squints, tongue out, bird out |
| `happy` | 9:15 | wide straight moustache, laughs, one foot up, bird out |
| `ask` | stays | WHILE THE TWO SET THE TIME: stands straight, wheel level, mouth shut, brows up, the eyes look up and away from the long hand by themselves (`G.p.watch`) |

* **The time**: `G.time(h, m)`, then `G.set()`. Red and short = hour, blue and long = minute. The hour hand goes on with the minutes: at half past it stands exactly between two figures (all 48 quarters of the twelve hours measured in the packed file: less than 0.1 degree off). `G.feel('ask', k)` never touches the time, every other feeling brings its own.
* Hands, nose, brows, lids, mouth throw no shadow (grump.js sets that): a shadow on the dial looks like a third hand. Leave it so.
* The dial: middle y 8.85, z 1.45, figures 0.8 m high on a circle of 3.0 m. `G.at(3)` = place of the 3 in the world.
* **The wheel round his waist** (`skirt`): upper side y 4.55, radius 3.95. One stands in front of the dial between z 1.8 and 3.8. The long hand at 6 comes down to y 6.1. It is level only when `lean`, `roll` and `yaw` are 0 (`ask`); else put the two on it by the matrix of `G.joint('deck')`.
* **Belly**: door 1.6 m wide, 1.8 m high (`G.p.door` 0 to 1), the cuckoo comes out by `G.p.bird` up to 2.2 m, his left wing waves with `G.p.wing`. `G.spot('throw')` = the place before the door where things come out.
* **Loose wheels** `Wheel1` to `Wheel3`: radius 1.5, 2.3, 3.2, upper side y 0, 0.45 to 0.55 thick. Near 603, 804, 1,072 triangles, middle 216, 288, 384, far 72, 96, 128: not counted above.
* Hands: `handL` [x, y, z] of the wrist, `aimL` where the fingers point, `palmL` where the palm looks, `curlL` 0 open to 1 fist, `pointL` the pointing finger alone, `G.hand('L')` = middle of the palm. The spring follows, however far he reaches.
* Smile, tongue, stars and spirals are hidden until a feeling needs them (up to 900 triangles more).

## rail.py: planet 4 SKY RAIL CITY, ROUGH pieces for the sheet of two ideas (not packed, not in the game)

`python rail.py <out>` writes `<out>/rail.glb`: `Geck` (> `Head` > `Lamp`, `EyeL/R`, `LidL/R`), `Body`, `Rear` (> `Lever`, `Tail1` > `Tail2` > `Tail3`), `Tower_round/leaf/stack`, `Wordtower`, `Post`, `Switch`, `Cube`, `Pin`, `Slab`, `Station`, `Spinner`, `Island`; names with `_far` are the light forms. The rail is made by code from points (`W.rail` in `look/city.js`). Pictures: `look/city.js`, then `look/railsheet.js` in look.html; the server must also serve the live `tinyteam2/` (VOLT and PIX).

## Checks
van and Nest: asset QA passes, near and far, also flying and with a bent tail. planets: QA says "floating" for what drifts round them (food, suns, parcels, bubbles, gliders, wheels), that is meant; nothing else.
clock.glb: `python -B check.py` (no Blender: holes, faces in one plane, loose parts, with open doors and with fists) and `qa.py` (Blender, every distance on its own). Only the stars and the two spirals "float", that is meant. Pictures: look/boss.js in look.html (`bossSheet`, `bossTimes`, `bossWay`, `bossPacked`).

## gecko.py, rails.py: planet 4 SKY RAIL CITY, the FINE kit (idea A, two sides of one rail)

`python gecko.py <out>` and `python rails.py <out>`, then `node pack.cjs <out> gecko rails` -> `shared/future/models/gecko.glb`, `rails.glb` (moved there on 24 Dec 2026). New materials in shape.py: `tint` (F_Colour), `tint1` (F_Colour-1), `use` (F_Use), `way` (F_Way): painted with 1 = the colour of the material, so another game can give other colours.
Helpers for the game, no imports: `look/gecko.js` (parts on a rail, all its movements), `look/rail.js` (a rail out of one line, points, route), `look/towers.js` (a city with instances and one light mesh). Pictures: in look.html `await import('/blender/tf-d/look/p4.js')`, then `P4.pieces()` and `P4.sheet('sheet.jpg')`; `P4.tally(0 or 1)` counts what one lens draws.
Traps: never two nodes with exactly the same shape (gltfpack shares it, fit() loses one); PIX's lens needs sun, shadow and sky turned with it.

## clockset.py: the clockwork set for planet 8 (a floor like a book, round stand, cuckoo box, bell, crank, cushions, far things in the sky)

`python clockset.py <out>` writes `clockset.glb` + `clockset.json`, `node pack.cjs <out> clockset` -> `tinyteam2/models/clockset.glb` (copy the json beside it). Same names as parcels.glb where fold.js looks for them (`panel`, `hinge`, `panel-end-1/2`, `hinge-end`), so makeKit() and makeFold() of shared/future take it.
Pictures: look.html with `window.FUT = '/shared/future/'` (the server must have a copy of the live `tinyteam2/` and `shared/`), `await import('/blender/tf-d/look/cs.js')`, `await CS.start()`, `await CS.sheet('sheet.jpg')`.
Traps: the kit shows the light form from 13 to 17 m on, so the light form of a big piece is the one that is seen; the file must hold every piece closed (kit.js bakes it as it lies in the file), so the coil of the cuckoo is packed at 0.12 of its length.

## clockside.py: the clockwork at the sides (clock tower with two axles, three cogs that bite, weight on a chain, cuckoo clock on a post)

`python clockside.py <out>` writes `clockside.glb` + `clockside.json`, `node pack.cjs <out> clockside` -> `tinyteam2/models/clockside.glb` (copy the json beside it). It uses `lister`, `table` and `save` of clockset.py.
All cogs have teeth of one size (`TOOTH` 0.416): two axles must be (teeth 1 + teeth 2) x 0.208 m apart. `bite()` in look/side.js gives the turn of the second wheel.
The light forms have no back. The set needs `F.calm(group)` in a level with a folding floor, otherwise it stands crooked while the floor is folded.
Pictures: look/side.js (needs cs.js, in look.html) for the pieces, look/sidegame.js for trying places in the running level.
