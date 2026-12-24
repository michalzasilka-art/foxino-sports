# The heroes: VOLT (red) and PIX (blue)

One model for both, and for every later pair: `shared/future/models/heroes.glb` (128 KB) and the helper `shared/future/hero.js`. Nothing in them knows Tiny Team. Blender A, 24 Dec 2026, branch tf/a. Pictures: shared notes `tinyteam/future/a/heroes/`. The three rough designs before it: `ROUGH.md`.

## Use it
```js
import { dressHero, headRoom, HEROES } from './hero.js';                       // look = the module future.js (the same one the game uses, never a second ?v=)
const h = dressHero({ THREE, look, gltf, skeleton, low, ...HEROES.a });        // skeleton = any THREE.Skeleton with the joints of sports/models/rob2
scene.add(h.root);  h.pick(tall);  h.eyes('happy');
```
**A third hero in one line:** `dressHero({ THREE, look, gltf, skeleton, line: 0x18c95a, paint: 0x20b456, marks: 'halo', eyes: 'wink' })`. Two on one skeleton file: clone the joints, one skeleton each.

| | |
|---|---|
| `line`, `paint` | colour of the light lines and of the contour; colour of the painted discs and rings |
| `marks` | `'fins'` (VOLT), `'halo'` (PIX), `'none'` |
| `h.form(0/1/2)`, `h.pick(tall)` | near, middle, far; `tall` = height of the figure / height of the picture. Limits High .24 / .05, Low .34 / .062 |
| `h.eyes(name)`, `h.blink(0..1)` | the eyes, see below |
| `h.shine(k)` | the lines: 1 = normal, 1.6 = a pulse |
| `h.jet(k)` | the light in the soles: 0 = off, 1 = normal, 2 = he hovers |
| `h.colour(c)` | lines and contour get another colour while the game runs (the painted discs stay) |
| `h.contour(on)`, `bright` | the line round the figure; how white the shell is in the shade (1.36) |
| `h.parts`, `h.drop()` | every mesh of him; takes him away |

Names, colours, marks and eyes of the two stand in ONE place: `HEROES` in `hero.js`.

## Nodes of the file
| Node | What | Triangles near / middle / far |
|---|---|---|
| `Body` | shells, dark joints, window | 5058 / 2076 / 644 |
| `Lines` | the glowing lines (strips of the shell itself, they cannot flicker) | 1196 / 632 / 172 |
| `Jets` | light in both soles | 40 / 24 / none |
| `Fins`, `FinsLines` | VOLT | 580 / 328 / 128 |
| `Halo`, `HaloLines` | PIX | 748 / 460 / 156 |
| `Face_<name>` | eyes, children of the joint `Head`, own pivot between the eyes | 48 to 96 |

Forms: no ending, `_LOD1`, `_LOD2`. **VOLT 6874 / 3060 / 944, PIX 7042 / 3192 / 972.** With the contour one draws 11,500 to 11,800 / 4,900 to 5,200 / 2,000 in 5 drawings (body, lines, jets, eyes, contour; far 4).

30 joints, names, order and rest pose of `rob2`; every corner belongs to one joint only. In Tiny Team (scale .94) the top of the head is at 1.73 m (Rob: 1.60), the fins of VOLT end at 1.75, the ring of PIX at about 1.82; the head is 38 % of the height.

**Materials** (first word = kind of future.js): `shell_white` f6f1ec · `dark_joint` 3a3f5c · `shell_visor` d28c5c, dark in the corners · `colour_paint` white = tint · `glow_line` white = tint · `glow_jet` ffd9a0 · `glow_eyes` fff4dc. No textures.

**Eyes:** `calm` (round, PIX) · `calm_square` (soft squares, VOLT) · `happy` · `surprised` · `sad` · `cross` · `dizzy` · `stars` · `wink` · `asleep`.

## The contour (Coder 3)
One more drawing per hero, no stencil buffer, no pass over the picture, the same on Low: a bigger skin inside out, pushed out along welded normals and set .22 m back in depth, so his own arms and legs cover it and only the line towards the world stays. 11 mm, never thinner than 1.6 points, whatever the lens: it asks the renderer before every drawing, so split screen needs nothing. `CONTOUR` in hero.js holds the numbers. Head and hands use the same form as the body, the rest the next lighter one. Weak point: under the soles the ground covers it.

## For figs.js (Coder 5)
**Done: both heroes run in the game since tf/c5 d25fcab3 (Coder 5).** The numbers below are the ones of the game where it says so; the van seats (map.js, Coder 3) are still open. First tested on a copy of the joints of tt5 dace89c1.

1. **Both have Rob's skeleton now.** So the `b` numbers of gadgets.json fit both heroes: `hold.b`, `left.b`, `touch.*.b`, `stand.b`. In the test all five things (wheel, lever, key, tray for two, handle) have 0 mm between hand and grip, all 14 gadgets sit in the hand. The `a` numbers and `P.hugA` are Foxino's.
2. **The wide head needs room.** `const room = headRoom({ THREE, bones });` then `room.off()` before `L.undo()` and `room(l, r)` right after `L.update(..)` + `updateMatrixWorld`, BEFORE a gadget is put into the hand; `0` for a hand that holds a thing of touch (`H.w > 0`). It has to come after the living layer, because that one brings the arm up to 15 cm further. Without it: high five 32 cm of the hand in the head, palm 28, scratch 12, yay 10. With it: hands at most 2 cm, forearm 4 cm. What stays is the upper arm under the edge of the head (shrug 9 cm, seen by nobody).
3. **High five:** `FIVE.k` .41 → .5 (both arms are equally long now). In the game: 1.0 m apart, the hands meet at 1.18 m.
4. **Hug:** .82 m between them in the game (`HUG.gap` in figs.js). My .70 was too near: the windows pushed into each other.
5. **Van:** both seats 8 cm lower and 8 cm further ahead (`SEAT[w].y -= .08; .z += .08` in map.js), then the fins of VOLT have about 4 cm to the glass. As it is they stick out 7 cm.
6. **Hand to the chin** (`HEAR[0]`): the hand covers one eye. Lower it a little (R y .3 → about .15).
7. The line with `/^(Body|Heart|Screen|Hatch|Face_)/` goes away: `h.pick(t)` does it. Eyes for your moods: laugh → `happy`, surprise → `surprised`, sad → `sad`, wrong answer → `dizzy`, a whole word → `stars`, long waiting → `asleep`, focus → `calm` or `calm_square`.
8. `COLOUR` of the gadgets: red 0xf0382c and blue 0x2a62f0 look right in their hands (picture of the pair).

## Make it again
`heroes.py` (shapes, all numbers; run it for the triangle counts) with `hero_lib.py` → `hero_glb.py <raw.glb>` → `hero_pack.cjs <raw.glb> <heroes.glb>` (gltfpack, checks names, triangles, joints). Check: `hero_qa.py` in Blender without window. Quick picture without a browser: `hero_pic.py`. Pictures in the light of the game: `page_f.html` + `scenes_f.js`. Joints: `rob2-bind.json`.

## Checked and not checked
- Asset check: PASS, all forms of both heroes and all ten eyes (it still notes doubled corners at hard edges, that is meant).
- Seen in the picture page: diner, cold land, High and Low, all forms, a green third hero.
- In the running game: by Coder 5 (tf/c5 d25fcab3), who measured 0 to 4 mm between hands and grips. The start page takes the near form, split screen never does.
- **Not checked by me:** a real phone, the frame rate.
