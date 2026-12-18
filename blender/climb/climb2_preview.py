"""Jungle Climb kit previews (B3): imports the exported GLBs the way the game gets them and renders EEVEE shots.

  blender -b --factory-startup -P climb2_preview.py -- <models_dir> <preview_dir>

A little cliff: each zone 2 x 2 tiles (mixed variants, mirrored like climb.js does), its ledge on top, the next zone set
back 0.75 m, the summit plateau over zone 5. Shots: the whole cliff, a 9:16 close-up of every zone (the game's climbing
view: about 4 m from the wall), the ledges, the summit. No Cycles; EEVEE 16 samples, 4 threads.
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

a = sys.argv[sys.argv.index("--") + 1:]
MD, OUT = a[0], a[1]
os.makedirs(OUT, exist_ok=True)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def imp(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MD, f))
    return [o for o in bpy.data.objects if o not in before]


ZH = 8.0            # a zone: 2 tile rows
SETBACK = 0.75
lib = {}
for k in range(1, 6):
    for o in imp(f"climb2-wall-s{k}.glb"):
        lib[o.name] = o
ledges = {o.name: o for o in imp("climb2-ledge.glb")}
summit = {o.name: o for o in imp("climb2-summit.glb")}

made = []
for k in range(1, 6):
    z0, y0 = (k - 1) * ZH, (k - 1) * SETBACK
    for r in range(2):
        for c in range(2):
            var = "ABCD"[(r * 2 + c + k) % 4]
            src = lib[f"SM_ClimbWall_S{k}_{var}"]
            t = src.copy()
            bpy.context.scene.collection.objects.link(t)
            mx, mz = (c == 1), (r == 1 and k in (1, 2))        # mirrors (and a 180 turn on the oriented zones)
            t.rotation_mode = 'XYZ'
            t.rotation_euler = (0, 0, 0)
            t.scale = (-1 if mx else 1, 1, -1 if mz else 1)
            t.location = ((c - 0.5) * 4.0, y0, z0 + r * 4.0 + (4.0 if mz else 0.0))
            made.append(t)
    L = ledges[f"SM_Climb2_Ledge_{k}"]
    L.rotation_mode = 'XYZ'
    L.rotation_euler = (0, 0, 0)
    L.location = (0.0, y0 - 0.12 + 0.99, z0 + ZH)
for o in lib.values():
    o.hide_render = True
S = summit["SM_Climb2_Summit"]
S.rotation_mode = 'XYZ'
S.rotation_euler = (0, 0, 0)
S.location = (0.0, 4 * SETBACK + 0.99 + 0.6, 5 * ZH + 0.05)

# side walls of plain dark rock so the cliff does not end in the air
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 16
sc.render.threads_mode = 'FIXED'
sc.render.threads = 4
sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.view_settings.look = "None"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 88
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.45, 0.62, 0.85, 1)
bg.inputs["Strength"].default_value = 0.9
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 3.6
sun.data.color = (1.0, 0.90, 0.74)
sun.data.angle = math.radians(3)
sun.rotation_euler = Euler((math.radians(58), 0, math.radians(-35)))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam


def shot(name, loc, look, lens=35, size=(720, 1280)):
    cam.location = Vector(loc)
    d = Vector(look) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


shot("climb2-cliff.jpg", (14, -34, 26), (0, 2, 21), lens=40, size=(720, 1280))
for k in range(1, 6):
    z0, y0 = (k - 1) * ZH, (k - 1) * SETBACK
    shot(f"climb2-zone{k}.jpg", (1.2, y0 - 4.2, z0 + 3.2), (0.3, y0, z0 + 5.4), lens=26)
shot("climb2-ledges.jpg", (2.0, 1.0, 3 * ZH + 1.4), (-0.6, 3 * SETBACK + 0.4, 3 * ZH), lens=22, size=(1024, 640))
shot("climb2-summit.jpg", (0.0, 4 * SETBACK - 3.0, 5 * ZH + 3.2), (0.0, 4 * SETBACK + 9, 5 * ZH), lens=24, size=(1024, 640))
for f in ("climb2-cliff.jpg",):
    pass
