"""Review sheets of the v176 question slabs, lit like the canyon game (warm raking sun, cool sky fill) on orange rock:
the big slab over the three answer pills (as in the game), the small slab and a Jug hold for scale.
Writes <out>-front.png (straight on) and <out>-34.png (three-quarter from low left), and <out>.png = both side by side.
blender -b <climb2-qslab.blend> --factory-startup -P qs_render.py -- <out.png> <climb2-holds.blend> [--res 1080]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, HOLDS = argv[0], argv[1]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1080
sc = bpy.context.scene
for c in list(sc.collection.children):
    c.hide_render = True
with bpy.data.libraries.load(HOLDS) as (src, dst):
    dst.meshes = [m for m in src.meshes if m in ("SM_Hold_Jug", "SM_Hold_Answer", "SM_Hold_AnswerRing")]


def B(u, v, w):
    return Vector((u, -w, v))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def place(mesh, u, v):
    o = bpy.data.objects.new(mesh + "_r", bpy.data.meshes[mesh])
    sc.collection.objects.link(o); o.location = B(u, v, 0)


SL = next(o.data.name for o in bpy.data.objects if o.name == "SM_QSlab__climb2-qslab")
SS = next(o.data.name for o in bpy.data.objects if o.name == "SM_QSlab__climb2-qslab-s")
place(SL, 0.0, 0.62)
for u in (-0.75, 0.0, 0.75):
    place("SM_Hold_Answer", u, -0.08); place("SM_Hold_AnswerRing", u, -0.08)
place(SS, -0.45, -0.95)
place("SM_Hold_Jug", 0.95, -0.95)

_me = bpy.data.meshes.new("Wall"); _me.from_pydata([(-8, 0, -8), (8, 0, -8), (8, 0, 8), (-8, 0, 8)], [], [(0, 1, 2, 3)])
wall = bpy.data.objects.new("Wall", _me); sc.collection.objects.link(wall)
wm = bpy.data.materials.new("Rock")
bs = next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = srgb("#e08a4f"); bs.inputs["Roughness"].default_value = 0.9
wall.data.materials.append(wm)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.2; sun.color = (1.0, 0.86, 0.66); sun.angle = math.radians(4)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(-58))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = srgb("#a9c8f0"); bg.inputs["Strength"].default_value = 0.7
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = RES, RES
tmp = OUT[:-4]


def shot(loc, tgt, out, ortho=None, lens=50):
    co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cd.ortho_scale = ortho
    cd.lens = lens
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


C = B(0.1, -0.12, 0)
shot(C + B(0, 0, 6), C, tmp + "-front.png", ortho=3.3)
shot(C + B(-2.6, -1.0, 3.4), C + B(0.1, 0, 0), tmp + "-34.png", lens=42)


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


def save(arr, path):
    img = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True)
    img.pixels.foreach_set(arr.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save()


save(np.concatenate([load(tmp + "-front.png"), np.ones((RES, 24, 4), np.float32), load(tmp + "-34.png")], axis=1), OUT)
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
