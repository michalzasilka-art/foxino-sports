# The walls of the new Summit Club: how to build one that fits

Blender F: world 1 (nature hill, finished) and world 4 (frozen, ice axes). Blender G: world 2 (desert, ruins) and world 3 (dark, snowy, cave with fire).
Branch `cl5/f`, folder `night/cl5f`. Start your branch from it: everything below is in `blender/climb5-wall/` and `sports/snow/climbwall.js`.
Pictures of world 1 in the game: shared notes `allgames/climb/f/w1-*.jpg`.

## 1. Size and axes
- **One world = one wall, 17.5 m high.** Build it from y = 0 to 17.5; the game module lifts it to its place (world 2 stands at 17.5 m, world 3 at 35 m, world 4 at 52.5 m).
- In the build: **X** = right on the screen, **y** = up, **d** = out of the wall toward us. `d = 0` is the plane the holds sit on. (Game: x = -X, z = -d. `dress.game()` turns it round when the file is written.)
- Width: rock to about X = ±8 to ±9, then the wall ENDS: a big tower on each side and sky behind it. The upright phone sees X -0.9 to +4.0, the sideways phone about ±8.
- The mesh is cut into parts of about 3.5 x 3.5 m (`dress.parts`), so the game leaves out what is not in the picture.

## 2. Routes, holds, questions
- Four routes: **X = 1.7 (he)**, -1.7 (his neighbour), 4.65, -4.65.
- One row = 17.5 / 48 = 0.3646 m. A hand hold every 2nd row (0.73 m), left and right in turns, 0.2 to 0.4 m beside the middle of the route. Holds are the game's: never model any.
- **On a route the rock stays between 3 cm in front of the plane and 15 cm behind it.** The feet stand on your rock (the game reads its depth in 5 cm cells), so this is a hard rule. Steps on a route: at most 18 cm deep.
- His questions (three answers side by side at X = 0.7, 1.7, 2.7 and the slab over them, up to 1.65 m higher) need a calm, flat field. Heights of the answers from the bottom of the world:
  | world | always | after a fall also |
  |---|---|---|
  | 1 | 5.10 · 9.48 · 13.85 | |
  | 2 | 5.10 · 9.48 · 13.85 | 2.19 · 7.29 · 13.13 |
  | 3 | 3.65 · 13.13 · 15.31 | 2.19 |
  | 4 | 5.10 · 9.48 · 13.85 | 2.19 · 8.02 |
- **All of this is in `rules.py`**: `R = Rules(2, ledges=[(10.9, 11.3)], hollows=[(6.8, 7.8)])`, then `R.apply(W)` trims the rock, `R.no_cushion(x, y, d)` keeps sand/snow away, `R.free(x, y)` says if something may hang there, `R.check(W)` prints the result.
- **Nothing hangs in front of the slab.** It grows to 1.9 m each side and we look from the left.
- **A leap** (moment a): a hollow on his route, 1 m high, 0.7 m deep, smooth inside, a clear roof over it. The rows without holds go into `WALLS[world].leaps` in climbwall.js as `[route, last row, next row]` (route 0 = he; four rows is the longest). World 1: `[0, 18, 22]`.

## 3. Seams between worlds
- The top metre of a world is **the great ledge**: top face at y = 17.5, 1.0 to 1.3 m deep between the routes, only 16 cm where a route passes. World 1 has it, so world 2 starts on its grass: your rock begins at y = 0 at d about -0.05, let it run down to y = -0.6 so that no gap shows.
- Your own ledge at y = 17.5 carries your colour (sand; snow). The next world stands on it.
- What stands more than 1 m out right over a seam hides the ledge: between the routes the bottom 0.5 m stays behind d = 0.9.

## 4. How the lens looks at it
- 7.5 to 9 m in front, about 2 m to the LEFT of him (X -0.5 to +0.5), a little above or below, field of view 58. So on everything right of X 0 we see the LEFT-hand side, on everything left of it the right-hand side, and undersides when a question is high.
- Sun from the upper left: X -0.66, y 0.62, d 0.50. Undersides and right-hand sides are in shade: that is where depth comes from.
- Forms that read: slabs 2 to 3 m wide and 2 to 4 m high, each with its own small lean (`tx`, `ty` 0.02 to 0.1), dark chimneys 0.5 m wide and 1 to 2 m deep between them, one overhang, one ledge, one corner. On the calm faces thin shells of 5 to 9 cm (`F(...)`) with aslant edges.
- Forms that fail: many small stones, melted round lumps, steps at the same height across the whole wall, any hole that looks like a nostril.

