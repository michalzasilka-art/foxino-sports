# TINY TEAM 2 · planet 5 BUBBLE OCEAN: the fine kit (Blender A, 24 Dec 2026)
THE SINGING REEF: letters hang under shy jellyfish (from the third word on also as a pearl in a shell that wants to shut), the word is a melody on coral pipes, the whale answers and carries both out through the roof of the water.
Files: `tinyteam2/models/ocean.glb` (563 kB, 42 pieces, 38 of them with a far form, 24 also with a form for Low), `ocean.json` (sizes, triangles, names of the parts), `blender/tf-a/ocean/sea-light.js` (the light under water, ready to copy). Pictures: notes `tinyteam/future/a/planet5/ocean-sheet.jpg`.
Axes as in the platform kit: y up, metres, the players walk to +z, **+x is on their LEFT**. Things with a face look to -z (to the players), things one drives (`boat`, `whale`, `fish`) go to +z.
No word, letter or sign is in the file; the letters come from the game onto the plates `…-face`. No name of a hero, no name of a planet: every piece can be used in every other game.

## Load
```js
import { makeKit } from '/shared/future/kit.js?v=1'; import { lowForms } from '/shared/future/zip.js?v=1'; import { addDays, LIGHTS } from '/shared/future/future.js?v=1';
const g = await loader.loadAsync('./models/ocean.glb?v=1'); if (low) lowForms(g.scene);
const K = makeKit(g.scene, { low, accent: 0xff8a76, ground: 0xf0b478 });                      // ground = the sand, also on top of every hill
K.add('terrace-2', { x: 15.5, y: -1.2, z: 9, yaw: 0.4, color: 0xa080f2 });                    // scenery: many copies, one drawing for each kind; color = the tint of this copy
const pipe = K.thing('note-pipe', { x: 0, y: 0.9, z: 25, colour: 0xffbe52 }); scene.add(pipe); // things with moving parts: K.thing, the far form copies the poses by itself
pipe.getObjectByName('note-pipe-lid').rotation.x = 1.0;
```
Use the packed file (`models/ocean.glb`): in the unpacked one every material is its own drawing.

## Colours
Tints that look good in this light: coral `ff8a76` · warm yellow `ffbe52` · violet `a080f2` · rose `f9a2bc` · green `2fae86` · whale `3c63dc` · sand `f0b478`. **Big hills in rose and violet, not in coral:** in the shade coral turns red, and red and blue lines belong to VOLT and PIX. Nothing large behind the players is white: the sand is apricot, the way (`sand-way`) one step lighter.
Fixed second colours can be changed in `K.thing` with `colours: { 2: arms, bells, seats · 3: the dark inside · 4: belly, whites of the eyes · 8, 9: eyes }`. Turquoise (`F_Use`) is only where hands go. `F_Glow-7` is the light that gets brighter with a tone.

## What sings: the movement and the tone belong together
| piece | node | moves | when the tone comes |
|---|---|---|---|
| `note-pipe`, one for each letter, 1.62 m apart, any number | `note-pipe-tube` | scale.y = length in metres, from 1.25 | long = low, short = high |
| | `note-pipe-head` | position.y = 0.30 + length; scale 1 → 1.12 on the tone | he swells |
| | `note-pipe-lid` | rotation.x 0 shut · 1.0 open | opens with the tone, falls shut after it |
| | `note-pipe-light` | scale 1 → 1.3 | |
| | `note-pipe-face` | plate for the letter | empty = cream plate |
| `chime`, one runs through under it (4.6 m wide, 2.9 m high) | `chime-1` … `chime-5` | rotation.z and .x ±0.35, swings out | when it passes the middle; 1 (left, big) = low, 5 = high |
| `drum`, one jumps on it | `drum-skin` | position.y 0.60 rest · 0.42 pressed · 0.68 throws | at the lowest place; skin 0.60 to 0.71 m high, 0.86 m radius |
| `horn`, calls the whale | `horn-bell` | scale 1 → 1.2 | hands on the two hoops at (±0.40, 1.12, -0.52), mouth piece at (0, 1.12, -0.93), the player stands at z = -1.35. It sounds to +z |
| `shy-flower` | shapes `squeeze` 0…1, `open` 0…1 | K.shape or `morphTargetInfluences` | hides from a hand, blooms when it hears a tone. `flower` = the same without shapes, for many copies |

