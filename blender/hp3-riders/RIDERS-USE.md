# The new riders of the extreme halfpipe: how the game uses them (Blender E, 22 Dec 2026, branch hp3/e)

**Since 23 Dec 2026 the files are packed.** The loader needs `setMeshoptDecoder(MeshoptDecoder)`, and right after `loadAsync` comes `await clips(g, THREE)` (from boots.js): it fills `g.animations`. Without that line the rider has no clips and stands with his arms out.

| file | what |
|---|---|
| `sports/snow/models/hp3/foxino-hp3.glb` | Foxino exactly as in `models/foxino-snowrider.glb` (Michal, 22 Dec: "use the old foxino model"): face, hair, goggles on the forehead, purple board with lightning, bindings, boots. 8,075 triangles, 2 draw calls. New are only the 42 clips and the skin weights of 468 points (boot buckles and one button that used to float) |
| `sports/snow/models/hp3/boots.js` | two small helpers: boots stay on the board in every mix; carving by steering strength |
| `rob-hp3.glb`, `bear-hp3.glb`, `hare-hp3.glb` | the rivals Rob, Bruno, Holly: see the last part |

Same frame as the old file: nose of the board = +X, toes = +Z, his height comes out at 1.3 m with the same bounding-box rule. Loader: no meshopt needed. `BoardMesh`, `Body` and the joint `Board` are there as before.
Face: as with the old file. The clips do not touch it, so your face code (`E.faceRig`) must run for him again; without it his mouth stays open. The key `Fierce` is gone.
The version with helmet, knee guards and a new board is kept under the git tag `hp3-riders-helmet`.

## The three rules
1. **`boots()` every frame.** Right after `mixer.update(dt)`, for every rider, always. Without it half a carve pulls the boots 15 cm off the board; with it 0 mm in every mix.
2. **The carve clips lean him over by themselves** (full = 55 to 60 degrees of edge, hand in the snow). The figure gets only the slope of the snow: `root.rotation.z = bank`, no longer `bank + (carve - bank) * .62`. His own lean goes to `steer`.
3. **Tricks and slams hold the whole turn.** `R.body` stays at rotation 0 while a clip `trick_*`, `slam_*`, `land_fs`, `land_bs` or `rail_*` has him. The game only sets the time.

```js
import { bootsOn, carver } from './models/hp3/boots.js';
// makeRider:  acts = every clip; once = pop land land_deep land_fs land_bs wobble look_back brake slam_* trick_* rail_* (without rail_wait)
const boots = bootsOn(sc, THREE), steer = carver(acts);
R.tick = (dt) => { steer(R.own || 0, dt, R.cur !== 'ride' && ONCE.has(R.cur)); mixer.update(dt); boots(); /* face as before */ };
// pose():     own = carve - bank   (radians against the snow, + = right)
R.own = A || st.fall ? 0 : own;  root.rotation.z = bank (softened as before)
```
`steer` lays the two carves over whatever he rides with (ride, steep, tuck, crouch ...), so `clips()` no longer plays `carve_left` / `carve_right`. Running cross-fades go on. 45 degrees of own lean = the full clip; the second argument of `carver(acts, full)` changes that.

## Riding
| clip | s | when |
|---|---|---|
| `stance_idle` | 3 loop | menu, start: he cannot wait |
| `ride` | 2 loop | the wedge: everywhere else |
| `steep` | 2 loop | the powder face, slope over about 30 degrees: weight on the back foot, nose out of the snow |
| `tuck` | 1 loop | fast and straight (gorge, before the big air) |
| `carve_right`, `carve_left` | 2 loop | toe side with the front hand in the snow, heel side laid back; only through `steer` |
| `crouch` | 2 loop | the last 6 to 8 m before a lip: he loads up |
| `pop` | .24 once | so that it ends AT the lip (start it at v * .24 metres before) |
| `pump` | 1 loop | pipe: 0 = deepest (middle of the flat bottom), .5 = longest (on the wall) |
| `air` | 1 loop | in the air without a trick (cornice) |
| `land` | .60 once | deepest at .09; ends exactly in `ride` |
| `land_deep` | .75 once | after the big ones and the big air |
| `wobble` | 1 once | he has just saved it (bump, first wrong answer of the big air) |
| `look_back` | 1.1 once | avalanche: looks over his shoulder from .24 to .70 |
| `brake` | .92 once | finish: throws the board across on the heel edge and stands sideways; then `cheer` (1.6 loop, begins where `brake` ends) |

