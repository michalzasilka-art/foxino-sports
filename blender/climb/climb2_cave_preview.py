"""Jungle Climb caves (B3) preview: the cave tile with its mouth and the alcove in a block of v176 deep wall tiles, one
colour #f7dcc0 rock under the warm raking sun of the wall sheets, a stand-in flame (an orange glow + a warm point light at
FireLight / TorchFlame_*: the game draws its own with flamekit.js).

  blender -b --factory-startup -P climb2_cave_preview.py -- <wall_models_dir> <cave_models_dir> <out_dir> [snow]

(snow: the -snow caves in climb2-wall-w3 tiles (taken from <cave_models_dir>), climb2-cave-snow.jpg)

climb2-cave.jpg   the game camera (9 m out, Foxino's route) on the cave at the left outer column; the same on the alcove
                  at the right; the mouth close; the alcove close
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
WD, CD, OUT = argv[0], argv[1], argv[2]
SNOW = "snow" in argv[3:]
SUF = "-snow" if SNOW else ""
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "climb2_sc_preview.py"), encoding="utf-8").read()
src = src[:src.index("def cliff_copies")]                      # (the stage: sky, sun, haze, camera, aim/shot/sheet)
sys.argv = [sys.argv[0], "--", WD, OUT]
exec(compile(src, "stage", "exec"))
tmp = os.path.join(OUT, "_tmp")
os.makedirs(tmp, exist_ok=True)


def impd(d, f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(d, f))
    return [o for o in bpy.data.objects if o not in before]


wall = {o.name[-1]: o for o in impd(CD if SNOW else WD, "climb2-wall-w3.glb" if SNOW else "climb2-wall-s3.glb") if o.type == 'MESH'}
ctile = [o for o in impd(CD, f"climb2-cave-tile{SUF}.glb") if o.type == 'MESH'][0]
mouth = impd(CD, f"climb2-cave-mouth{SUF}.glb")
alc = impd(CD, f"climb2-cave-alcove{SUF}.glb")
root = lambda objs: [o for o in objs if o.parent is None or o.parent not in objs][0]
mroot, aroot = root(mouth), root(alc)
V_F = 0.75
# a block of tiles: columns x -6, -2, 2, 6; rows 0, 4, 8; the cave tile at (-6, row 1), the alcove on (6, row 1)
keep = []
VAR = "ABCDBCAD DACB"
k = 0
for row in range(3):
    for cx in (-6, -2, 2, 6):
        if cx == -6 and row == 1:
            ctile.location = (cx, 0, row * 4.0)
            keep.append(ctile)
            continue
        t = wall[VAR[k % len(VAR)].strip() or "A"].copy()
        k += 1
        sc.collection.objects.link(t)
        t.location = (cx, 0, row * 4.0)
        keep.append(t)
for o in wall.values():
    o.location = (300, 0, 0)
mroot.location = (-6, 0, 4.0 + V_F)
aroot.location = (6, 0, 4.0 + 0.9)
keep += mouth + alc
# the stand-in flames: an orange glow ball + a warm point light at each flame empty
gm = bpy.data.materials.new("Flame")
gm.use_nodes = True
gb = gm.node_tree.nodes["Principled BSDF"]
gb.inputs["Base Color"].default_value = (0, 0, 0, 1)
gb.inputs["Emission Color"].default_value = (1.0, 0.55, 0.15, 1)
gb.inputs["Emission Strength"].default_value = 3.0
bpy.context.view_layer.update()
for o in mouth + alc:
    if o.type == 'EMPTY' and (o.name.startswith("FireLight") or o.name.startswith("TorchFlame")):
        big = o.name.startswith("FireLight")
        p = o.matrix_world.translation.copy()
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.15 if big else 0.05, radius2=0.0, depth=0.42 if big else 0.14, location=p - Vector((0, 0, 0.14 if big else 0.0)))
        b = bpy.context.object
        b.data.materials.append(gm)
        L = bpy.data.objects.new("L", bpy.data.lights.new("L", 'POINT'))
        L.data.energy = 260 if big else 30
        L.data.color = (1.0, 0.62, 0.3)
        L.data.shadow_soft_size = 0.1
        L.location = p
        sc.collection.objects.link(L)
        keep.append(b)
hide_all(keep)
raking()
aim((-2.7, -9.0, 5.6), (-2.7, 0.0, 5.8), lens=24)
shot(os.path.join(tmp, "game_cave.jpg"), 720, 960)
aim((2.7, -9.0, 5.6), (2.7, 0.0, 5.8), lens=24)
shot(os.path.join(tmp, "game_alc.jpg"), 720, 960)
aim((-5.2, -4.6, 5.6), (-6.0, 0.4, 5.6), lens=30)
shot(os.path.join(tmp, "mouth.jpg"), 720, 960)
aim((7.4, -3.4, 6.0), (6.0, 0.0, 5.4), lens=35)
shot(os.path.join(tmp, "alcove.jpg"), 720, 960)
sheet(os.path.join(OUT, f"climb2-cave{SUF}.jpg"), [os.path.join(tmp, f) for f in ("game_cave.jpg", "game_alc.jpg", "mouth.jpg", "alcove.jpg")])
print("CAVE_PREVIEW done")
