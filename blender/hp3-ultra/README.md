# Halfpipe ULTRA: the mountain and the ravine (Blender F, 23 Dec 2026)

The same pieces as today, made again finer. Same node names, places, origin, size and material names; files `<name>-u.glb` beside today's. High, Medium, Low and Auto do not see them.

| | |
|---|---|
| `urock.py` | rock: today's blocks -> columns, blocks, tilted planes, chips, fine cracks with rock behind them, a few real clefts, splinters at the foot; soft joined snow, drifts, icicles |
| `upieces.py` | `blender -b --factory-startup -P upieces.py -- ../hp3 <out> crags slabs cornice close cliff towers crevasse` (runs Blender F's `../hp3-mountain/pieces.py` with the new rock) |
| `uslabs.py`, `usnow.py` | the breaking slabs; cornice, snow blades, foot of the rock teeth |
| `uheli.py` | `blender -b --factory-startup -P uheli.py -- <any> <out>` helicopter |
| `uravine.py` | `blender -b --factory-startup -P uravine.py -- <any> <out> walls1 walls2 walls3 walls4 rivers tunnel` (runs Blender D's `../hp3-ravine` with the new rock and its own ice) |
| `pack.cjs` | `node pack.cjs <out>` -> `sports/snow/models/hp3/*-u.glb`; afterwards `node ../hp3/ulist.cjs` (writes LIST in `sports/ultra.js`) |

Levels: `X` near, `X_LOD1` middle, `X_LOD2` = today's light one, `drift_<n>` (in crags-u) = the snow heap at the foot of crag number n of CRAGS in `hp3mountain.js`.

Rules that hold here: nothing stands nearer to the run than today (every block stays inside today's planes; snow, icicles and splinters are asked against the run), the ridden snow does not move.
