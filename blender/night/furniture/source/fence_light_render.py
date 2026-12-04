"""Preview for SM_Fence_Light (headless EEVEE), course camera of furn_render.py.

  blender -b --factory-startup -P fence_light_render.py -- <furniture_dir> <tmp_dir> [main|close]

main  -> previews/fence_light.png 720x1280: a finish area on the 17 deg slope, 18 fence sections per side,
         LEFT = old SM_Fence (850 tris), RIGHT = new SM_Fence_Light (218 tris), pickets facing the run.
close -> <tmp_dir>/close_*.png: near views of old and new for checking (not committed).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
DIR, TMP = os.path.abspath(ARGS[0]), os.path.abspath(ARGS[1])
WHICH = ARGS[2] if len(ARGS) > 2 else "main"
PREV = os.path.join(DIR, "previews")
os.makedirs(PREV, exist_ok=True)
os.makedirs(TMP, exist_ok=True)
NAMES = ["SM_Fence", "SM_Fence_Light", "SM_Arch_Finish", "SM_FlagPole", "SM_Floodlight", "SM_Board"]

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
try:
    sc.eevee.taa_render_samples = 48
except AttributeError:
    pass
for vt in ("Khronos PBR Neutral", "Standard"):
    try:
        sc.view_settings.view_transform = vt
        break
    except TypeError:
        pass
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.compression = 100
world = bpy.data.worlds.new("Sky")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.52, 0.66, 0.86, 1.0)
bg.inputs["Strength"].default_value = 0.9

SRC = {}
hold = bpy.data.collections.new("src")
sc.collection.children.link(hold)
for n in NAMES:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, n + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        hold.objects.link(o)
    SRC[n] = next(o for o in new if o.parent is None)
hold.hide_render = True
hold.hide_viewport = True
WORLD = [Matrix()]
live = bpy.data.collections.new("live")
sc.collection.children.link(live)


def place(name, loc, rz=0.0):
    src = SRC[name]
    root = src.copy()
    live.objects.link(root)
    root.matrix_world = WORLD[0] @ Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    for ch in src.children:
        c = ch.copy()
        live.objects.link(c)
        c.parent = root
        c.matrix_parent_inverse = Matrix()
        c.matrix_basis = Matrix()
    return root


def plain_mat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def plane(name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    live.objects.link(o)
    o.matrix_world = WORLD[0]
    return o


def cone(name, loc, r, h, mat, n=16):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=0, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    for c in list(o.users_collection):
        c.objects.unlink(o)
    live.objects.link(o)
    o.matrix_world = WORLD[0] @ o.matrix_world
    return o


def sun(rot, energy, col):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = energy
    ld.color = col
    ld.angle = math.radians(3)
    o = bpy.data.objects.new("sun", ld)
    live.objects.link(o)
    o.rotation_euler = Euler([math.radians(a) for a in rot])


def aim(cam, loc, target=None, direction=None):
    cam.location = loc
    d = (Vector(target) - Vector(loc)) if target is not None else Vector(direction)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


snow = plain_mat("snow_ground", (0.80, 0.86, 0.94), 0.85)
groom = plain_mat("snow_run", (0.86, 0.90, 0.96), 0.75)
pine = plain_mat("pine", (0.03, 0.14, 0.07), 0.8)
tipm = plain_mat("tip", (0.86, 0.90, 0.96), 0.85)
rockm = plain_mat("mountain", (0.42, 0.48, 0.60), 0.9)


def main_shot():
    S = Matrix.Rotation(math.radians(17), 4, "X")      # 17 deg slope, downhill = Blender -Y (glTF +Z)
    WORLD[0] = S
    plane("ground", -300, 300, -520, 120, 0.0, snow)
    plane("run", -5.2, 5.2, -200, 40, 0.004, groom)
    for i in range(18):
        y = 6.0 - 4.0 * i
        # the camera looks down -Y, so image-left is world +X
        place("SM_Fence", (5.6, y, 0), 90)              # image LEFT: old SM_Fence, pickets face the run (-X)
        place("SM_Fence_Light", (-5.6, y, 0), -90)      # image RIGHT: new SM_Fence_Light, pickets face the run (+X)
    place("SM_Arch_Finish", (0, -46, 0))
    place("SM_FlagPole", (-8.0, -40, 0))
    place("SM_FlagPole", (8.0, -40, 0), 180)
    place("SM_Floodlight", (-9.0, -16, 0), -12)
    place("SM_Floodlight", (9.0, -16, 0), 12)
    place("SM_Board", (-8.4, -56, 0), -14)
    place("SM_Board", (8.4, -56, 0), 14)
    rnd = random.Random(4)
    for i in range(90):
        s_ = rnd.choice((1, -1))
        x = s_ * rnd.uniform(12.0, 60)
        y = rnd.uniform(-260, 10)
        h = rnd.uniform(4.5, 9.0)
        cone(f"tree{i}", (x, y, 0), h * 0.3, h, pine, 16)
        cone(f"tip{i}", (x, y, h * 0.62), h * 0.3 * 0.38 + 0.05, h * 0.38, tipm, 16)
    WORLD[0] = Matrix()
    for i, (x, y, r, h) in enumerate(((-160, -620, 170, 260), (90, -700, 210, 300), (300, -600, 160, 220), (-380, -560, 180, 240))):
        cone(f"mtn{i}", (x, y, -230), r, h, rockm, 24)
        cone(f"mtnc{i}", (x, y, -230 + h * 0.62), r * 0.38 + 1, h * 0.38, tipm, 24)
    sun((50, 0, 160), 1.9, (1.0, 0.93, 0.82))          # two mirrored suns: both rows (facing +X / -X)
    sun((50, 0, 200), 1.9, (1.0, 0.93, 0.82))          # get the same light, for a fair comparison
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 22
    cam_d.clip_end = 2000
    cam = bpy.data.objects.new("cam", cam_d)
    live.objects.link(cam)
    loc = S @ Vector((0, 16, 11.0))
    dirn = S.to_3x3() @ Vector((0, -math.cos(math.radians(24)), -math.sin(math.radians(24))))
    aim(cam, loc, direction=dirn)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.filepath = os.path.join(PREV, "fence_light.png")
    bpy.ops.render.render(write_still=True)


def close_shots():
    plane("ground", -300, 300, -300, 300, 0.0, snow)
    sun((50, 0, 160), 3.2, (1.0, 0.93, 0.82))
    place("SM_Fence", (-2.0, 0, 0))                     # from the +Y shots: image left = new, right = old
    place("SM_Fence", (-6.0, 0, 0))
    place("SM_Fence_Light", (2.0, 0, 0))
    place("SM_Fence_Light", (6.0, 0, 0))
    cam_d = bpy.data.cameras.new("ccam")
    cam_d.lens = 35
    cam = bpy.data.objects.new("ccam", cam_d)
    live.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1000, 560
    for tag, loc, tgt in (("front", (0, 9.5, 2.6), (0, 0, 0.6)), ("back", (0, -9.5, 2.6), (0, 0, 0.6)),
                          ("near", (4.6, 2.8, 1.5), (3.0, 0, 0.7)), ("far", (0, 40, 12), (0, 0, 0.6)), ("top", (0, 5.0, 5.0), (0, 0, 0.4)), ("drift", (0, 2.2, 1.3), (0, 0, 0.15))):
        aim(cam, loc, target=tgt)
        sc.render.filepath = os.path.join(TMP, f"close_{tag}.png")
        bpy.ops.render.render(write_still=True)


if WHICH == "main":
    main_shot()
else:
    close_shots()
print("RENDER_DONE")
