"""Seam check and preview renders for the climb wall tiles (run on the .blend climb_wall.py saved):

  blender -b climb-wall.blend -P climb_wall_preview.py -- <preview_dir>

1. Seam check: on every tile, the four edges must carry the same depth, normal and colour (or its mirror),
   so any edge of any tile meets any other.
2. Renders wall-<section>.jpg (detail maps on wall coordinates, as the game lays them): a 4 x 3 patch of randomly chosen variants, turned and mirrored as the game may,
   lit by a sun, from a climber's-eye camera a few metres out. Plus walls-sheet.jpg with all five.
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
TILE = 4.0
sc = bpy.context.scene


# ---------------------------------------------------------------- 1. seam check
def edge_data(ob):
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    nrm = np.zeros((n, 3), np.float32)
    for lp in me.loops:                       # custom split normals, one per vertex here
        nrm[lp.vertex_index] = lp.normal
    col = np.empty(n * 4, np.float32)
    me.color_attributes["Col"].data.foreach_get("color", col)
    col = col.reshape(-1, 4)[:, :3]
    h = TILE / 2
    eps = 1e-4
    edges = {
        "L": (np.where(np.abs(co[:, 0] + h) < eps)[0], 2, 0),
        "R": (np.where(np.abs(co[:, 0] - h) < eps)[0], 2, 0),
        "B": (np.where(np.abs(co[:, 2]) < eps)[0], 0, 2),
        "T": (np.where(np.abs(co[:, 2] - TILE) < eps)[0], 0, 2),
    }
    out = {}
    for k, (idx, along, across) in edges.items():
        idx = idx[np.argsort(co[idx, along])]
        depth = co[idx, 1]
        # normal in the edge's own frame: (along, depth, across); across component must be ~0
        nf = np.stack([nrm[idx, along], nrm[idx, 1], nrm[idx, across]], 1)
        out[k] = (depth, nf, col[idx])
    return out


ORIENTED = {"S3", "S4"}      # turned 0/180 only: their side edges and top/bottom edges are two different families
worst = {}
tiles = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("SM_ClimbWall_")]
ref = {}


def compare(a, b):
    best = None
    (d, nf, c), (rd, rn, rc) = a, b
    for flip in (False, True):
        d2 = d[::-1] if flip else d
        n2 = nf[::-1] * np.array([-1, 1, 1]) if flip else nf
        c2 = c[::-1] if flip else c
        cosang = (n2[:, :2] * rn[:, :2]).sum(1) / (np.linalg.norm(n2[:, :2], axis=1) * np.linalg.norm(rn[:, :2], axis=1))
        e = (float(np.abs(d2 - rd).max() * 1000), float(np.degrees(np.arccos(np.clip(cosang, -1, 1))).max()),
             float(np.abs(c2 - rc).max()))
        if best is None or e < best:
            best = e
    return best


for ob in tiles:
    ed = edge_data(ob)
    sect = ob.name.split("_")[2]
    grp = sect + ("ice" if ob.name.endswith("_Ice") else "")
    fam = (lambda k: "side" if k in "LR" else "flat") if sect in ORIENTED else (lambda k: "all")
    for k, val in ed.items():
        r = ref.setdefault((grp, fam(k)), val)
        e = compare(val, r)
        w = worst.setdefault(grp, [0.0, 0.0, 0.0, 0.0])
        for i in range(3):
            w[i] = max(w[i], round(e[i], 4))
        w[3] = max(w[3], round(float(np.degrees(np.abs(np.arcsin(np.clip(val[1][:, 2], -1, 1)))).max()), 4))
print("SEAMS depth_mm normal_deg colour across_deg", worst)


# ---------------------------------------------------------------- 2. renders
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 900, 700
sc.render.threads_mode = 'FIXED'
sc.render.threads = 4
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 88
try:
    sc.view_settings.view_transform = 'AgX'
except Exception:
    pass
world = bpy.data.worlds.new("W") if not sc.world else sc.world
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sc.collection.objects.link(sun)
sun.data.energy = 3.2
sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(-35))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 28

LOOK = {"S1": ((0.62, 0.78, 0.95), 3.2), "S2": ((0.66, 0.76, 0.88), 3.0), "S3": ((0.70, 0.74, 0.82), 2.6),
        "S4": ((0.72, 0.82, 0.92), 2.4), "S5": ((0.80, 0.84, 0.90), 2.2)}
TURNS = {"S1": [0, 1, 2, 3], "S2": [0, 1, 2, 3], "S3": [0, 2], "S4": [0, 2], "S5": [0, 1, 2, 3]}

for o in tiles:
    o.hide_render = True
rng = random.Random(7)
shots = []
for key in ["S1", "S2", "S3", "S4", "S5"]:
    made = []
    for r in range(3):
        for c in range(4):
            var = rng.choice("ABCD")
            src = bpy.data.objects[f"SM_ClimbWall_{key}_{var}"]
            piv = bpy.data.objects.new(f"piv_{key}_{r}_{c}", None)
            sc.collection.objects.link(piv)
            piv.location = ((c - 1.5) * TILE, 0, r * TILE + TILE / 2)
            piv.rotation_euler = (0, math.radians(90 * rng.choice(TURNS[key])), 0)
            piv.scale = (-1 if rng.random() < 0.5 else 1, 1, 1)
            for s in [src] + list(src.children):
                d = s.copy()
                d.parent = None
                sc.collection.objects.link(d)
                d.hide_render = False
                d.parent = piv
                d.matrix_parent_inverse = Matrix.Identity(4)
                d.location = (0, 0, -TILE / 2)
                made.append(d)
            made.append(piv)
    # the game lays the detail maps on wall coordinates (one repeat per 2 m), not per tile: do the same here
    bpy.context.view_layer.update()
    for d in made:
        if d.type != 'MESH':
            continue
        d.data = d.data.copy()
        mw, uvl = d.matrix_world, d.data.uv_layers.active
        for lp in d.data.loops:
            w = mw @ d.data.vertices[lp.vertex_index].co
            uvl.data[lp.index].uv = (w.x / 2.0, w.z / 2.0)
    col, strength = LOOK[key]
    bg.inputs[0].default_value = (*col, 1.0)
    bg.inputs[1].default_value = 0.9
    sun.data.energy = strength
    cam.location = (1.5, -8.0, 2.2)
    tgt = Vector((0.0, 0.0, 6.0))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{OUT}/wall-{key.lower()}.jpg"
    bpy.ops.render.render(write_still=True)
    shots.append(sc.render.filepath)
    for d in made:
        bpy.data.objects.remove(d)

# sheet: 3 + 2
imgs = []
for p in shots:
    im = bpy.data.images.load(p)
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    imgs.append(a)
h, w = imgs[0].shape[:2]
sheet = np.ones((2 * h + 8, 3 * w + 16, 4), np.float32) * np.array([0.12, 0.12, 0.13, 1.0], np.float32)
for i, a in enumerate(imgs):
    r, c = divmod(i, 3)
    y0 = (1 - r) * (h + 8)                     # numpy rows run bottom-up in Blender images
    sheet[y0:y0 + h, c * (w + 8):c * (w + 8) + w] = a
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels = sheet.ravel()
img.filepath_raw = f"{OUT}/walls-sheet.jpg"
img.file_format = 'JPEG'
img.save(quality=86)
print("WALL_PREVIEWS", shots)
