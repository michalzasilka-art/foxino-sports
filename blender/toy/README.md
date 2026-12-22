# Toy kit, Sunny Meadow (Blender C, branch toy/c)

| File | What it does |
|---|---|
| toy_lib.py | colours (`RAMPS`), rounded solids with one exact normal per point, soft balls, tubes, painted creases, export |
| toy_meadow.py | the pieces, three LODs each, `kit.json`, plus the sample ground and layout for the preview |
| toy_qa.py | blender-asset-qa on every piece and every LOD, each one alone on a ground plate |
| preview/ | `view.html` + `shoot.cjs`: pictures with the game's own material (`sports/toy/toykit.js`), `sheet.html`: the sheet |

Build, check, pack (B = Blender 5.2, OUT = any folder):

    B -b --factory-startup -P toy_meadow.py -- OUT
    B -b --factory-startup -P toy_qa.py -- OUT/meadow-kit-full.glb
    gltfpack -i OUT/meadow-kit-full.glb -o meadow-kit.glb -cc -kn -km -vpf

`-km` matters: without it gltfpack merges M_ToyWood and M_ToyStone into M_Toy.

The game file is `sports/snow/models/mtb2/meadow-kit.glb` with `meadow-kit.json` (triangles, size, shadow, `lod_from`).

- Names: `meadow_<piece>_01`, `_LOD1`, `_LOD2`. Origin at the bottom centre, front = +z, 1 unit = 1 m.
- `lod_from`: metres from the camera where LOD1 and LOD2 begin.
- `shadow`: [half width, half depth] of the contact patch, then [half width, half depth, height] for the soft sun shadow. The game draws both on the ground.
- Colour only in the points (`COLOR_0`), no pictures, no UV map. Materials are one-sided.
- The trail piece uses COURSE.json's numbers (half width 2.30, border 0.55 x 0.24). In the game the trail comes from code; take its colours from `trail()`.
- Stripes: every colour band has its own points. A colour change inside a very thin strip makes dark dots far away.
