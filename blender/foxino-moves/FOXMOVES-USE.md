# Foxino's moves for his football body

New files only; `models/foxino-football.glb` is not touched. No Blender window, no render queue: numpy + Node.

| File | What |
|---|---|
| `penalty/foxmoves.js` | player for the moves, `diveRoot` (where the root is in a dive so that the hands meet the ball), `mend` (two repairs of the body as it is loaded) |
| `penalty/models/pk2/foxino-ball.bin` + `.json` | the football moves; the json is only the list for reading (the same rows are in `MV.list`) |
| `sports/tennis/models2/foxino-tennis.bin` + `.json` | the tennis moves (same player) |

## In the game
```js
import { loadMoves, diveRoot, mend } from './foxmoves.js?v=2';
const MV = await loadMoves(new URL('models/pk2/foxino-ball.bin?v=2', import.meta.url).href), P = MV.on(fox);   // fox from loadFoxino()
P.play('p_run', 0.1);  P.update(dt);          // or, when the game keeps the time:  P.set('p_kick', t, dt)
if (P.ball(out)) ballMesh.position.copy(out); // the middle of the ball while he has it (world); null = he does not have it
```
- From then on no `fox.apply()` and no `settle()`: the player writes the bones, and the moves already stand on the ground (lowest point 0 to -2 mm in every frame).
- He looks along +z of `fox.root`; numbers in the json are metres at the game's size (1.55 m to the ear tips) from `fox.root`.
- Every row: `T` length, `loop`, `hit` second of the contact, `ball` / `p` place of the contact, `held` = from .. to (seconds) he has the ball: ask `P.ball(out)`, `speed` = metres a second at which the feet do not slide (other speeds: `P.speed = v / speed`), `end` = how far he has moved from the root when the move is over (add it to the root when the next one starts), `lies` = he lies or sits.
- `mend(mesh.geometry)` on the geometry as loaded, INSTEAD of the old tail rule in `foxino-glb.js`: that rule leaves 19 torn triangles of the tail behind the shorts, and one point of the shorts hangs on his little finger (an orange spike through the back of the shirt when the right arm goes up). Nothing else changes.
- The palms: fingers and thumb now bend to the inside of the hand (in the first part, 167dc95, they bent backwards).

## Football
| Name | What |
|---|---|
| `p_ready`, `p_run` | loops: on his toes before the kick, run-up (2.7 m/s) |
| `p_kick`, `p_chip`, `p_curl` | `fox.root` runs in until t = `still` (0.12), then it stands still. `ball` = middle of the ball from the root at the contact (`hit` 0.26): the root's place is ball spot minus `ball` (turned with him) |
| `k_ready` | loop, low in goal |
| `k_dive_low_L/R`, `k_dive_high_L/R` | ask `diveRoot(m, t, home, ball, out)` every frame. Both palms are on the ball from `hit` on; he ends on his knees with the ball at his belly, `k_up` starts there |
| `k_up`, `hold` | from the knees to standing, the ball high on his flat hand; `hold` = the same as a loop, his other fist pumps in front of his shoulder |
| `k_catch` | a ball straight at him, then up on the hand; `hold` fits after it |
| `k_miss_L/R` | beaten: stretches, misses, lies, thumps the grass |
| `c_slide` | knee slide: down on his knees at `down`, stands still at `stop`; the root starts with `speed0` and slows down to 0 at `stop` |
| `c_jump`, `c_dance` (loop), `c_point`, `c_plane` (loop, 2.7 m/s) | jump with the fist, dance, points to the crowd and to the sky, runs like a plane |
| `s_head`, `s_sit` | hands on his head and turns away; sits down |
| `whiff` | swings past the ball and sits down |
| `idle`, `wave` (loops), `m_juggle` (loop: ball from thigh to thigh, `P.ball`) | menu |