## The letters
| piece | node | values |
|---|---|---|
| `jelly`: y = 0 is the middle of the letter; from 0.89 m below to 2.0 m above it | `jelly-hat-1` position.y | 0.95 up · 0.38 = shy, down · 1.57 with rotation.z -0.2 = the hat flies off |
| | `jelly-hat-2` | 0.84 up · -0.11 down |
| | `jelly-hat-3` | 0.73 up · -0.61 down |
| | `jelly-arms` | 0.86 · 0.36 down; rotation.x and .z ±0.1 swing |
| | `jelly-lid-1`, `-2` | rotation.x 0 awake · -0.6 shy · -1.40 shut · +0.2 surprised |
| | `jelly-face`, `jelly-face-back` | the same letter on both, both can be read, never mirrored |
| `clam`: stands on the floor | `clam-lid` rotation.x | 0 shut · 0.09 peeps out · 0.63 wide open: open it to here before the letter counts as shown |
| | `clam-eyelid-1`, `-2` | rotation.x 0 · -1.40 shut |
| | `clam-pearl` (with `clam-face`) | hide it and take the piece `pearl` when somebody carries the letter off |

Three hats that slide over each other: 1 goes 0.57 m, 2 goes 0.95 m, 3 goes 1.34 m, all in the same time (0.35 s down, 0.5 s up with a small bounce).

## The boat for both (round = up, slim = down)
| node | moves |
|---|---|
| `boat-fold` | scale.y 1 blown up · 0.2 slim |
| `boat-top` (seats, lamps, glass, handles) | position.y = 0.98 - (1 - fold) |
| `boat-pump` | position.y 0.96 … 0.72: VOLT blows it up |
| `boat-wheel` | rotation.z (local) ±0.9: PIX steers |
| `boat-fin-1`, `-2` | rotation.z ±0.5 · `boat-prop` rotation.z turns |
| `boat-lamplid-1`, `-2` | rotation.x: tired +0.6, wide -0.4: the other way round than at the jelly, because the boat looks to +z (children of `boat-lampsocket-…`, they are turned to the side) |
| `boat-dome` | glass, own drawing; hide it on Low |

Seats: figure at (±0.55, boat-top.y + 0.10, 0.12) of the boat, pose `sit`, looks to +z. Wheel at (0.44, boat-top.y + 1.14, 0.73), pump grip at (-0.44, boat-top.y + 1.34, 0.74). 3.5 m wide without fins; y = 0 is the turquoise line, 1.2 m below it is the bottom.

## The whale (26 m, swims to +z)
Deck 5.4 x 6.9 m at y = 3.12, middle z = -0.4; handles at (±1.15, 4.08, 2.38), players stand at z = 1.75, pose `push`. The blow hole is at (0, 3.1, 4.7).
| node | moves |
|---|---|
| `whale-tail-1`, `-tail-2` | rotation.x: swims with -0.25 … +0.15, the second one a quarter beat later; rotation.y ±0.35 = he turns |
| `whale-fin-1`, `-2` | rotation.z ±0.3 |
| `whale-eye-1`, `-2` | rotation.y ±0.3 looks round (children of `whale-socket-…`, turned 50° to the side) |
| `whale-lid-1`, `-2` | rotation.x 0 · **+1.40** shut · -0.2 surprised (he looks to +z, so it is the other way round) |

His mouth is a smile of light, it stays shut: he sings with the light and the eyes. The first picture from the van: `drop` with the whale in it, scale 0.52, at (0, 2.4, 0) of the bowl, tail and body bent (0.45), children `drop-water` (glass, radius 6.5). Last picture: he breaks through the roof of the water (y = 26 in `sea-light.js`), put a ring of bubbles there.

