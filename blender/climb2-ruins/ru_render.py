"""Review sheet of the canyon ruins on the light peach rock (#f7dcc0, climb.js ROCKH) under the canyon light (warm raking
sun, cool sky fill), two ledges: steps, the arch and the blocks on the lower one, the pillar + stump and the guardian face
on the upper one. Writes <out>-game.png (straight on from ~11 m, the game's side view), <out>-34.png (three-quarter from
the left) and <out>.png (both stacked).
blender -b <ruins.blend> --factory-startup -P ru_render.py -- <out.png> [--res 1600]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1600
sc = bpy.context.scene
for c in list(sc.collection.children):
    c.hide_render = True


def B(x, y, z):
    return Vector((x, -z, y))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def put(name, x, y):
    src = next(o for o in bpy.data.objects if o.get("glb_name") == name)
    o = bpy.data.objects.new(name + "_r", src.data); sc.collection.objects.link(o)
    o.location = src.location + B(x, y, 0)


rock = bpy.data.materials.new("Rock")
bs = next(n for n in rock.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = srgb("#f7dcc0"); bs.inputs["Roughness"].default_value = 0.95


def slab(x0, x1, y0, y1, z0, z1):
    me = bpy.data.meshes.new("rk")
    v = [B(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f); me.materials.append(rock)
    o = bpy.data.objects.new("rk", me); sc.collection.objects.link(o)


slab(-8, 8, -4, 10, -1.0, 0.0)            # the wall (front face at z 0)
slab(-6.5, 6.0, -0.6, 0.0, 0.0, 1.25)     # lower ledge (top at y 0)
slab(-4.0, 3.2, 3.2, 3.8, 0.0, 1.10)      # upper ledge (top at y 3.8)
put("SM_RuinSteps", -4.6, 0); put("SM_RuinArch", -1.2, 0); put("SM_RuinBlocks", 2.9, 0)
put("SM_RuinPillar", -2.8, 3.8); put("SM_RuinStump", -2.8, 3.8); put("SM_RuinFace", 1.4, 3.8)

sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.2; sun.color = (1.0, 0.86, 0.66); sun.angle = math.radians(4)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(-58))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = srgb("#a9c8f0"); bg.inputs["Strength"].default_value = 0.7
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 9 // 16
tmp = OUT[:-4]


def shot(loc, tgt, out, lens):
    co.location = B(*loc)
    co.rotation_euler = (B(*tgt) - B(*loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens; sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


shot((-0.3, 2.6, 11.5), (-0.3, 2.4, 0), tmp + "-game.png", 32)
shot((-7.8, 1.2, 6.8), (-1.2, 2.0, 0.3), tmp + "-34.png", 30)


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


def save(arr, path):
    img = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True)
    img.pixels.foreach_set(arr.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save()


g, t = load(tmp + "-game.png"), load(tmp + "-34.png")
save(np.concatenate([t, np.ones((24, g.shape[1], 4), np.float32), g], axis=0), OUT)    # bottom rows first: game on top
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
