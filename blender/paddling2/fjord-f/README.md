# The mountains of the fjord (Blender F, 23 Dec 2026)

Both sides of the water and the far peaks at both ends, instead of the sums in `pd2fjord.js`. All in game metres with the place already in: x = his left, y up, z ahead, water y 0.

| File | What |
|---|---|
| `land.py` | `fjord-land.glb`: 24 pieces of 60 m (`Land_L0..11`, `Land_R0..11`), each in three versions (near, `_LOD1`, `_LOD2`), and `Ground_L`, `Ground_R` = the heights for the game, never drawn |
| `far.py` | `fjord-far.glb` + `fjord-far.webp`: a real range, its morning light and shadows worked out once and put on three thin walls (455, 640, 860 m from the middle of the fjord) |
| `stone.py` | solid blocks of rock with soft edges and snow on their flat tops (the same stone as Blender D's narrows and the Halfpipe) |
| `run.sh` | `sh run.sh land R8 R9 join` = a few pieces for a test, `sh run.sh land` = all, through the queue; `sh run.sh far`; `sh run.sh all` = both in one turn |
| `look.cjs` | pictures in the game's light without browser: `FAR=.. WITH="ice.glb;.." node look.cjs land.glb out.png wide mix "s,d,y,at s,at d,at y,fov;.."` |
| `check.mjs` | with the game's own loader in Node: triangles along the course (High, Low, sideways, upright), the heights, every waterfall in its bed |
| `qa.py` | blender-asset-qa on every piece |

In the game: `sports/snow/pd2land.js`. It loads both files, answers `heightAt(x, z)` at once (trees and waterfalls ask it), and shows one version of each piece by distance.

**The slope** has three steps. `SHAPE` in `land.py` says where they are for each kind of place (bay, pine, rapid, narrow, ice), `along()` where which place begins. The first 7 m are gentle where stands and people are. Rock stands in groups with one lean, snow runs down between them. Every waterfall of `C.FALLS` has a bed: a trough through all steps, bare rock behind the water, a tall block on each side.

**Every block stands in the mountain.** `seat()` lets a block grow down until its whole foot is covered (its sides slant, so its foot is much wider than its top; on a steep slope the outer corner else hangs in the air, which you see only from far below). What still hangs is printed in the build. The summits are single horns with a snow line cut into every face (`snowline()`).

**Hidden faces are taken away** for lenses on the water: s from 260 m before to 110 m behind a piece, 9.5 m to both sides, up to 7 m high. A camera behind the crest or high above the slope sees holes.

**If the course or `C.FALLS` changes:** write `course.json` again (`course.cjs`), change `FALLS` in `land.py`, build again.

**The haze of the far peaks** depends on the real distance between lens and wall (`FAR.near` in `pd2land.js`, the same sum in `farlook.cjs`): a wall 455 m from the middle is only 170 m away at the end of the course, and with the haze of the middle it was a flat white triangle there.
