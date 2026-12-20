"""Jungle Climb kit previews (B3): imports the exported GLBs the way the game gets them and renders EEVEE shots.

  blender -b --factory-startup -P climb2_preview.py -- <models_dir> <preview_dir>

A little cliff: each zone 2 x 2 tiles (mixed variants, never mirrored: the climb2 contract), its ledge on top, the next zone set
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
def toon_wall(mat):
    """the toon walls as the game should draw them: the atlas unlit (its light is painted in), fog and outline on top"""
    nt = mat.node_tree
    img = next((n.image for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    if img is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        nt.links.new(t.outputs["Color"], em.inputs["Color"])
    else:                                                 # (the plants: their vertex colour)
        ca = nt.nodes.new("ShaderNodeVertexColor")
        ca.layer_name = ""                                 # (the active colour layer: the importer names it)
        nt.links.new(ca.outputs["Color"], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])


for k in range(1, 6):
    for o in imp(f"climb2-wall-s{k}.glb"):
        lib[o.name] = o
        if o.active_material and o.active_material.get("toon") and not o.active_material.get("_toon_done"):
            toon_wall(o.active_material)
            o.active_material["_toon_done"] = 1
ledges = {o.name: o for o in imp("climb2-ledge.glb")}
summit = {o.name: o for o in imp("climb2-summit.glb")}
for o in list(ledges.values()) + list(summit.values()):
    for ms in getattr(o, "material_slots", []):
        m = ms.material
        if m and m.get("toon") and not m.get("_toon_done"):
            toon_wall(m)
            m["_toon_done"] = 1

made = []
for k in range(1, 6):
    z0, y0 = (k - 1) * ZH, (k - 1) * SETBACK
    for r in range(2):
        for c in range(2):
            var = "ABCD"[(r * 2 + c + k) % 4]
            src = lib[f"SM_ClimbWall_S{k}_{var}"]
            t = src.copy()
            bpy.context.scene.collection.objects.link(t)
            mx, mz = False, False                              # climb2: tiles are never mirrored or turned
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
sc.view_settings.view_transform = 'Standard'            # like the game's plain sRGB output
sc.view_settings.look = "None"
sc.render.use_freestyle = True                            # stand-in for the game's screen outline pass
sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 2.2
_ls = sc.view_layers[0].freestyle_settings.linesets[0] if sc.view_layers[0].freestyle_settings.linesets else sc.view_layers[0].freestyle_settings.linesets.new("L")
_ls.select_by_visibility = True
_ls.select_silhouette = _ls.select_crease = True
_ls.select_border = False                                 # (no lines on the tiles' open edges)
_nl = bpy.data.collections.new("NoLines")                 # plants: no stand-in lines (they would smother the flowers)
sc.collection.children.link(_nl)
for _o in bpy.data.objects:
    if _o.type == 'MESH' and any(ms.material and ms.material.use_backface_culling is False for ms in _o.material_slots):
        _nl.objects.link(_o)
_ls.select_by_collection = True
_ls.collection = _nl
_ls.collection_negation = 'EXCLUSIVE'
sc.view_layers[0].freestyle_settings.crease_angle = math.radians(140)
_ls.linestyle.color = (0.11, 0.10, 0.14)
_ls.linestyle.thickness = 2.2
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


shot("climb2-cliff.jpg", (16, -40, 50), (0, 3, 24), lens=36, size=(720, 1280))
for k in range(1, 6):                                   # the game's climbing camera: 3.7 m out, 1.5 m to his left and 1.5 m
    z0, y0 = (k - 1) * ZH, (k - 1) * SETBACK              # below, looking a metre above him; 58 deg tall, 9:16
    h = z0 + 3.6
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle_y = math.radians(58)
    cam.location = Vector((-0.6 - 1.5, y0 - 3.7, h - 1.5))
    cam.rotation_euler = (Vector((-0.45, y0, h + 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.filepath = os.path.join(OUT, f"climb2-game{k}.jpg")
    bpy.ops.render.render(write_still=True)
    cam.data.sensor_fit = 'AUTO'
for k in range(1, 6):
    z0, y0 = (k - 1) * ZH, (k - 1) * SETBACK
    shot(f"climb2-zone{k}.jpg", (0.6, y0 - 7.5, z0 + 3.6), (0.0, y0, z0 + 4.4), lens=30)
shot("climb2-summit.jpg", (0.0, 4 * SETBACK - 3.0, 5 * ZH + 3.2), (0.0, 4 * SETBACK + 9, 5 * ZH), lens=24, size=(1024, 640))
SP = S.location
shot("climb2-podium.jpg", (SP.x + 1.2, SP.y + 6.0 + 6.5, SP.z + 2.6), (SP.x, SP.y + 6.0, SP.z + 0.7), lens=30, size=(1024, 640))
# the five ledges side by side on their own, like ref11 (lit from the front-left)
for o in list(bpy.context.scene.objects):
    if o.type == 'MESH' and o.parent is None and o not in [ledges[f"SM_Climb2_Ledge_{k}"] for k in range(1, 6)]:
        o.hide_render = True
        for c in o.children_recursive:
            c.hide_render = True
for k in range(1, 6):
    L = ledges[f"SM_Climb2_Ledge_{k}"]
    L.location = (60.0, 0.0, 100.0 - (k - 1) * 1.6)
shot("climb2-ledges.jpg", (63.5, -10.5, 100.5), (60.0, -0.5, 97.0), lens=40, size=(900, 1100))
shot("climb2-ledges-close.jpg", (58.6, -5.2, 100.4), (57.6, -0.6, 97.6), lens=32, size=(800, 1100))
