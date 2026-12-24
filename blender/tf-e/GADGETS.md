# The fourteen gadgets of TINY TEAM 2 (Blender E)

Files: `shared/future/models/gadgets.glb` (all gadgets, 0.6 MB, no textures) and `shared/future/models/gadgets.json` (how the hands hold them, arm poses, what moves).
Build: `python gad_build.py` (numpy, Blender's own Python). `gad_lib.py` shapes and GLB writer, `gad_heads.py` the fourteen heads, `gad_hold.py` closes the hands (writes `hands/hold.json`), `gad_touch.py` measures hand against pot, `gad_qa.py` the asset check. `look.html` shows them in both hands on a local server, `?look=<path of future.js>` with the shared look.

| name | who | reads as | the part that works | loose |
|---|---|---|---|---|
| `grab` | Foxino | big hand | `move` fingers, `move2` thumb close | antenna |
| `spring` | Rob | trampoline on a spring | `move` mat goes down, `move2` coil gets short | propeller |
| `sun` | Foxino | sun wheel | `move` turns | flap |
| `frost` | Rob | snowflake | `move` turns | antenna |
| `scan` | Foxino | frame with a bar of light | `move` bar travels up and down | propeller |
| `magnet` | Rob | horseshoe | `move` spark grows | antenna |
| `switch` | Foxino | arrow between two lamps | `move` flips to the other side | flap |
| `speed` | Rob | lever on a half clock | `move` lever swings | flap |
| `net` | Foxino | landing net | `move` bag fills | antenna |
| `bubble` | Rob | ring with a bubble | `move` bubble grows, `move2` small ones rise | propeller |
| `goo` | Foxino | pudding pump | `move` pump goes down, `move2` drop falls | flap |
| `fan` | Rob | fan | `move` turns | antenna |
| `steerx` | Foxino | wheel between two arrows (left, right) | `move` turns | propeller |
| `steery` | Rob | paddle between two arrows (up, down) | `move` tilts | antenna |

## Frame
Metres, real size (about 0.85 m from end to end, they are meant to be a bit too big). Origin = middle of the grip, +y up (thumb), +z ahead (where it works), +x = his left. The grip leans 20 degrees ahead, that is how both hands close best.

## Nodes (example `grab`)
| node | what |
|---|---|
| `grab` | the whole gadget; `userData`: `move`, `pop`, `loose`, `glow` (only sun and frost: their own light colour) |
| `grab_body` | grip, round pot, line of light, vents, ring of the screen |
| `grab_screen` | the picture sign (glow), looks back to the player |
| `grab_pop` | the head that comes out with a click, modelled OPEN; closed = `translateZ(-userData.pop)` along its own z |
| `grab_move`, `grab_move2` | inside the pop: the parts that work |
| `grab_loose` | wobbles: antenna and flap = small turns about x (and y), propeller = spin about z |
| `grab_tip` | empty where the light comes out, its z = the way |
| `grab_body_far`, `grab_pop_far`, `grab_move_far`, `grab_move2_far` | the light version (up to 250 triangles). Show either near or far |

`userData.move` = list of `[part, 'rotation' | 'position' | 'scale', axis, value at rest, value at work]`: `for (const x of axis) node[what][x] = rest + (work - rest) * k`, k 0..1. A wheel has work = one full turn. Axis can be `xyz` (all three).

## In the hand
`gadgets.json` > `hold.a` (Foxino, bone RightHand) and `hold.b` (Rob, bone HandR):
```js
const s = hand.getWorldScale(v).x; g.position.fromArray(h.p).divideScalar(s); g.quaternion.fromArray(h.q); g.scale.setScalar(1 / s); hand.add(g);
for (const n in h.fingers) bones[n].quaternion.fromArray(h.fingers[n]);   // each frame, after the pose: these finger turns touch the grip and do not go into it
```
Measured: every finger 0.2 to 1 mm from the grip, none inside; thumb to pot 9 mm (Foxino), 0.7 mm (Rob).

Two arm poses for `pose({...})` of acting.js, in `gadgets.json` > `pose`: `carry` = low at the side, tilted out, the lens behind him sees head and screen, nothing in front of the face; `use` = up and out to the right, so his head does not hide it. Both with the same fingers.

## Materials
Five names, no textures, no colours of their own: `shell`, `colour` (the player's colour), `dark`, `metal`, `glow`. With future.js: `mesh.material = material(mesh.material.name, { color })`.

# The five things both hands hold

`shared/future/models/touch.glb` (0.18 MB, the same five materials, 680 to 1,180 triangles near, 124 to 300 far) and the part `touch` in `gadgets.json`. Build: `python touch_build.py` (after `gad_build.py`, it adds its part to the table). Checks: `touch_check.py` (does a hand go into anything), `touch.html` (both figures at every thing), `gad_qa.py -- touch`.

| name | what | moves | origin |
|---|---|---|---|
| `handle` | floats, one ring for each hand, the head has room between them: the grab glove pulls Foxino to it and he hangs | `loose` propeller spins about z | the middle between the two grips |
| `wheel` | six grips, leans 25 degrees like in a bus | `move` turns about z | floor, under the middle of the wheel |
| `lever` | bar for two hands | `move` about x from -0.38 (pulled to him) to 0.18 (pushed away); 0 = straight up | floor, under the pivot |
| `tray` | for two, one at each end, 1.0 x 0.92 m | nothing | middle of the plate, y 0 = where the plates stand |
| `key` | winds something up | `move` about z from -0.4 to 0.4, to and fro: the hands stay on it, it clicks on like a ratchet. Its shaft may turn on by itself between two games | the wall, axis 0.8 m over the floor |

Front = -z: he comes from -z and looks to +z, +x is on his left (as in Blender C's kit). Turquoise rings = here you can hold. Every grip is the grip of the gadgets, so the fingers of `hold` (right) and `left` (left hand) fit everywhere.

## Numbers in `gadgets.json`
`left.a`, `left.b` = the left hands round the grip, like `hold` (`fingers`: LeftHand..., HandL ...).
`touch.wheel` (and the others) = `{ node: 'move' | 'body', a: { L, R }, b: { L, R }, stand, pose, more, zero, move }`
- `a.L = { p, q }`: the joint of Foxino's left hand seen from the node (metres, turn). World place = `node.localToWorld(p)`, world turn = `node world turn * q`.
- `stand.a = { d, y }`: he stands d metres before the origin (at -z), the origin lies y over his floor (tray and key: that high). Handle: y was measured with his root 0.12 m over the floor, so over his root it is 0.12 less: 1.22 m for Foxino, 1.64 m for Rob; `touch.js` takes that off, the value in the table stays.
- `pose` for `pose({...})` of acting.js; `more` comes on top for every radian of the moving part, counted from `zero`: his body goes with it, his arms alone are too short.
- `next: 60` (wheel): a grip every 60 degrees. One hand after the other lets go and takes the next one: turn p and q about z by 60 degrees. Between -30 and +30 degrees nobody has to let go.
- Tray: the other one stands at the other end, turned by 180 degrees. The numbers are for the end at -z. Foxino holds it from below, Rob from above (so their wrists stay straight).

In the game `shared/future/touch.js` of Coder 5 does all of it. The test page has its own small version, `touch-hands.js`: `const H = handsOn(f, J, 'wheel', () => node, 'a')`, `H.before()` between `A.begin()` and `A.step()`, `H.after()` after the step. After the step the turn of the hand is still missing (A.hand gives it only a place): `after()` sets it and the fingers, and lets the forearm turn with the hand.

## Measured (both, both hands, whole stroke)
Hand joint to its place 0 mm. Arm at most 0.99 of its length (1 = straight). Bend of the wrist: handle 29, wheel 33, lever 38, tray 25, key 48 degrees at the most. No hand goes into anything next to the grip.
