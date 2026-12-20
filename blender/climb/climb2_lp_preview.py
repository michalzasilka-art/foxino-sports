"""Jungle Climb v173 low-poly previews (B3): EEVEE, sun + sky light, flat-shaded as the game draws them.

  blender -b --factory-startup -P climb2_lp_preview.py -- <models_dir> <out_dir>

Per zone a sheet climb2-lp-zone<k>.jpg: a 3 x 2 tile cliff seen from ~8 m (the new far camera) next to the four
variants A-D face on. Then climb2-lp-ledges.jpg (the five ledges) and climb2-lp-summit.jpg (plateau + podium).
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MD, OUT = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene


def imp(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MD, f))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            with bpy.context.temp_override(active_object=o, object=o, selected_editable_objects=[o], selected_objects=[o]):
                try:
                    bpy.ops.mesh.customdata_custom_splitnormals_clear()
                except RuntimeError:
                    pass
            for p in o.data.polygons:
                p.use_smooth = False                      # (flat: one normal a face, as the game draws it)
    return new


# light: a warm sun from the front-left above, a soft blue sky
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.36, 0.62, 0.86, 1.0)      # #9fd8ff (linear)
bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 3.2
sun.data.color = (1.0, 0.96, 0.88)
sun.data.angle = math.radians(2)
sc.collection.objects.link(sun)
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 90
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam


def aim(loc, at, lens=35, ortho=None):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens


def shot(path, rx, ry):
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load(path, H):
    im = bpy.data.images.load(path)
    w0, h0 = im.size
    im.scale(round(w0 * H / h0), H)
    a = np.array(im.pixels[:], np.float32).reshape(H, im.size[0], 4)
    bpy.data.images.remove(im)
    return a


def sheet(path, parts, H=720, G=8):
    ims = [load(p, H) for p in parts]
    W = sum(a.shape[1] for a in ims) + G * (len(ims) + 1)
    S = np.full((H + 2 * G, W, 4), 0.13, np.float32)
    S[..., 3] = 1
    x = G
    for a in ims:
        S[G:G + H, x:x + a.shape[1]] = a
        x += a.shape[1] + G
    o = bpy.data.images.new("sheet", W, H + 2 * G)
    o.pixels[:] = S.ravel()
    o.filepath_raw = path
    o.file_format = 'JPEG'
    o.save()
    bpy.data.images.remove(o)


def hide_all(keep):
    for o in bpy.data.objects:
        if o.type in ('MESH', 'EMPTY'):
            o.hide_render = o not in keep


tmp = os.path.join(OUT, "_tmp")
os.makedirs(tmp, exist_ok=True)
for k in range(1, 6):
    f = f"climb2-wall-s{k}.glb"
    if not os.path.exists(os.path.join(MD, f)):
        continue
    tiles = {o.name[-1]: o for o in imp(f) if o.type == 'MESH'}
    r = random.Random(k)
    keep = []
    cliff = []                                            # a 3 x 2 cliff of copies, variants picked like climb.js (any next to any)
    for row in range(2):
        for col in range(3):
            src = tiles[r.choice("ABCD")]
            c = src.copy()
            sc.collection.objects.link(c)
            c.location = (col * 4.0 - 6.0 + 2.0, 0, row * 4.0)
            c.rotation_mode = 'XYZ'
            c.rotation_euler = (math.radians(90), 0, 0) if src.rotation_mode == 'QUATERNION' and False else c.rotation_euler
            cliff.append(c)
    for v, src in tiles.items():                          # the four, face on, 2 x 2 with gaps
        i = "ABCD".index(v)
        src.location = (40 + (i % 2) * 4.3, 0, (1 - i // 2) * 4.3)
    hide_all(cliff)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    aim((-1.5, -8.2, 3.6), (0.0, 0.0, 4.2), lens=30)
    shot(os.path.join(tmp, f"cliff{k}.jpg"), 720, 960)
    hide_all(list(tiles.values()))
    aim((40 + 2.15, -20, 4.15), (40 + 2.15, 0, 4.15), ortho=8.9)
    shot(os.path.join(tmp, f"vars{k}.jpg"), 960, 960)
    sheet(os.path.join(OUT, f"climb2-lp-zone{k}.jpg"), [os.path.join(tmp, f"cliff{k}.jpg"), os.path.join(tmp, f"vars{k}.jpg")])
    for o in cliff + list(tiles.values()):
        bpy.data.objects.remove(o)

if os.path.exists(os.path.join(MD, "climb2-ledge.glb")):
    led = [o for o in imp("climb2-ledge.glb")]
    roots = sorted([o for o in led if o.parent is None and o.type == 'MESH'], key=lambda o: o.name)
    for i, o in enumerate(roots):
        o.location = (0, 0, i * 1.3)
    hide_all(led)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-25))
    aim((-5.5, -8.5, 6.0), (0, -0.4, 2.6), lens=32)
    shot(os.path.join(tmp, "ledges.jpg"), 1280, 960)
    aim((-1.6, -3.6, 1.6), (-0.4, -0.5, 0.0), lens=32)
    hide_all([o for o in led if o in roots[:1] or (o.parent in roots[:1])])
    shot(os.path.join(tmp, "ledge1.jpg"), 960, 960)
    sheet(os.path.join(OUT, "climb2-lp-ledges.jpg"), [os.path.join(tmp, "ledges.jpg"), os.path.join(tmp, "ledge1.jpg")])
    for o in led:
        bpy.data.objects.remove(o)

if os.path.exists(os.path.join(MD, "climb2-summit.glb")):
    sm = imp("climb2-summit.glb")
    hide_all(sm)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
    # (Blender: the GLB's -Z is our +Y, the plateau runs back into +Y; the podium 6 m back; the camera at the lip looking in)
    aim((-3.0, -6.5, 3.6), (0.0, 6.0, 0.4), lens=30)
    shot(os.path.join(tmp, "summit.jpg"), 1280, 960)
    aim((1.2, 2.0, 1.5), (0.0, 6.0, 0.55), lens=32)
    shot(os.path.join(tmp, "podium.jpg"), 960, 960)
    sheet(os.path.join(OUT, "climb2-lp-summit.jpg"), [os.path.join(tmp, "summit.jpg"), os.path.join(tmp, "podium.jpg")])
print("LP_PREVIEW done")
