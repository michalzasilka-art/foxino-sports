"""Colour review sheet of climb2-holds (EEVEE, vertex colours): the six holds and the answer hold on a rock-grey wall,
the seven break pieces flying apart, and a phone-size strip (each hold at about 40 px).
blender -b <climb2-holds.blend> --factory-startup -P hd_render.py -- <out.png> [--res 1080]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1080
sc = bpy.context.scene
for c in list(sc.collection.children):                     # the build's collections stay, only placed copies render
    c.hide_render = True


def B(u, v, w):
    return Vector((u, -w, v))


def place(name, u, v, rot=None, scale=1.0):
    src = bpy.data.objects[name]
    o = bpy.data.objects.new(name + "_r", src.data)
    sc.collection.objects.link(o)
    o.location = B(u, v, 0)
    o.scale = (scale,) * 3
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


# wall, light, camera
_me = bpy.data.meshes.new("Wall"); _me.from_pydata([(-3, 0, -3), (3, 0, -3), (3, 0, 3), (-3, 0, 3)], [], [(0, 1, 2, 3)])
wall = bpy.data.objects.new("Wall", _me); sc.collection.objects.link(wall)
wm = bpy.data.materials.new("Rock")
bs = next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = (0.16, 0.17, 0.15, 1); bs.inputs["Roughness"].default_value = 0.9
wall.data.materials.append(wm)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.2; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(8)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-35))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.55, 0.68, 0.80, 1); bg.inputs["Strength"].default_value = 0.9
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = False

tmp = OUT[:-4]
# 1) the set, close up, 3/4 from below-left like the game camera
lay = [("SM_Hold_Jug", -0.42, 0.42), ("SM_Hold_Edge", 0.0, 0.42), ("SM_Hold_Sloper", 0.42, 0.42),
       ("SM_Hold_Pinch", -0.42, 0.05), ("SM_Hold_Bar", 0.0, 0.05), ("SM_Hold_Crimp", 0.42, 0.05),
       ("SM_Hold_Answer", -0.30, -0.38)]
# break pieces: spread out from their own centres, tumbling
for k in range(7):
    o = bpy.data.objects.get("SM_HoldBreak_%d" % k)
    if not o:
        continue
    c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
    d = Vector((c.x, c.z))
    d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
    lay.append(("SM_HoldBreak_%d" % k, 0.30 + d.x * 0.07, -0.42 + d.y * 0.07 - 0.02 * k % 3 * 0.02,
                Euler((0.25 * ((k * 37) % 5 - 2), 0.3 * ((k * 53) % 5 - 2), 0.2 * ((k * 17) % 5 - 2)))))
look(lay, (-0.35, -1.75, -0.15), (0.0, 0.0, 0.02), 50, (RES, RES), tmp + "-set.png")
# 2) phone strip: the same holds at their real size from 4.5 m (about 40 px each on a 1080 px wide image)
lay2 = [("SM_Hold_Jug", -1.25, 0), ("SM_Hold_Edge", -0.75, 0), ("SM_Hold_Sloper", -0.25, 0), ("SM_Hold_Pinch", 0.25, 0),
        ("SM_Hold_Bar", 0.75, 0), ("SM_Hold_Crimp", 1.25, 0)]
look(lay2, (0.0, -4.5, -0.6), (0, 0, 0), 32, (RES, RES // 5), tmp + "-phone.png")


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


a, b = load(tmp + "-set.png"), load(tmp + "-phone.png")
sheet = np.concatenate([b, a], axis=0)                  # (bottom rows first: the phone strip goes under the set)
img = bpy.data.images.new("sheet", RES, sheet.shape[0], alpha=True)
img.pixels.foreach_set(sheet.ravel()); img.filepath_raw = OUT; img.file_format = "PNG"; img.save()
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
