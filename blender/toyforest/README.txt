Toy Trail set pieces in the green forest (Blender B, branch toy/b). COURSE.json version 3 (Coder 2). No animals anywhere, no text, no flags.

What comes out (sports/snow/models/mtb2):
  sets-kit.glb       every piece once: piece, piece_LOD1, piece_LOD2 (packed: gltfpack -cc -kn -km -vpf). Origin bottom centre, front +z, metres
  sets-kit.json      triangles, size, shadow (r, h, rx, rz for makeShade), lod_from, plate (where the code writes START and FINISH)
  far-hills.glb      one ring of hills, drawn like the sky: NEVER pack it (the order of its triangles is the order they are painted in)
  layout-start.json, layout-finish.json      where the pieces stand (s, d; layouts.py says how to read "turn")

Pieces: Ring_big_1/_2 (origin = middle of the hoop, hole 4.2 m, stripe M_ToyGlow) · podium (Coder 3's numbers, below) · bunting · log_stand with log_stand_fans_a or _b on it (same origin)
  start_gate + StartPlate (stands at s 3 on the steep start, trunks 1.34 m longer) · finish_gate (a huge wooden bike, 13.8 m wide) + FinishPlate · big_ramp (origin = its middle, s = foot + 8; empty bird houses beside it)
  firewood · chop_block · bench · lantern · bike_rack.      The forester's hut is Blender C's forest_hut_01 (forest-kit.glb).
Materials: M_ToyWood, M_ToyCloth (the two plates), M_ToyGlow. Colours are vertex colours.

Build (each a few seconds, no pictures; blender = 5.2, -b --factory-startup --threads 4):
  blender -P forest_sets.py -- --lib <folder with toy_lib.py> --out <kit> [--only big_ramp,podium]      -> sets-kit-full.glb, kit.json (= sets-kit.json)
  blender -P far_hills.py   -- <see its head>                                                            -> far-hills.glb
  blender -P sets_qa.py     -- <kit>/sets-kit-full.glb <COURSE.json> [part of a name]                    -> every line must say PASS
     (blender-asset-qa, open backs seen from 80 sides, and the course's measures: ridden top 3 cm, free width of the gates, hole of the rings, tops of the podium)
  python  layouts.py <folder of mtb_course.py> <kit>/kit.json <kit>                                      -> the layouts, "in the way: 0"
Pictures in the game's toy material (take the heavy token first): node preview/shoot.cjs <kit> <sports/toy> <out> name=query@WxHxDPR ...   (queries: head of preview/sets.html)
  scene=start|finish needs forest-kit.glb in <kit>. The preview must have a sun light: without one the material takes a fixed sun from behind and every front looks dark.

Podium: tops 1.30 / 0.92 / 0.62 m at x 0 / -1.95 / +1.95, radius 0.98 / 0.88 / 0.88, level tops, fronts free for the name plates,
  the 4th rider stands on the grass at game x 3.35, z 0.75 (kept free), the gold acorn lies at x -3.35.

rough_forest.py = the ROUGH shapes to choose from of 22 Dec 2026 (ramp A Acorn Store / B Bird House Street, finish gate A High Five / B Giant Bike). Built from there: ramp B and gate B.
  Needs toy_lib.py and toy_forest.py (Blender C) in one folder and ../toybeach/far_worlds.py: blender ../mtb-foxface/foxino-ride-face.blend -P rough_forest.py -- --lib <folder> --out <folder> [--only ramp1,gate2] [--dry]
