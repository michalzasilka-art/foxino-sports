# cr_look.py - pictures of the crew body.  blender -b --factory-startup -P cr_look.py -- <glb> <out.png> [view,view..] [px w] [px h] [hex accent] [crampons 0/1] [hex skin]
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
VIEW = {"front": (0, 4), "q": (35, 6), "side": (90, 4), "bq": (145, 8), "back": (180, 6), "sideR": (-90, 4), "low": (20, -25), "top": (180, 55),
        "face": (0, 2, .845, .42), "faceq": (38, 4, .845, .42), "facelow": (12, -20, .845, .42), "hand": (25, 5, .50, .42, .33), "boot": (40, 14, .10, .36, .06), "handb": (200, 5, .50, .42, .33)}
views = (A[2] if len(A) > 2 else "front,q,side,bq,back").split(",")
w, h = int(A[3]) if len(A) > 3 else 420, int(A[4]) if len(A) > 4 else 760
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=A[0])
for o in bpy.data.objects:
    if o.name.startswith("Crampon"):
        o.hide_render = not (len(A) > 6 and A[6] == "1")
    if o.type == "ARMATURE":
        o.hide_render = True
lin = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
if len(A) > 5 and A[5] != "-":
    m = bpy.data.materials["Accent"]
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    s = n.inputs["Base Color"]
    for l in list(s.links):
        m.node_tree.links.remove(l)
    s.default_value = (*[lin(int(A[5][i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)
if len(A) > 7 and A[7] != "-":                   # skin tone: the colour the importer multiplies the face's shading by
    x = next(n for n in bpy.data.materials["Skin"].node_tree.nodes if n.type == "MIX")
    x.inputs["B"].default_value = (*[lin(int(A[7][i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.view_settings.view_transform = "Standard"
wd = bpy.data.worlds.new("w")
sc.world = wd
bg = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (.42, .52, .62, 1)
bg.inputs[1].default_value = .95
piv = bpy.data.objects.new("piv", None)
sc.collection.objects.link(piv)
for name, e, rot in (("key", 2.3, (52, 0, 38)), ("fill", .6, (65, 0, -70))):
    l = bpy.data.lights.new(name, "SUN")
    l.energy, l.angle = e, .05
    o = bpy.data.objects.new(name, l)
    o.rotation_euler = [math.radians(x) for x in rot]
    o.parent = piv
    sc.collection.objects.link(o)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 70
cam.parent = piv
out = []
for v in views:
    az, el, cz, sz, *cx = VIEW[v] if len(VIEW[v]) > 2 else (*VIEW[v], .515, 1.12)
    f = cam.data.sensor_width / cam.data.lens
    dist = sz / f * (h / w if h > w and False else 1) * (max(w, h) / h)
    piv.rotation_euler = (0, 0, 0)
    e = math.radians(el)
    piv.location = (cx[0] if cx else 0, 0, cz)
    piv.rotation_euler = (0, 0, math.radians(az))
    cam.location = (0, -dist * math.cos(e), dist * math.sin(e))
    cam.rotation_euler = (math.pi / 2 - e, 0, 0)
    p = A[1] + "." + v + ".png"
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p)
    a = np.empty(w * h * 4, "f")
    im.pixels.foreach_get(a)
    out.append(a.reshape(h, w, 4))
    bpy.data.images.remove(im)
    os.remove(p)
a = np.concatenate(out, 1)
im = bpy.data.images.new("s", a.shape[1], a.shape[0])
im.pixels.foreach_set(a.ravel())
im.filepath_raw, im.file_format = A[1], "PNG"
im.save()
print("@@LOOK", A[1], a.shape)
