# The gadgets of TINY TEAM 2 (Blender E)

File: `tinyteam2/models/gadgets.glb` (all gadgets), `tinyteam2/models/gadgets.json` (how the hands hold them, what moves).
Built by `gad_build.py` (numpy, Blender's own Python). `look.html` shows them in both hands on a local server.

## Frame
Metres, real size. Origin = middle of the grip, +y up (thumb), +z ahead (where it works), +x = his left. The grip leans 20 degrees ahead, that is how both hands close best.

## Nodes (example `grab`)
| node | what |
|---|---|
| `grab` | the whole gadget; `userData.move`, `userData.pop` |
| `grab_body` | grip, collar, round pot, ring of the screen |
| `grab_screen` | the picture sign (glow), looks back to the player |
| `grab_pop` | the part that comes out with a click, modelled OPEN; closed = `translateZ(-userData.pop)` along its own z |
| `grab_move`, `grab_move2` | in the pop: the parts that work, see `userData.move` |
| `grab_tip` | empty where the light comes out, its z = the way |
| `grab_body_far`, `grab_pop_far`, `grab_move_far` .. | the light version (up to 200 triangles). Show either near or far |

`userData.move` = list of `[part, 'rotation' | 'position' | 'scale', axis, value at rest, value at work]`, so `node[what][axis] = rest + (work - rest) * k`, k 0..1. A part that spins has work = one full turn.

## In the hand
`gadgets.json` > `hold.a` (Foxino, bone RightHand) and `hold.b` (Rob, bone HandR):
```js
const s = hand.getWorldScale(v).x; g.position.fromArray(h.p).divideScalar(s); g.quaternion.fromArray(h.q); g.scale.setScalar(1 / s); hand.add(g);
for (const n in h.fingers) bones[n].quaternion.fromArray(h.fingers[n]);   // each frame, after the pose: these finger turns touch the grip and do not go into it
```
Skin to grip, measured: every finger 0.4 to 1 mm, none inside.

## Materials
Five names, no textures, no colours of their own: `shell`, `colour` (the player's colour), `dark`, `metal`, `glow`.
