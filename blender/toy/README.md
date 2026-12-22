# Toy kit, the forest (Blender C, branch toy/c)

| File | What it does |
|---|---|
| toy_lib.py | colours (`RAMPS`), rounded solids with one exact normal per point, soft balls, tubes, painted creases, export |
| toy_forest.py | the plants and small pieces, `kit.json`, plus the sample ground and layout for the picture |
| toy_sets.py | the big places of parts 1 and 2 (hollow tree, stumps, fallen trunk, root drop, old tree); reads slopes from COURSE.json |
| toy_layout.py | `layout-1-forest-edge.json`, `layout-2-pine-forest.json`; every place is checked with the course's own rules |
| toy_qa.py | blender-asset-qa on every piece and every LOD, each one alone on a ground plate |
| hookup.cjs | puts the big places into mtb2.js and mtb2world.js: loads forest-sets.glb and the two layouts, takes the stand-ins out, keeps the old tree in view |
| preview/ | `view.html` + `shoot.cjs`: pictures with the game's own material (`sports/toy/toykit.js`), `sheet.html`: the sheet |

Build, check, pack (B = Blender 5.2, OUT = any folder, COURSE = the folder with mtb_course.py and COURSE.json):

    B -b --factory-startup -P toy_forest.py -- OUT
    B -b --factory-startup -P toy_sets.py -- COURSE OUT
    B -b --factory-startup -P toy_layout.py -- COURSE OUT            (add "preview" for view.html?mode=set)
    B -b --factory-startup -P toy_qa.py -- OUT/forest-kit-full.glb
    gltfpack -i OUT/forest-kit-full.glb -o forest-kit.glb -cc -kn -km -vpf

`-km` matters: without it gltfpack merges M_ToyWood and M_ToyStone into M_Toy.

Game files in `sports/snow/models/mtb2/`: `forest-kit.glb` + `forest-kit.json`, `forest-sets.glb` + `forest-sets.json`, `layout-1-*.json`, `layout-2-*.json`.

- Names: `forest_<piece>_01`, `_LOD1`, `_LOD2`; the four big trees (round, pine, birch, tall) also have `_LOD3`. Origin at the bottom centre, front = +z, 1 unit = 1 m.
- `lod_from`: metres from the camera where LOD1, LOD2 (and LOD3) begin. For the low graphics setting take one step lower.
- `fit`: trunk, crown, from, top: the room the piece needs, the same four numbers as in `PIECES` of mtb2world.js.
- `shadow`: `r`, `h` (and `rx`, `rz` for long things) as `makeShade(E).add(x, z, r, h, { rx, rz, yaw })` wants them; `r` and `h` times the piece's size.
- `forest_wall_01`: 7 trees as one shape, 15 m wide, only its front. It looks at the trail and stands from |d| 12 on; use it instead of single trees from about 34 m on.
- `forest_border_log_01`, `_02`: 2.8 m long, along x. Lay each from s to s + 2.8 x size (size 0.86 to 1.18), near end 0.075 m further in, far end 0.095 m further out, 0.10 to 0.20 m between two logs.
- `forest_flat_stones_01`, `forest_leaves_01`: on the trail, one group every 4 to 5 m.
- The layout lists are written as mtb2world.js reads them: `turn` in radians, 0 = the front looks at the trail, -1.5708 = ahead.
- Pieces ON the trail (hollow tree, stumps, trunk, root drop): origin on the middle of the trail at their s, turned by the trail's heading only. Their slope is built in, so build toy_sets.py again when COURSE.json changes there.
- Keep |d| < 6 free of trees from 8 m to 5 m before the middle of the hollow tree: its roots stand out there.
- `forest_valley_fence_01` is the kit's fence under a name of its own, because the game stretches `forest_fence_01` for its own rows. Where layout 1 is used, the game's own fence at jump q2 goes.

| Big place | s | Triangles near / middle / far | Room it leaves |
|---|---|---|---|
| forest_hollow_log_01 | 331 | 2209 / 761 / 230 | nothing nearer than 3.06 m to the middle line (3.05 asked) |
| forest_stumps_jump_01 | 406 | 693 / 252 / 69 | top 1.78 m (1.8 allowed), ends 0.14 m before the landing |
| forest_root_drop_01 | 609.9 | 570 / 179 / 72 | 0.37 m over the ground in the ridden strip (0.4 allowed) |
| forest_trunk_01 | 695.3 | 661 / 160 / 38 | top 2.0 m, the branch stump stands outside 4 m |
| forest_old_tree_01 | 460.5 | 994 / 371 / 98 | beside the trail, d -7.2 |
| forest_valley_fence_01 | 142.5 | 300 / 172 / 32 | 15 pieces of 2 m, d 5.4 |
- Colour only in the points (`COLOR_0`), no pictures, no UV map. Materials are one-sided.
- The trail piece is only for the picture. In the game the trail comes from code; take its colours from `trail()` (tyre lines at |d| 0.5).
- `trail(part='grass' | 'trail')` gives the two grounds apart: grass takes `toyMaterial(..., { ground: 1 })`, sand and border `{ ground: 2 }` (more sun patches).
- Stripes: every colour band has its own points. A colour change inside a very thin strip makes dark dots far away.
