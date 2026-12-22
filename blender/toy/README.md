# Toy kit, the forest (Blender C, branch toy/c)

| File | What it does |
|---|---|
| toy_lib.py | colours (`RAMPS`), rounded solids with one exact normal per point, soft balls, tubes, painted creases, export |
| toy_forest.py | the pieces, three LODs each, `kit.json`, plus the sample ground and layout for the preview |
| toy_qa.py | blender-asset-qa on every piece and every LOD, each one alone on a ground plate |
| preview/ | `view.html` + `shoot.cjs`: pictures with the game's own material (`sports/toy/toykit.js`), `sheet.html`: the sheet |

Build, check, pack (B = Blender 5.2, OUT = any folder):

    B -b --factory-startup -P toy_forest.py -- OUT
    B -b --factory-startup -P toy_qa.py -- OUT/forest-kit-full.glb
    gltfpack -i OUT/forest-kit-full.glb -o forest-kit.glb -cc -kn -km -vpf

`-km` matters: without it gltfpack merges M_ToyWood and M_ToyStone into M_Toy.

The game file is `sports/snow/models/mtb2/forest-kit.glb` with `forest-kit.json` (triangles, size, shadow, `lod_from`).

- Names: `forest_<piece>_01`, `_LOD1`, `_LOD2`. Origin at the bottom centre, front = +z, 1 unit = 1 m.
- `lod_from`: metres from the camera where LOD1 and LOD2 begin.
- `shadow`: `r`, `h` (and `rx`, `rz` for long things) as Coder 3's `makeShade(E).add(x, z, r, h, { rx, rz, yaw })` wants them; `r` and `h` times the piece's size.
- Colour only in the points (`COLOR_0`), no pictures, no UV map. Materials are one-sided.
- The trail piece uses COURSE.json's numbers (half width 2.30, border 0.55 x 0.24). In the game the trail comes from code; take its colours from `trail()`.
- `trail(part='grass' | 'trail')` gives the two grounds apart: grass takes `toyMaterial(..., { ground: 1 })`, sand and border `{ ground: 2 }` (more sun patches).
- Stripes: every colour band has its own points. A colour change inside a very thin strip makes dark dots far away.