## 5. Materials (names decide what the game does)
| name | what | |
|---|---|---|
| `M_ToyStone` | the rock | colour in the points, alpha = how open the place is (`shade`) |
| `M_ToyGrass` | the cushion on the steps: grass, SAND, SNOW | the same; own colours in the palette |
| `M_ToyIce` | ice, icicles | like stone, with a cold shine at its edges; world 4, and yours if world 3 has icicles (`ice.py`: `Falls`, `icicle`) |
| `M_ToyLeaf` | plants, ivy, cloth, ropes | drawn from both sides |
| `M_ToyFar` / `M_ToyGlow` | valley / embers, lamps | without light, the colour as it is |
- **One rock colour for each world.** Make your palette like `dress.NATURE` and hand it to `rock_mesh(..., pal=)` and `cushion_mesh(..., pal=)`. The violet in the corners comes from the light, not from your colours: keep `shade` close to #5f5f96.
- Light of each world: `WALLS[2]`, `WALLS[3]` in climbwall.js (sun, sky, deep = corners, bounce = from below). Mine there are guesses: they are yours.
- Fire: `WALLS[3].fire = [X, y, d, reach, colour]` lights the rock round it and flickers. **The game draws its own flames at X 0, y 6.73, d 0.42**: put the cave there, its floor at y 6.55, between the two middle routes (opening about 2.2 m wide and 2.6 m high, front edge at most 1.0 m out; routes ±1.7 stay clear).

## 6. Budget
24,000 rock triangles, 4,000 cushion, 5,000 plants for the whole world. Measured in the picture: upright 14,000 to 27,000, sideways up to 28,500; the whole picture without the old bricks 32,000 to 53,000. File under 350 KB.

