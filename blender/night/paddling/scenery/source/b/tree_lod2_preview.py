"""Summer lake lane B: LOD0 vs LOD2 preview of the shore trees (headless).
blender -b --factory-startup -P tree_lod2_preview.py -- <glb_dir> <out_png> <tmp_dir>
A lakeside row of trees 50-130 m from a low race camera. Top half = LOD0, bottom half = LOD2, same shot.
Also renders the trees alone (transparent film) for both LODs and prints coverage IoU + mean colour."""
import bpy, sys, os, math, json, random
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUTPNG, TMP = argv
W, H = 720, 638
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
names = ["SM_Tree_Leafy", "SM_Tree_PineSummer"]
src = {}
for n in names:
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, n + ".glb"))
    for lod in ("", "_LOD1", "_LOD2"):
        o = bpy.data.objects[n + lod]
        src[n + lod] = o
        o.hide_render = True; o.location.x = 500  # templates out of the shot
col = bpy.data.collections.new("row"); sc.collection.children.link(col)

# ground: lake (blue) and a grassy bank along the right shore, a far bank on the left
def plane(name, verts, rgb, rough):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], [list(range(len(verts)))])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    me.materials.append(m); return o
plane("Water", [(-400, -50, 0), (400, -50, 0), (400, 600, 0), (-400, 600, 0)], (0.05, 0.22, 0.36), 0.15)
plane("BankR", [(20, -50, 0.02), (400, -50, 0.02), (400, 600, 0.02), (20, 600, 0.02)], (0.20, 0.42, 0.10), 0.9)

# rows of trees: right shore 50..130 m, a far left shore at ~130-170 m
rnd = random.Random(4)
spots = []
z = 48.0
while z < 135:
    spots.append((rnd.uniform(24, 30), z, rnd.choice(names), rnd.uniform(0, 360), rnd.uniform(0.9, 1.1))); z += rnd.uniform(4.5, 7.5)
z = 70.0
while z < 135:  # a second, deeper row on the bank
    spots.append((rnd.uniform(34, 40), z, rnd.choice(names), rnd.uniform(0, 360), rnd.uniform(0.9, 1.1))); z += rnd.uniform(6, 10)
inst = []
for x, y, n, rot, s in spots:
    o = bpy.data.objects.new("t", src[n].data); col.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(rot)); o.scale = (s, s, s)
    inst.append((o, n))
def use(lod):
    for o, n in inst: o.data = src[n + lod].data

# camera: race camera height, looking downstream (+Y in Blender = +Z in glTF), slightly to the right shore
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
cam.location = (2.0, -4.0, 3.2); cam.rotation_euler = Euler((math.radians(89.0), 0, math.radians(-11.0)))
cam.data.lens = 50; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24 * 1.0
cam.data.clip_end = 1000
sc.camera = cam
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4.0; sun.rotation_euler = Euler((math.radians(40), 0, math.radians(150)))
sun.data.angle = math.radians(2)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.75, 1.0, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"
try: sc.eevee.taa_render_samples = 32
except Exception: pass

def render(path, transparent):
    sc.render.film_transparent = transparent
    for nm in ("Water", "BankR"): bpy.data.objects[nm].hide_render = transparent
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(H, W, 4); bpy.data.images.remove(im)
    return a
res = {}
shots = {}
for lod, tag in (("", "lod0"), ("_LOD2", "lod2")):
    use(lod)
    shots[tag] = render(os.path.join(TMP, tag + ".png"), False)
    res[tag + "_alpha"] = render(os.path.join(TMP, tag + "_a.png"), True)
a0, a2 = res["lod0_alpha"], res["lod2_alpha"]
m0, m2 = a0[:, :, 3] > 0.5, a2[:, :, 3] > 0.5
stats = dict(cov_lod0=int(m0.sum()), cov_lod2=int(m2.sum()), iou=round(float((m0 & m2).sum() / max((m0 | m2).sum(), 1)), 3),
             mean_lod0=a0[m0, :3].mean(0).round(3).tolist(), mean_lod2=a2[m2, :3].mean(0).round(3).tolist(),
             mean_shot_diff=round(float(np.abs(shots["lod0"][:, :, :3] - shots["lod2"][:, :, :3]).mean()), 4))
# per species: trees alone (other species hidden), coverage IoU and mean colour, LOD0 vs LOD2
for sp in names:
    for o, n in inst: o.hide_render = n != sp
    al = {}
    for lod, tag in (("", "lod0"), ("_LOD2", "lod2")):
        use(lod); al[tag] = render(os.path.join(TMP, tag + "_s.png"), True)
    k0, k2 = al["lod0"][:, :, 3] > 0.5, al["lod2"][:, :, 3] > 0.5
    stats[sp] = dict(cov0=int(k0.sum()), cov2=int(k2.sum()), iou=round(float((k0 & k2).sum() / max((k0 | k2).sum(), 1)), 3),
                     mean0=al["lod0"][k0, :3].mean(0).round(3).tolist(), mean2=al["lod2"][k2, :3].mean(0).round(3).tolist())
for o, n in inst: o.hide_render = False
comp = np.concatenate([shots["lod2"], np.ones((4, W, 4), np.float32), shots["lod0"]], 0)  # row 0 = bottom
img = bpy.data.images.new("cmp", W, comp.shape[0], alpha=False)
img.pixels.foreach_set(comp.ravel()); img.filepath_raw = OUTPNG; img.file_format = "PNG"; img.save()
for f in os.listdir(TMP):
    if f.endswith(".png") and f.startswith("lod"): os.remove(os.path.join(TMP, f))
print("PREVIEW", json.dumps(stats))
