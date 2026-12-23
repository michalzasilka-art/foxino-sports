# Aqua Islands, second round: wave tunnel, waterfall edge, banks of the last lap, new river water

Blender B, branch `aq3/b`. Michal's map, course, ramps, hoops and buoys stay where they are. Pictures: shared notes `allgames/aqua/b/` (before, high, low, sideways, two close-ups).

## What Coder 1 needs (files)
| file | what it is |
|---|---|
| `sports/snow/aqua3.js` | `addAqua3(E, S, options)`: loads and places everything, draws the water, drops, mist, people |
| `sports/snow/models/aqua/aqua3-kit.glb` (551 KB), `aqua3.json` (20 KB) | the new pieces and their places |
| `sports/snow/models/aqua/aqua-map3.glb` (3.6 MB) | the map of today without the pier that stood where the wave is, and with three palms moved. It replaces `aqua-map2.glb`; keep `aqua-map2.glb` for the old version |
| `sports/toy/crowd/*` | Blender H's people, branch `kit/h` 5ddbd81, not in main yet. Without them everything else works, the banks are only empty |

## The three lines in `aqua.js`
1. map file: `aqua-map2.glb` -> `aqua-map3.glb`
2. right after `this.scenery(E, mapM, archM);`
   `S.a3 = await (await import('./aqua3.js')).addAqua3(E, S, { toyMaterial, low: QL.level === 'low', route, angleAt });`
   (in a try/catch: if it fails, the race goes on with the old water)
3. right after `this.camera(E, rdt);`
   `if (S.a3) S.a3.update(dt, t);`

The old look = map2 and without lines 2 and 3 (behind `?aqua=...old` as you like). `addAqua3` hides the map's own "Lagoon water" and "Waterfalls".

## Where things are (u = metres along the lap, start line 541.7)
* wave tunnel u 92 .. 129 (since 23 Dec 03:30; it stands 4 m further so that the violet buoy at u 97 is free of its foam), open at both ends, the next ramp shows through its mouth. The lip first rises on his right and only then curls over the river, about 1 m of room for the lens in every lane (`aq_wave.py` prints it as ROOM). Low rides through the second version (3.2k triangles, High 7.1k). The question and its cards are fixed on the screen, so the wave cannot hide them; the hoops are free of it from u 108 in the middle lane, from u 120 in the left one
* waterfall edge: jump 3 (lift 336.8, land 356.1), rocks, foam and mist below. All four jumps have new falls
* banks u 483 .. finish .. 603 (= u 35 of the next lap): two arches (490, 524), four strings of pennants (507, 556, 572, 594), 28 beach flags, a pennant line on both sides, 328 people (164 on Low)

## Wishes for the game (from the lead, and mine)
* no wake while he flies: the grey stripes behind the riders in the air are the wake's ribbon
* the white ring at every landing looks like porcelain: torn foam and drops instead (yours or Coder 3's kit)
* over jump 3 the camera may look down a little more (about 0.1), then one sees the rocks and the foam longer
* `S.a3.crowd.cheer(...)` on the last lap and at the finish
* a sound for the tunnel: `aqua3.json` has `"tunnel": [92, 129]`

## Measured in the game (whole races with the test bot, 1180 x 664)
| | most triangles in a frame | most draw calls |
|---|---|---|
| High | 79.5k (after the repairs of 23 Dec 78.3k) (limit 85k) | 162 |
| Low | 61.5k (limit 65k) | 148 |

Not measured: how fast the new water runs on a real phone.

## Build and check
`bash go.sh OUT` builds and packs (never pack with -cc: the snow engine's loader has no meshopt decoder). `map3.sh` makes the map, the shore and the ground.
`aq_qa.py` asset QA + looks from the river for backs, `aq_where.py` does a piece stand inside the map (`Cross u=505-597` tries every metre), `aq_poke.py` rock through moss.
Pictures: `node view/serve.cjs` then in the page `await import('/blender/aqua3/view/drive.js'); await V.wait();` and `V.strip`, `V.around`, `V.peak()`, `V.race()`, `V.reads()`, `V.lod()`. `?aqua3=0` shows the game without the new pieces.