## 7. Building and looking
```
sh run.sh wall2 24000 5      builds world2.py (about 100 s) and packs it to sports/snow/models/climb5/
sh qa.sh wall-2              the asset check, one line for each fault
node serve.cjs 5397          the real game with the walls in it (I use 5396; run it in the background)
```
- run.sh takes the token for heavy jobs first and gives it back at the end: `ROLE=BG sh run.sh wall2 24000 5` for Blender G.
- Copy `world1.py` to `world2.py`: blocks, `W.soften`, `R.apply(W)`, cushion, plants, `parts("W2", ...)`, `write_glb(".../wall-2.glb")`. Test coarse first: `sh run.sh wall2 9000 8` takes 30 s.
- Page: `http://127.0.0.1:5397/sports/snow/index.html?sport=climb&seed=7&q=high&bot=1&botms=2500&pat=rrrrrr&wall=12` (`wall=12`: worlds 1 and 2 in, the others as today; `wall=0`: today's game).
- In the console: `play()`, `await till(() => CL.S.me.bodyH > 22, 25000, 5)` runs the game five times as fast to 22 m and stops it there; `VIEW = [X, y, d, X, y, d]` moves the camera (from, to), `VIEW = null` gives it back; `await putWall()` loads your new file without a new start; `tris()` counts.
- `sports/snow/climb.js` stays as it is on disk; Coder 4 puts the wall in for good (part 8).

## 8. For Coder 4
- Build step: `const W = await addWalls(E, S, { low: LOW, THREE })` after `buildSummitWorld`; it hides the old bricks itself. `W.tick()` once a frame. `W.depth(x, h)` fills the feet's grid `IZ` (see `putWall` in serve.cjs), then `_spot.clear()`.
- **The seat of the slab, the answers and the holds**: `wz(u, h)` still reads the old bricks, so the answers sink into the new rock. First line of `wz`: `if (W) { const d = W.depth(u, h); if (d != null) return d; }` (serve.cjs does it in memory). Load the walls BEFORE the holds are placed, then the holds sit right as well.
- The old summit (`SM_Climb2_Summit`) comes forward near the top and its lip hangs 20 cm in front of world 4: hide it when Blender H's summit is in.
- **Not from the walls, but there today:** on some loads (2 of 5 here, one with the old wall) no climber gets ice axes, `C.axeL` is missing. `giveTools` runs before `KIT.icetool` is there. Climbers then use holds on the ice.
- Holds: skip a row when `W.bare(C, r)` is true (the leaps). The climber still needs his leap clip there.
- `prof(h)` could lean the routes for true overhangs; the walls are straight today because the game is.

## 9. Worlds 2 and 3 (Blender G, branch cl5/g)
- Files: `world2.py` (desert), `world3.py` (dark and snowy), `forms.py` (columns, arches, rings of stone, dressed stone, layers, stone seams, dark holes, checks), `g.sh` (build + pack, full and light version, takes the token BG), `qag.sh` (asset check). Models: `wall-2.glb`, `wall-3.glb` (High), `wall-2-low.glb`, `wall-3-low.glb` (weak phones; `low: true` in addWalls takes them by itself).
- **World 2**: a stair out of the grass of world 1 to a dark door · an old house front cut into the rock: walled-up arch with a stone hood, columns (two whole, two broken) before a dark hall, cornice · **the leap**: the window at 11.2 to 12.2 m, rows 30 to 34 · turquoise cloth and pots, cactus, dry grass, sand.
- **World 3**: slate plates · **the cave with the fire** at X 0, floor 6.5 m, stones, wood and a lamp are in the model, the flames are the game's (X 0, y 6.73, d 0.42) · **the leap**: the crevasse at 9.7 to 10.7 m, rows 26 to 30 · snow on every step, icicles, small firs.
- **For Coder 4**, new in climbwall.js: `W.hold(route, row)` gives the colour of a hold where a world asks for its own (world 2: his holds are turquoise, orange on sandstone is hard to see), else null: in the hold loop `(W.hold(C.lane, r)) || SC_INK[C.lane]` (serve.cjs does it in memory). `dust`: sand and snow that trickle into the gap (one draw call each, no work for the processor). The campfire is a small PointLight on High (0 when he is far, so no material is made anew); on Low only the rock glows. All of it runs in `W.tick()`.
- In my test runs the old cave was gone (hideOld) and the old flames burnt in the new cave.
- `answers(W, R)` in forms.py, right after `R.apply(W)`: at the rows where a question comes after a fall the rock at the ends of the three answers stays within 3.5 cm too. The rule in rules.py allows 20 cm there, and then the outer answers lose half a word (seen in the game with seed 5: `&seed=5`; with seed 7 those rows do not come).
- Builds of worlds 2 and 3: `sh g.sh "wall3 wall2" 24000 5.5` builds and packs both in ONE turn of the queue. The light versions come from `lite.cjs` (Blender D), not from here.
- Cracks where the sky shone through: `clean()` in forms.py took out every rock face that leaned away from its normals. Now only faces that look right against them go; the rest stay and get normals of their own. The rock of each world must be ONE closed piece, and no ray from the game's lens (height -3 to 16, X -5.4 to 5.6) may pass through it (`cracks.py` tests it).
- Rock thinner than two grid steps (11 cm) gets a torn edge: beside the cave of world 3 it was 2 to 6 cm.
- `floor()` looks DOWN from the height it is given: a start inside the rock plants the fir in the rock. Check that a plant is seen from the front.

## 10. The light walls (Blender D, branch cl5/d)
- After EVERY new build of a full wall: `node blender/climb5-wall/lite.cjs wall-1 foot-1 wall-2 wall-3 wall-4` (or only the ones that are new; three seconds each, no Blender). It makes `<name>-low.glb` out of the finished file, 40 % of the triangles, and prints how far the light rock stands from the full one. The borders of every part stay exactly where they are, so a light part closes tight beside a full one.
- Low uses the light walls everywhere. High uses them for every part more than 11 m from the lens (`FARM` in climbwall.js; `&wfar=999` in the address shows the full parts everywhere, for comparing).
- `unseen()` in climb5world.js: when all four corners of the picture end on rock (X -6.8 to 6.8, from the ground to 69.2 m), sky, old mountains and valley are not drawn. So **the rock must stay closed there**; behind it hangs a dark sheet (`WallBack`) for cracks of a few pixels (since 34a5398 there are none left, full or light).
- Most triangles in one picture, 860 x 400, 23 December: High 65,100 (start), Low 45,800 (between worlds 2 and 3), with walls 2 and 3 of cl5/g 34a5398 and the set of cl5/h ac74d3e.