## Small life and scenery
`crab`: `crab-cup` position.y 0.18 → 0.0, `crab-front` and `crab-legs` go in = he hides. `fish`: one drawing for a whole swarm with `K.add` (63 / 16 / 8 triangles). For `scatter.js`: `bit-shell`, `bit-pebble`, `bit-star`, `bit-pearl`.
| piece | size in metres | triangles near / far / Low |
|---|---|---|
| `terrace-1` … `-4` hills in round steps, sand on top at y = 5.2 / 7.8 / 10.4 / 15.6 | 14 to 23 wide | 538/163/61 · 818/251/89 · 818/251/89 · 1,098/339/117 |
| `coral-pipes-1` … `-3` | 6 high | 650/150/45 |
| `coral-table-1`, `-2` | 6 and 4 wide | 404/95/79 · 280/70/58 |
| `coral-fan` · `coral-dome` | 5 · 4 wide | 676/267/85 · 342/70/21 |
| `coral-arch` one goes through | 12 high, the gate itself 16 wide | 864/280/80 |
| `kelp-1`, `-2` · `grass` | 6.7 · 1 high | 819/250/101 · 81/54/36 |
| `flower` · `stones-1`, `-2` | 2.7 · 3.7 wide | 654/175/85 · 140/85/30 |
| `lampweed` light beside the way | 2.5 high | 172/43 |
| `seabed` with waves, `seabed-flat`, `seabed-rise` (side of the valley, goes up 7 m to +x) | 16 x 16, fit edge to edge | 162/32/2 · 32/8 · 96/16/8 |
| `sand-way` | 7 wide, 8 long | 48/12/6 |
| `ridge-1`, `-2` background only | 60 wide | 88/48/32 |

| thing | near / far | | thing | near / far |
|---|---|---|---|---|
| `note-pipe` | 898 / 317 | | `boat` | 2,545 / 672 |
| `jelly` | 1,374 / 365 | | `whale` | 2,870 / 779 |
| `clam` · `pearl` | 1,354 / 394 · 428 / 156 | | `drop` | 1,296 / 384 |
| `chime` · `drum` | 840 / 284 · 496 / 56 | | `crab` | 732 / 206 |
| `horn` | 1,220 / 280 | | `shy-flower` | 654 / 175 |

## The light under water
`sea-light.js`: a net of light that creeps over the way, the bright roof of the water, five rays that swing (three on Low). Two small painted pictures, 14 triangles, no reflection, no extra lamp. `const SEA = seaLight({ THREE, roof: 26, y: groundY + 0.11, low }); scene.add(SEA.root); … SEA.update(seconds)`. The net must lie over `sand-way` (its top is 0.07 m above the bottom). The day that goes with it:
```js
addDays({ sea: { light: 3, sky: [0xeaf8ff, 0x8fc4ff, 0x4f8ff0, 0x3a6fd8], stars: 0, sun: [0xffe9cc, 2.35, 150, 62], shade: [0xb49cff, 0xffc0a8], fog: [20, 96], ground: 0xf0b478, moons: [], big: { ...LIGHTS[3].big, at: [0, -80], r: 0.5 } } });
```

## Counted in a test level (6 jellies, 5 pipes, whale, boat, crab, swarm, 60 pieces of reef; `scenes_o.js`)
Only the planet, without the platforms, the figures and the shadows. Eleven places along the way, both directions, both lenses at the same place and at two places.
| | one lens | two lenses, worst place | goal |
|---|---|---|---|
| High | 34,800 triangles, 149 drawings | **48,600**, 277 drawings | 55,000 |
| Low | 15,400 | **27,400** | 30,000 |

## Good to know
- Asset check: no faces in the same plane, no holes in the ground, all names once. It still names two things that are meant so: no uv (there are no pictures, only the plates have uv) and the letter plates float 2 to 3 cm before their dish.
- Not in the kit: bubbles (the game has them), the spray when the whale breaks through the roof, the notes that fly.
- Not tested on a phone and not in the game itself, only in my test page.
- Build: `bash blender/tf-a/ocean/go_ocean.sh <work folder>` (numpy, no Blender window). `see.py` draws one piece in 4 s. Test page: `page_o.html` + `scenes_o.js`.
