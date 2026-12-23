# Halfpipe ULTRA: the mountain and the ravine (Blender F, 23 Dec 2026)

The same pieces as today, made again finer. Same node names, places, origin, size and material names; files `<name>-u.glb` beside today's. High, Medium, Low and Auto do not see them.

| | |
|---|---|
| `urock.py` | rock: today's blocks -> columns, blocks, tilted planes, chips, fine cracks with rock behind them, a few real clefts, splinters at the foot; soft joined snow, drifts, icicles |
| `upieces.py` | `blender -b --factory-startup -P upieces.py -- ../hp3 <out> crags slabs cornice close cliff towers crevasse` (runs Blender F's `../hp3-mountain/pieces.py` with the new rock) |
| `uslabs.py`, `usnow.py` | the breaking slabs; cornice, snow blades, foot of the rock teeth |
| `uheli.py` | `blender -b --factory-startup -P uheli.py -- <any> <out>` helicopter |
| `uravine.py` | `blender -b --factory-startup -P uravine.py -- <any> <out> walls1 walls2 walls3 walls4 river1 river2 falls tunnel`, one at a time (1 to 5 minutes each) (runs Blender D's `../hp3-ravine` with the new rock and its own ice) |
| `loose.cjs` | `node loose.cjs <out> [names]`: takes away crumbs that float and shells inside the rock. Run it after every build |
| `turn.cjs` | `node turn.cjs <file-u.glb> <eyes.json> [names]`: turns faces that a lens of the run meets from behind (only right when its first number is under about 20 %; never for cliff-1, cornice and the rivers: the game bends the first two, and the ground covers the back of the river banks) |
| `shade.cjs` | `node shade.cjs <file-u.glb> ...`, in place, after `turn`: single faces that would be lit from the wrong side get their own normal |
| `pack.cjs` | `node pack.cjs <out>` -> `sports/snow/models/hp3/*-u.glb`; afterwards `node ../hp3/ulist.cjs` (writes LIST in `sports/ultra.js`) |

Levels: `X` near, `X_LOD1` middle, `X_LOD2` = today's light one, `drift_<n>` (in crags-u) = the snow heap at the foot of crag number n of CRAGS in `hp3mountain.js`.

Order: build, `loose`, `turn` (crags and walls), `shade`, `pack`, `ulist`, then the checks. `turn` never touches snow that looks up: a cap is an open skin, and turned round it is a hole.

The check that finds most: `FRAMES=backs.cjs` (rays through the picture of the real lens while the game plays; how many end on the back of a face, for each piece; `AT=430-470` = where, `WHERE=1` = which place). About 1 % or less is fine, today's pieces have the same. `hill-cut` in the list = bare cut of the hill seen between two rocks (none within 34 m of the way; `behind()` in uravine.py stands before it).

Checks (all with `../hp3-mountain/ingame.cjs`, in Node, no browser): `CHECK=../hp3-mountain/hollow.cjs` (does the lens look into a rock; `EYES=eyes.json` writes the places for `turn`), `CHECK=under.cjs` (does it see under a rock without a back; how near is it to the way), `FRAMES=ride.cjs` (how near do lens and riders come in every frame). For these three the pieces must not be joined: in a copy of the game change `if (W.melt) {` to `if (false) {` in hp3mountain.js and hp3ravine.js.

How the triangles are kept low
- Faces that no lens of the run can see from the front are left out (`seen()`, `light_step()`). A new camera behind the walls or high over them would see that: build again with its places in `eyes()` / `lenses()`.
- `light_step` smooths the volume first. Without that, cracks thinner than the grid leave hundreds of small shells in the rock and the middle step stays three times too heavy.
- `sports/snow/hp3ravine.js` (`strips`): the two finer steps of a wall are cut into strips of 8 m, each changes its step alone.

Rules that hold here: the ridden snow does not move; nothing new stands in the keep-out space of the course; lens and riders pass the walls no nearer than today (measured in every frame). At the foot of the crags beside the run there are low stones and snow, up to about 1 m high, that reach nearer to the run than today's bare foot did (nearest 0.97 m from its edge; today 0.82 m).
