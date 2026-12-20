"""Previews for the climb props (B3): imports the exported GLBs (so the check is on what ships) and renders
  props-sheet.jpg    every prop on its own, 3/4 view from the climber's side
  props-scenes.jpg   the props in place on the real wall tiles: grey wall, ice wall, camp ledge, summit ridge

  blender -b --factory-startup -P climb_props_preview.py -- <models_dir> <out_dir>
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MODELS, OUT = argv[0].rstrip("/\\"), argv[1].rstrip("/\\")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene


def load(fname):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{MODELS}/{fname}")
    return [o for o in bpy.data.objects if o not in before]


props = []
for f in ("climb-holds.glb", "climb-ledge.glb", "climb-props.glb", "climb-summit.glb"):
    props += load(f)
walls = []
for f in ("climb-wall-s2.glb", "climb-wall-s4.glb"):
    walls += load(f)
tops = [o for o in props if o.parent is None and o.type in ("MESH", "ARMATURE") and not o.name.startswith("Icosphere")]
for o in props + walls:
    o.hide_render = True

sc.render.engine = 'BLENDER_EEVEE'
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 88
sc.view_settings.view_transform = 'AgX'
world = bpy.data.worlds.new("W")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.70, 0.78, 0.88, 1.0)
bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sc.collection.objects.link(sun)
sun.data.energy = 3.0
sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(-35))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam


def tree(o):
    return [o] + [c for ch in o.children for c in tree(ch)]


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def aim(loc, tgt):
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def render(path, w, h):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a


def sheet(imgs, cols, path):
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    sh = np.ones((rows * h + (rows - 1) * 6, cols * w + (cols - 1) * 6, 4), np.float32) * np.array([0.12, 0.12, 0.13, 1], np.float32)
    for i, a in enumerate(imgs):
        r, c = divmod(i, cols)
        y0 = (rows - 1 - r) * (h + 6)
        sh[y0:y0 + h, c * (w + 6):c * (w + 6) + w] = a
    img = bpy.data.images.new("sheet", sh.shape[1], sh.shape[0], alpha=True)
    img.pixels = sh.ravel()
    img.filepath_raw = path
    img.file_format = 'JPEG'
    img.save(quality=86)


# ---------------------------------------------------------------- one prop at a time
cam.data.type = 'PERSP'
cam.data.lens = 50
thumbs = []
names = []
for o in tops:
    objs = tree(o)
    for x in objs:
        x.hide_render = False
    lo, hi = bbox(objs)
    c = (lo + hi) / 2
    r = (hi - lo).length / 2
    d = r / math.tan(math.atan(18 / 50) * 0.92)
    view = Vector((0.55, -1.0, 0.45)).normalized()
    if "Icicle" in o.name:
        view = Vector((0.45, -1.0, -0.25)).normalized()
    aim(c + view * d, c)
    cam.data.clip_start = d * 0.02
    cam.data.clip_end = d * 4
    sc.frame_set(8)
    thumbs.append(render(f"{OUT}/_t_{o.name}.jpg", 420, 420))
    names.append(o.name)
    for x in objs:
        x.hide_render = True
sheet(thumbs, 6, f"{OUT}/props-sheet.jpg")

# ---------------------------------------------------------------- in place
P = {o.name: o for o in props}
made = []


def place(name, loc, rot=(0, 0, 0), scale=1.0):
    src = P[name]
    d = src.copy()
    if src.type == 'MESH':
        d.data = src.data
    sc.collection.objects.link(d)
    d.parent = None
    d.location = loc
    d.rotation_euler = rot
    d.scale = (scale,) * 3
    d.hide_render = False
    made.append(d)
    for ch in src.children:
        e = ch.copy()
        sc.collection.objects.link(e)
        e.parent = d
        e.hide_render = False
        for m in e.modifiers:
            if m.type == 'ARMATURE':
                m.object = d
        made.append(e)
    return d


def wall(key, cols=2, rows=3, x0=-4.0, z0=0.0, seed=3):
    rng = random.Random(seed)
    for r in range(rows):
        for c in range(cols):
            src = bpy.data.objects[f"SM_ClimbWall_{key}_{rng.choice('ABCD')}"]
            piv = bpy.data.objects.new("piv", None)
            sc.collection.objects.link(piv)
            piv.location = (x0 + 2 + 4 * c, 0, z0 + 4 * r + 2)
            piv.rotation_euler = (0, math.radians(180 * rng.randint(0, 1)), 0)
            piv.scale = (-1 if rng.random() < 0.5 else 1, 1, 1)
            made.append(piv)
            for s in [src] + list(src.children):
                d = s.copy()
                sc.collection.objects.link(d)
                d.parent = piv
                d.matrix_parent_inverse = Matrix.Identity(4)
                d.location = (0, 0, -2)
                d.rotation_euler = (0, 0, 0)
                d.hide_render = False
                made.append(d)


def clear():
    for d in made:
        bpy.data.objects.remove(d)
    made.clear()


shots = []
cam.data.lens = 30
# A: grey wall, holds, a rock ledge over the joint, a fixed rope
wall("S2", x0=-4, rows=2)
place("SM_Climb_Ledge", (0, 0, 4.0))
for (n, x, z) in [("SM_Hold_Jug", -1.2, 1.0), ("SM_Hold_Edge", -0.4, 1.6), ("SM_Hold_Sloper", 0.5, 2.1),
                  ("SM_Hold_Jug", -0.6, 2.7), ("SM_Hold_Edge", 0.3, 3.3), ("SM_Hold_Sloper", -1.0, 3.5),
                  ("SM_Hold_Jug", 0.8, 5.0), ("SM_Hold_Edge", -0.2, 5.6), ("SM_Hold_Jug", 0.4, 6.4)]:
    place(n, (x, 0, z))
place("SM_Anchor", (2.2, 0, 7.6))
place("SM_Rope_Fixed", (2.2, 0, 7.55))
place("SM_Rope_Coil", (-2.5, -0.55, 4.02))
aim((2.6, -6.2, 2.6), (0, 0, 3.6))
shots.append(render(f"{OUT}/_s_rock.jpg", 640, 640))
clear()
# B: ice wall with an ice ledge and its icicle fringe
bg.inputs[0].default_value = (0.72, 0.82, 0.92, 1.0)
wall("S4", x0=-4, rows=2, seed=5)
place("SM_Climb_Ledge_Ice", (0, 0, 4.0))

place("SM_Icicle_Big", (2.6, -0.5, 3.6))
for (n, x, z) in [("SM_Hold_Edge", -0.6, 6.0), ("SM_Hold_Jug", 0.6, 6.6)]:
    place(n, (x, 0, z))
aim((2.4, -6.0, 2.2), (0, 0, 3.6))
shots.append(render(f"{OUT}/_s_ice.jpg", 640, 640))
clear()
# C: camp ledge with the tent
wall("S4", x0=-4, rows=2, z0=-4, seed=8)
place("SM_Climb_Ledge_Camp", (0, 0, 0))
place("SM_Tent", (-0.9, -1.15, 0.02))
place("SM_Backpack", (0.6, -0.8, 0.02), (0, 0, 0.5))
place("SM_Rope_Coil", (1.2, -1.5, 0.02))
place("SM_Anchor", (1.8, 0, 1.4))
aim((2.8, -6.0, 2.8), (0, -1.0, 0.6))
shots.append(render(f"{OUT}/_s_camp.jpg", 640, 640))
clear()
# D: summit ridge, flag, cairn
bg.inputs[0].default_value = (0.88, 0.78, 0.74, 1.0)
place("SM_Summit_Ridge", (-2, 0, 0))
place("SM_Summit_Ridge", (2, 0, 0))
place("SM_Summit_Flag", (0.4, 0.05, 0))
place("SM_Summit_Cairn", (1.5, 0.15, -0.02))
aim((3.2, -6.2, 2.0), (0.3, 0, 0.6))
sc.frame_set(10)
shots.append(render(f"{OUT}/_s_summit.jpg", 640, 640))
clear()
sheet(shots, 4, f"{OUT}/props-scenes.jpg")
import os
for f in os.listdir(OUT):
    if f.startswith("_t_") or f.startswith("_s_"):
        os.remove(f"{OUT}/{f}")
print("PROPS_PREVIEWS", names)
