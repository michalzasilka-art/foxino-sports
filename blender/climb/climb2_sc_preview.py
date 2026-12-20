"""Jungle Climb v175 "Sunlit Canyon" previews (B3): EEVEE, smooth-shaded as the game should draw them, the brief's light
(a low warm raking sun from the side, a cool blue sky fill, peach haze behind).

  blender -b --factory-startup -P climb2_sc_preview.py -- <models_dir> <out_dir>

climb2-sc-zone<k>.jpg  a 3 x 2 tile cliff face on from ~8 m (the game camera), the same from 3/4, the four variants A-D
climb2-sc-wall.jpg     all five zones stacked (3 x 5 tiles, the zone order of the climb): front and 3/4
climb2-sc-ledges.jpg   the five ledges (on a strip of wall), and one close
climb2-sc-summit.jpg   the mesa top from the lip, and the podium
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
    return [o for o in bpy.data.objects if o not in before]


w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.42, 0.55, 0.78, 1.0)       # the cool sky fill
bg.inputs[1].default_value = 0.75
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 3.6
sun.data.color = (1.0, 0.86, 0.68)                          # warm
sun.data.angle = math.radians(3)
sc.collection.objects.link(sun)
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 16
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 90
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.clip_end = 400
sc.collection.objects.link(cam)
sc.camera = cam
# a peach haze card far behind (what the backdrop will be)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 120, 0), rotation=(math.radians(90), 0, 0))
haze = bpy.context.object
hm = bpy.data.materials.new("Haze")
hm.use_nodes = True
hb = hm.node_tree.nodes["Principled BSDF"]
hb.inputs["Base Color"].default_value = (0, 0, 0, 1)
hb.inputs["Emission Color"].default_value = (0.98, 0.72, 0.55, 1)
hb.inputs["Emission Strength"].default_value = 1.0
haze.data.materials.append(hm)
STAGE = [haze]


def aim(loc, at, lens=35, ortho=None):
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens


def raking():                                              # low, from the side (the left), a little from the front
    sun.rotation_euler = (math.radians(68), 0, math.radians(-62))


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
            o.hide_render = o not in keep and o not in STAGE


def cliff_copies(tiles, cols, rows_keys, seed, x0=-6.0):
    r = random.Random(seed)
    out = []
    for row, tl in enumerate(rows_keys):
        for col in range(cols):
            c = tiles[tl][r.choice("ABCD")].copy()
            sc.collection.objects.link(c)
            c.location = (x0 + 2.0 + col * 4.0, 0, row * 4.0)
            out.append(c)
    return out


tmp = os.path.join(OUT, "_tmp")
os.makedirs(tmp, exist_ok=True)
ZT = {}
for k in range(1, 6):
    f = f"climb2-wall-s{k}.glb"
    if os.path.exists(os.path.join(MD, f)):
        ZT[k] = {o.name[-1]: o for o in imp(f) if o.type == 'MESH'}
        for o in ZT[k].values():
            o.location = (300, 0, 0)
only = [int(a[5:]) for a in argv[2:] if a.startswith("zone=")]
for k, tiles in ZT.items():
    if only and k not in only:
        continue
    cliff = cliff_copies({k: tiles}, 3, [k, k, k], k)
    hide_all(cliff)
    raking()
    aim((0.0, -9.0, 4.5), (0.0, 0.0, 6.0), lens=24)
    shot(os.path.join(tmp, f"front{k}.jpg"), 720, 960)
    aim((-7.5, -6.0, 4.5), (0.0, 0.0, 6.0), lens=28)
    shot(os.path.join(tmp, f"q34{k}.jpg"), 720, 960)
    for v, src in tiles.items():
        i = "ABCD".index(v)
        src.location = (40 + (i % 2) * 4.3, 0, (1 - i // 2) * 4.3)
    hide_all(list(tiles.values()))
    aim((40 + 2.15, -20, 4.15), (40 + 2.15, 0, 4.15), ortho=8.9)
    shot(os.path.join(tmp, f"vars{k}.jpg"), 960, 960)
    sheet(os.path.join(OUT, f"climb2-sc-zone{k}.jpg"), [os.path.join(tmp, f"front{k}.jpg"), os.path.join(tmp, f"q34{k}.jpg"), os.path.join(tmp, f"vars{k}.jpg")])
    for o in cliff:
        bpy.data.objects.remove(o)
    for o in tiles.values():
        o.location = (300, 0, 0)

if len(ZT) == 5 and not only:
    allc = cliff_copies(ZT, 3, [1, 2, 3, 4, 5], 9)
    hide_all(allc)
    raking()
    aim((0.0, -24.0, 10.0), (0.0, 0.0, 10.0), lens=35)
    shot(os.path.join(tmp, "allf.jpg"), 720, 1280)
    aim((-17.0, -17.0, 10.0), (0.0, 0.0, 10.0), lens=35)
    shot(os.path.join(tmp, "all34.jpg"), 720, 1280)
    sheet(os.path.join(OUT, "climb2-sc-wall.jpg"), [os.path.join(tmp, "allf.jpg"), os.path.join(tmp, "all34.jpg")], H=1100)
    for o in allc:
        bpy.data.objects.remove(o)

if os.path.exists(os.path.join(MD, "climb2-ledge.glb")) and (not only or 9 in only):
    led = imp("climb2-ledge.glb")
    roots = sorted([o for o in led if o.parent is None and o.type == 'MESH'], key=lambda o: o.name)
    back = []
    for i, o in enumerate(roots):                          # each ledge on a strip of its zone's wall
        o.location = (0, 0, 1.0 + i * 2.0)
        if i + 1 in ZT:
            for cx in (-2.0, 2.0):
                c = ZT[i + 1]["A" if cx < 0 else "B"].copy()
                sc.collection.objects.link(c)
                c.location = (cx, 0, i * 2.0 - 3.0)
                c.scale = (1, 1, 1)
                back.append(c)
    hide_all(led + back)
    raking()
    aim((-6.0, -9.0, 6.5), (0, -0.4, 5.0), lens=32)
    shot(os.path.join(tmp, "ledges.jpg"), 1280, 960)
    aim((-1.8, -3.6, 2.6), (-0.4, -0.5, 1.0), lens=32)
    shot(os.path.join(tmp, "ledge1.jpg"), 960, 960)
    sheet(os.path.join(OUT, "climb2-sc-ledges.jpg"), [os.path.join(tmp, "ledges.jpg"), os.path.join(tmp, "ledge1.jpg")])
    for o in led + back:
        bpy.data.objects.remove(o)

if os.path.exists(os.path.join(MD, "climb2-summit.glb")) and (not only or 9 in only):
    sm = imp("climb2-summit.glb")
    hide_all(sm)
    raking()
    aim((-3.0, -6.5, 3.6), (0.0, 6.0, 0.4), lens=30)
    shot(os.path.join(tmp, "summit.jpg"), 1280, 960)
    aim((-9.0, -4.0, 6.0), (0.0, 5.0, 0.0), lens=30)
    shot(os.path.join(tmp, "summit34.jpg"), 1280, 960)
    aim((1.2, 2.0, 1.5), (0.0, 6.0, 0.55), lens=32)
    shot(os.path.join(tmp, "podium.jpg"), 960, 960)
    sheet(os.path.join(OUT, "climb2-sc-summit.jpg"), [os.path.join(tmp, "summit.jpg"), os.path.join(tmp, "summit34.jpg"), os.path.join(tmp, "podium.jpg")])
print("SC_PREVIEW done")
