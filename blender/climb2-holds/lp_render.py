"""Review sheet of the v173 low-poly climb2-holds, LIT like the game (sun + soft sky light + real shadows, no outlines):
the six holds, the answer pill with its ring and the seven break pieces flying apart on a warm rock wall, plus a strip of
every hold seen from 8 m (the new far camera). With --old <toon sheet.png> it also writes <out>-vs-toon.png side by side.
blender -b <climb2-holds.blend> --factory-startup -P lp_render.py -- <out.png> [--old <png>] [--res 1080]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
OLD = argv[argv.index("--old") + 1] if "--old" in argv else None
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1080
sc = bpy.context.scene
for c in list(sc.collection.children):
    c.hide_render = True


def B(u, v, w):
    return Vector((u, -w, v))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def place(name, u, v, rot=None, scale=1.0):
    o = bpy.data.objects.new(name + "_r", bpy.data.objects[name].data)
    sc.collection.objects.link(o)
    o.location = B(u, v, 0); o.scale = (scale,) * 3
    if rot:
        o.rotation_euler = rot
    return o


def look(lay, cam_loc, tgt, lens, res, out):
    for o in [o for o in sc.collection.objects if o.name.endswith("_r")]:
        bpy.data.objects.remove(o)
    for args in lay:
        place(*args)
    cam = sc.camera
    cam.location = cam_loc
    cam.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


# warm rock wall, sun with shadows, sky fill (#9fd8ff), no outlines
_me = bpy.data.meshes.new("Wall"); _me.from_pydata([(-6, 0, -6), (6, 0, -6), (6, 0, 6), (-6, 0, 6)], [], [(0, 1, 2, 3)])
wall = bpy.data.objects.new("Wall", _me); sc.collection.objects.link(wall)
wm = bpy.data.materials.new("Rock")
bs = next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = srgb("#8d7a66"); bs.inputs["Roughness"].default_value = 0.9
wall.data.materials.append(wm)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.6; sun.color = (1.0, 0.96, 0.88); sun.angle = math.radians(2)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(42), 0, math.radians(-30))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = srgb("#9fd8ff"); bg.inputs["Strength"].default_value = 0.8
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"

tmp = OUT[:-4]
lay = [("SM_Hold_Jug", -0.42, 0.42), ("SM_Hold_Edge", 0.0, 0.42), ("SM_Hold_Sloper", 0.42, 0.42),
       ("SM_Hold_Pinch", -0.42, 0.05), ("SM_Hold_Bar", 0.0, 0.05), ("SM_Hold_Crimp", 0.42, 0.05),
       ("SM_Hold_Answer", -0.27, -0.38), ("SM_Hold_AnswerRing", -0.27, -0.38)]
for k in range(7):
    o = bpy.data.objects.get("SM_HoldBreak_%d" % k)
    if not o:
        continue
    c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
    d = Vector((c.x, c.z)); d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
    lay.append(("SM_HoldBreak_%d" % k, 0.33 + d.x * 0.07, -0.42 + d.y * 0.07,
                Euler((0.25 * ((k * 37) % 5 - 2), 0.3 * ((k * 53) % 5 - 2), 0.2 * ((k * 17) % 5 - 2)))))
look(lay, (-0.35, -1.75, -0.15), (0.0, 0.0, 0.02), 50, (RES, RES), tmp + "-set.png")
# far strip: every hold from 8 m; 96 mm on the 36 mm sensor = 3 m of wall across the frame (a phone-width view)
lay2 = [("SM_Hold_Jug", -1.2, 0), ("SM_Hold_Edge", -0.75, 0), ("SM_Hold_Sloper", -0.28, 0), ("SM_Hold_Pinch", 0.12, 0),
        ("SM_Hold_Bar", 0.55, 0), ("SM_Hold_Crimp", 1.0, 0), ("SM_Hold_Answer", 0.0, -0.32), ("SM_Hold_AnswerRing", 0.0, -0.32)]
look(lay2, (0.0, -8.0, -1.2), (0, 0, -0.12), 96, (RES, RES * 3 // 10), tmp + "-far.png")


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


def save(arr, path):
    img = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True)
    img.pixels.foreach_set(arr.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save()


sheet = np.concatenate([load(tmp + "-far.png"), load(tmp + "-set.png")], axis=0)   # bottom rows first
save(sheet, OUT)
if OLD:
    old = load(OLD)
    h = max(old.shape[0], sheet.shape[0])
    pad = lambda a: np.concatenate([np.ones((h - a.shape[0], a.shape[1], 4), np.float32), a], axis=0)
    gap = np.ones((h, 24, 4), np.float32)
    save(np.concatenate([pad(old), gap, pad(sheet)], axis=1), tmp + "-vs-toon.png")
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