## Slams (2 s, one flowing move, two kinds)
| clip | s | |
|---|---|---|
| `slam_air_a` / `slam_air_b` | .8 once | from the wrong answer to the ground, stretched to the time that is left. Ends exactly where the slam begins |
| `slam_a` | 2.0 once | toe edge catches, over the front, two rolls, straight onto the heel edge |
| `slam_b` | 2.0 once | heel edge catches, onto his back, backwards over the shoulder twice, onto the toe edge with both hands in the snow |

| t | a | b | for snow, sound and camera |
|---|---|---|---|
| 0 | edge catches | edge catches | first hit, big cloud |
| .17 | chest | back | second hit |
| .40 to .65 | in the air (27 cm) | in the air | thrown up |
| .65, .80 | second roll | second roll | cloud at each |
| .90 to 1.24 | heel edge bites, hand in the snow | toe edge bites, both hands | long fan of snow from the board |
| 1.46 | crouch, rides | crouch, rides | |
| 1.62 to 1.84 | shakes the snow off his head | same | a little puff at the helmet |

Speed over the ground that fits the rolls: 7 m/s until .8, down to 3.5 at 1.2, then faster again (that is almost your curve now). Take a and b in turn. The lowest point is already on the snow in every frame: no sinking, no `HULL`.

## Tricks and rails: all in the file
Every trick clip begins at the lip (where `pop` ends), ends where `land` begins, and has the same three parts:

| time in the clip | part | the game sets |
|---|---|---|
| 0 to .30 | pulls up, grabs | runs in the slowed time of the picture |
| .30 to .80 | **hang**: the question is open | `.30 + .50 * (1 - Math.exp(-t / 3))` with t = real seconds, or any slow way through it; never a still picture |
| .80 to 2.00 | explosion: the whole trick, then he looks for the landing | `.80 + 1.20 * w`, w = 0 at the answer, 1 at the landing. Power is in the clip, so w runs evenly |

`trick_method`, `trick_indy`, `trick_stalefish`, `trick_japan`, `trick_fs360`, `trick_fs540`, `trick_fs720`, `trick_fs900`, `trick_bs360`, `trick_bs540`, `trick_bs720`, `trick_bs900`, `trick_backflip`, `trick_doublecork` (1080, the biggest). fs = to the left (your spin +), bs = to the right.
540 and 900 land backwards: then `land_fs` / `land_bs` instead of `land` (he slides round in the powder, .7 s, ends in `ride`; your `B.rev` is not needed).
Big air with two questions: `trick_big`, hang .30 to .80, first cork .80 to 1.70, second hang 1.70 to 2.20, second cork 2.20 to 3.40.
A wrong answer: cross-fade to `slam_air_a` / `_b` in .12 s, from wherever he is in the hang.
Rails: `rail_wait` (2 s loop, rides straight along it and balances: the question is open), then `rail_5050`, `rail_boardslide`, `rail_lipslide`, `rail_nosepress` (1.6 s, stretched to what is left of the rail; last .2 s = straight again and loaded for the hop off).

### Which clip for which name
Say only what he really shows. Three steps, small to big:

| step | names for the screen (clip) |
|---|---|
| easy | METHOD (`trick_method`), INDY (`trick_indy`), STALEFISH (`trick_stalefish`), JAPAN (`trick_japan`), 360 (`trick_fs360`), BACKSIDE 360 (`trick_bs360`) |
| strong | BACKFLIP (`trick_backflip`), 540 (`trick_fs540`), BACKSIDE 540 (`trick_bs540`), 720 (`trick_fs720`), BACKSIDE 720 (`trick_bs720`) |
| biggest | 900 (`trick_fs900`), BACKSIDE 900 (`trick_bs900`), DOUBLE CORK 1080 (`trick_doublecork`); big air with two questions: DOUBLE CORK 1080 (`trick_big`) |
| rails | 50-50 (`rail_5050`), BOARDSLIDE (`rail_boardslide`), LIPSLIDE (`rail_lipslide`), NOSE PRESS (`rail_nosepress`) |

The old names FRONTFLIP, RODEO, DOUBLE BACKFLIP, NOSESLIDE and TAILSLIDE have no clip any more.

## The rivals
`rob-hp3.glb`, `bear-hp3.glb`, `hare-hp3.glb`: light bodies without life vests, own board, bindings, goggles, for Bruno and Holly also high boots and a neck warmer. 2,905 (Rob), 3,121 (Bruno), 3,101 (Holly) triangles with the board, 2 draw calls each. All 42 clips with the same names, times and rules, posed again for their own legs, bellies and arms. `boots()` and `carver` work the same.
Size: scale by the bounding box as for Foxino; heights Rob 1.14 (with his antenna), Bruno 1.36, Holly 1.48 (with her ears) stand well beside his 1.3 m. No face keys: skip the face code. Do not tint their materials (`material.color` stays white), each has its own colours now.
