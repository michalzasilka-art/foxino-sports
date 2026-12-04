"""Preview contact sheet (front, 3/4, top) on a snowy plaza in the winter-lobby dusk light.

Headless:  blender -b <model.blend> -P render_preview.py -- <out_sheet.png> <tmp_dir> [cell_w cell_h]
Adds ground, lights, world and cameras to the opened file (never saved back).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT, TMP = args[0], args[1]
CW, CH = (int(args[2]), int(args[3])) if len(args) > 3 else (720, 560)

sc = bpy.context.scene
# bounds of the model
lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for ob in sc.objects:
    if ob.type == "MESH":
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
ctr = (lo + hi) / 2
size = (hi - lo).length

# ---------------------------------------------------------------- world: lobby dusk (violet sky, lavender horizon)
world = bpy.data.worlds.new("Dusk")
sc.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].position = 0.5
ramp.color_ramp.elements[0].color = (0.62, 0.50, 0.85, 1)     # lavender horizon
ramp.color_ramp.elements[1].position = 0.85
ramp.color_ramp.elements[1].color = (0.30, 0.22, 0.58, 1)     # deep violet sky
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.9

# ---------------------------------------------------------------- snowy plaza ground
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = bpy.context.active_object
gm = bpy.data.materials.new("PlazaSnow")
gm.use_nodes = True
g = gm.node_tree
b = g.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.80, 0.80, 0.93, 1)
b.inputs["Roughness"].default_value = 0.85
noise = g.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 3.0
bump = g.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.15
g.links.new(noise.outputs["Fac"], bump.inputs["Height"])
g.links.new(bump.outputs["Normal"], b.inputs["Normal"])
ground.data.materials.append(gm)

# ---------------------------------------------------------------- lights: cool moon key + warm plaza lamps
sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
sun.data.energy = 2.2
sun.data.color = (0.82, 0.84, 1.0)
sun.data.angle = math.radians(8)
sun.rotation_euler = (math.radians(50), 0, math.radians(-28))
sc.collection.objects.link(sun)
for name, loc, col, pw in (("LampL", (-2.6, -2.2, 2.4), (1.0, 0.62, 0.32), 260),
                           ("LampR", (2.8, -1.6, 2.6), (1.0, 0.66, 0.36), 220),
                           ("Fill", (0.0, -3.5, 1.2), (0.75, 0.78, 1.0), 90)):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT"))
    L.data.energy, L.data.color, L.data.shadow_soft_size = pw, col, 0.4
    L.location = loc
    sc.collection.objects.link(L)

# ---------------------------------------------------------------- render settings
r = sc.render
r.engine = "BLENDER_EEVEE"
r.resolution_x, r.resolution_y, r.resolution_percentage = CW, CH, 100
r.film_transparent = False
r.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "Khronos PBR Neutral"
except TypeError:
    sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
try:
    sc.eevee.taa_render_samples = 48
    sc.eevee.use_raytracing = True
except AttributeError:
    pass


def camera(name, loc, target, lens=50, ortho=None):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    sc.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    cam.data.clip_end = 200
    return cam


aim = (ctr.x, ctr.y, ctr.z * 0.95)
views = [
    camera("Front", (ctr.x, -3.5, 0.75), aim, lens=50),
    camera("ThreeQuarter", (ctr.x + 2.2, -2.8, 1.65), aim, lens=50),
    camera("Top", (ctr.x, ctr.y - 0.0001, 6.0), (ctr.x, ctr.y, 0.0), ortho=max(hi.x - lo.x, hi.y - lo.y) * 1.12),
]
paths = []
for cam in views:
    sc.camera = cam
    p = os.path.join(TMP, f"prev_{cam.name}.png")
    r.filepath = p
    bpy.ops.render.render(write_still=True)
    paths.append(p)

# ---------------------------------------------------------------- contact sheet (side by side)
cells = []
for p in paths:
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    cells.append(a)
    bpy.data.images.remove(im)
gap = 6
W = CW * len(cells) + gap * (len(cells) - 1)
sheet = np.ones((CH, W, 4), dtype=np.float32) * np.array([0.93, 0.93, 0.96, 1.0], dtype=np.float32)
for i, a in enumerate(cells):
    sheet[:, i * (CW + gap): i * (CW + gap) + CW, :] = a
out = bpy.data.images.new("sheet", W, CH, alpha=False)
out.pixels[:] = sheet.ravel()
out.filepath_raw = OUT
out.file_format = "PNG"
out.save()
for p in paths:
    os.remove(p)
print("@@SHEET@@", OUT)
