# The fourteen gadgets of TINY TEAM 2 (Blender E)

Files: `tinyteam2/models/gadgets.glb` (all gadgets, 0.6 MB, no textures) and `tinyteam2/models/gadgets.json` (how the hands hold them, arm poses, what moves).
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