## Tennis
```js
const MV = await loadMoves('/sports/tennis/models2/foxino-tennis.bin?v=1'), P = MV.on(fox);
P.set('aim_fore', aim * 1.2, dt);  P.racket(racket);   // after the root has its place: puts the racket (origin in the grip, head +Y, strings +-Z; a child of the scene) into his right hand; its size stays yours
```
- `fox.body.rotation` stays 0, 0, 0: all leaning and turning is in the bones.
- `hit` and `p` = the middle of the strings from the root (`head.sweet` = 0.4786 m from the grip, your racket's size).
- `aim_*` can be played as slowly as you like: the feet step at the start and then stand still. `fore` / `back` start in the last pose of `aim_*`.
- `serve`: `P.ball(out)` is the ball from the hand, up in the toss (leaves the hand at 0.5) and down to the strings at `hit`. `bounce`: `P.ball(out)` always (on the ground at 0.5); `serve` fits after it at any whole second.
- `side_L/R` `speed` 2.6 and `run` `speed` 3.6 m/s = feet do not slide.
- Dives and smash: the clip has the height (`smash` hits at y 2.7), the root only moves along the court. Hips end where the root is.
- All 19: `ready`, `side_L/R`, `run`, `bounce`, `win`, `sad`, `stand` (menu, racket at his shoulder) are loops; `aim_fore`, `aim_back`, `fore`, `back`, `serve`, `smash`, `dive_L/R`, `miss` (spins and sits down), `late` (looks after it, shrugs), `fist` play once and end in the pose of `ready`.
- The ball must meet `p`, not the old place: he now jumps higher (`serve` 2.18 m, `smash` 2.74 m) and the dives go to the SIDE (root = ball minus `p`: 1.46 m beside him, 0.47 m high).
- His ears and hair have no bones on this body, so they can't follow late without a change of the body.

## Penalties since round 2 (23 Dec 2026)
The game now uses `foxino-ball2.bin` (fm_ball2.py) and `rob-ball3.bin` (blender/rob/rob_ball3.py). The first files stay as they were.

- New or made again: `p_wait` (waits for the whistle, weight from foot to foot), `p_set` (breath before the run), `p_runup` (0.56 s, the last step is the long one), `p_kick` / `p_chip` / `p_curl` (hit at 0.26), `k_ready` (3.6 s: balls of the feet, small steps to both sides, two claps between 1.4 and 2.3 s), `k_set` (0.3 s: the hop when the kick comes), `c_slide`, `c_point`, `m_low` (ball from foot to foot, menu). Rob: `wait`, `ready`, `set`, `go`, `runup`, `kick_R`.
- `penalty/pk2body.js` lies between the game and the bones, the same for both: `makeBody({ root, model, bones, places, read, put, ... })` gives `show(name, t, dt, p)`. Inside are `makeMover` (sports/tennis/tennis2move.js: planted feet, soft changes) and `makeLife` (sports/toy/toylife.js: breath, look, limbs that come late). The game goes on calling `F.do(name, t, k, dt, air)` and `R.do(...)`.
  - `k === Infinity` = another scene, nothing runs out. `F.rdt` = real seconds of this picture (breath goes on in slow motion). `F.look` = a point he looks at.
  - `again` = the clock of a loop was put on by the game (no snap). `on` = the next move begins exactly in the last pose of this one, so the old speed isn't added.
  - Set his place anew by more than 7 cm and the feet are planted anew; more than 0.5 m counts as a cut.
- `guard()` in pk2shot.js is the keeper's clock: he doesn't clap in the last 1.5 s before the kick, the hop begins 0.3 s before it.
- The run-up always starts from the same place, so from the tap to the hit it is always 0.7 to 0.8 s.

### The new body (sports/models/fox2)
- The same move file for both bodies. Its cheeks are wider and its fingers longer, so on it hands went through the face and fingers into the grass; made again for that: `cup` (one hand, beside his head: `F.hand('palm')` = where the cup stands), `k_miss_L/R`, `s_sit` (flat hands), `k_up` (front toes up).
- `penalty/pk2glove.js` makes the keeper's gloves out of the skin of his own hands (a little thicker, same bones, one mesh for both). The old body keeps the old gloves.
- In a dive `F.look` is not used: the look turned his face into his own arm.
- `pk_skin.js` measures it: `SK.all()` = every move once: lowest point, deepest hand; `SK.on()` = the same while the game plays; `SK.see(name, [[move, second, angle, up, distance, height], ...])` = close pictures. "Hand in LeftUpLeg" is nearly always the open leg of the shorts and no fault: look at the picture.

### Bake
`python fm_pack.py ball2` bakes all, `python fm_pack.py ball2 +name` one move. Then **always** `python fm_pack.py ball2 ~untwist` when a dive was baked: without it the forearms spin by 130 degrees at the start of the dive. `~name:0.03` rounds one finished move in the file (seconds of the bell); a `soft` value in the clip does the same while baking.

### Film and measure in the browser pane (no queue)
`node pk_save.cjs <folder> 5286` receives the pictures. Open `/penalty/index.html?hold=1` and in the page:
```js
await import('/blender/foxino-moves/pk_probe.js?x=' + Date.now()); await PK.go();
await PK.film('name', { gk: 0, right: true, type: 'chip', joy: 3, wait: .9, secs: 3.4, every: 5, who: 'F', zoom: 1.3 }, 48, 12);
PK.rep('F')   // each move: statue %, sliding feet, the fastest joint per picture, and the changes from move to move
```
`c_jump > k_ready 115`, `oops > ready 69` and the like are changes of scene, not faults (he moved by less than 0.35 m, so the probe doesn't see the cut).

## Make and check
`python fm_pack.py ball|tennis` bakes, `python fm_check.py ball|tennis` reads the finished file and checks every frame (under the ground, sliding feet, snaps, loop, arms and legs through the body, ball in the hands, racket through him), `fm_same.py` + `node fm_same.mjs ball|tennis` = the game's loader and player put every bone (and the racket) at the same place, `fm_sheet.py` draws. `fm_pack.py tennis +name` bakes only that move and leaves the others in the file byte for byte. Python = Blender's own.

The lens for `smash`: he hits 2.74 m high (the older code move: 2.32 m), so in `view('smash')` of tennis2.js the racket leaves the top of the picture on a sideways screen. Measured fit: lens z 0 instead of .55, look `lerp(.., ball, .36)` instead of .22, opening 58 upright / 48 sideways. `serve` fits as it is.
