# ot_mesh.py - Ollie (otter) MTB rider, step 1: the high and the low mesh (Blender 5.2, headless).
#   blender -b --factory-startup -P ot_mesh.py -- <otter-raw.glb> <work_dir> [target_tris=6000] [voxel=0.003]
# otter-raw.glb = the Tripo source with meshopt expanded (blender/mtb-ready/decode.mjs).
# 1. high: the Tripo mesh in the ride scene's Blender frame (faces -Y, left +X, feet on z=0), the tail bent up and back
#    (it hung down behind the legs: on the bike it would go through the saddle and the rear wheel; the clips never rotate
#    the Hips, so a tail skinned to the Hips keeps this shape on the bike).
# 2. low: voxel remesh (one closed skin, no floating shells) and a collapse decimate weighted by a vertex group
#    (face/helmet, hands, elbows, knees keep more), to about target_tris triangles.
# Saves <work_dir>/ot_mesh.blend (objects OT_high, OT_low) and a few flat-shaded looks.
import bpy, bmesh, sys, os, math, time
import numpy as np
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index('--') + 1:]
SRC, WD = a[0], a[1]
TARGET = int(a[2]) if len(a) > 2 else 5000   # before the limb tubes
VOX = float(a[3]) if len(a) > 3 else 0.003
os.makedirs(WD, exist_ok=True)
t0 = time.time()
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC)
hi = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
hi.name = 'OT_high'
# Tripo faces +X: turn to -Y, feet on the ground
hi.matrix_world = Matrix.Rotation(-math.pi / 2, 4, 'Z')
bpy.context.view_layer.update()
zmin = min((hi.matrix_world @ v.co).z for v in hi.data.vertices)
hi.matrix_world = Matrix.Translation((0, 0, -zmin)) @ hi.matrix_world
bpy.context.view_layer.objects.active = hi; hi.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = hi.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)

# ---- tail: rotate about the root, blended along the tail ----
ROOT = np.array([0.003, -0.015, 0.45])
TIP = np.array([0.010, 0.195, 0.085])
LIFT = math.radians(float(os.environ.get('OT_TAIL_LIFT', '72')))   # 60 deg below horizontal -> about 20 deg above
u = (TIP - ROOT) / np.linalg.norm(TIP - ROOT)
tail = (co[:, 1] > 0.006) & (co[:, 2] < 0.48) & (np.abs(co[:, 0]) < 0.05)
s = (co - ROOT) @ u
w = np.clip((s - 0.02) / 0.12, 0, 1); w = w * w * (3 - 2 * w)
w[~tail] = 0.0
ang = LIFT * w
d = co - ROOT
c, sn = np.cos(ang), np.sin(ang)
y2 = d[:, 1] * c - d[:, 2] * sn
z2 = d[:, 1] * sn + d[:, 2] * c
co2 = co.copy(); co2[:, 1] = ROOT[1] + y2; co2[:, 2] = ROOT[2] + z2
co2[~tail] = co[~tail]
me.vertices.foreach_set('co', co2.ravel()); me.update()
print('OT tail verts', int(tail.sum()), 'lift deg', math.degrees(LIFT), 'tip now', (ROOT + np.array([0, (TIP-ROOT)[1]*math.cos(LIFT)-(TIP-ROOT)[2]*math.sin(LIFT), (TIP-ROOT)[1]*math.sin(LIFT)+(TIP-ROOT)[2]*math.cos(LIFT)])).round(3))

# ---- low: voxel remesh + weighted decimate ----
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = 'OT_low'; lo.data.name = 'OT_low'
bpy.context.scene.collection.objects.link(lo)
lo.data.materials.clear()
for l in list(lo.data.uv_layers):
    lo.data.uv_layers.remove(l)
m = lo.modifiers.new('vox', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = VOX; m.adaptivity = 0.0; m.use_smooth_shade = True
bpy.context.view_layer.objects.active = lo
for o in bpy.context.scene.objects: o.select_set(o == lo)
bpy.ops.object.modifier_apply(modifier='vox')
print('OT remeshed', len(lo.data.vertices), 'verts', len(lo.data.polygons), 'faces', round(time.time() - t0), 's')
# drop tiny loose islands the remesh may leave (bits of whisker)
bm = bmesh.new(); bm.from_mesh(lo.data)
bm.verts.ensure_lookup_table()
seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; cur = []; seen.add(v.index)
    while st:
        x = st.pop(); cur.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(cur)
isl.sort(key=len, reverse=True)
drop = [v for i in isl[1:] if len(i) < 0.002 * len(bm.verts) for v in i]
print('OT islands', [len(i) for i in isl[:8]], 'dropping', len(drop))
bmesh.ops.delete(bm, geom=drop, context='VERTS')
bm.to_mesh(lo.data); bm.free()

VOXBM = bmesh.new(); VOXBM.from_mesh(lo.data)
VOXP = np.array([v.co[:] for v in VOXBM.verts])
# decimate weights: where the camera looks and where the mesh bends
P = np.empty(len(lo.data.vertices) * 3); lo.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
ax = np.abs(P[:, 0])
wt = np.full(len(P), 0.05)
wt[(P[:, 2] > 0.765)] = float(os.environ.get('OT_HEADW', '0.4'))
wt[(P[:, 2] > 0.735) & (P[:, 2] <= 0.765) & (ax < 0.06)] = 0.4  # neck
#                                             # head, face, helmet
wt[(ax > 0.345) & (P[:, 2] > 0.65)] = 0.75                                # hands
wt[(ax > 0.18) & (ax < 0.27) & (P[:, 2] > 0.68)] = 0.5                   # elbows
wt[(ax > 0.27) & (ax < 0.345) & (P[:, 2] > 0.68)] = 0.3                  # forearms/wrists
wt[(ax > 0.07) & (ax < 0.18) & (P[:, 2] > 0.66) & (P[:, 2] < 0.8)] = 0.35# shoulders
wt[(P[:, 2] > 0.18) & (P[:, 2] < 0.30) & (ax < 0.12) & (P[:, 1] < -0.02)] = 0.45 # knees
wt[(P[:, 2] > 0.34) & (P[:, 2] < 0.46) & (ax < 0.12) & (P[:, 1] < 0.0)] = np.maximum(wt[(P[:, 2] > 0.34) & (P[:, 2] < 0.46) & (ax < 0.12) & (P[:, 1] < 0.0)], 0.3)  # hips
wt[(P[:, 2] < 0.10)] = 0.2                                               # shoes
wt = 1.0 - 0.93 * wt   # the decimate collapses high-weight verts first: important = low weight
vg = lo.vertex_groups.new(name='keep')
for val in np.unique(wt):
    vg.add(np.nonzero(wt == val)[0].tolist(), float(val), 'REPLACE')
tris_now = sum(len(p.vertices) - 2 for p in lo.data.polygons)
dm = lo.modifiers.new('dec', 'DECIMATE'); dm.decimate_type = 'COLLAPSE'
dm.ratio = TARGET / tris_now; dm.use_collapse_triangulate = True
dm.vertex_group = 'keep'; dm.vertex_group_factor = float(os.environ.get('OT_VGF', '6'))
bpy.ops.object.modifier_apply(modifier='dec')
bm = bmesh.new(); bm.from_mesh(lo.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
# limb tubes: a straight tube decimates to a few long triangles (no error along it), which cannot bend.
# So the arm (sleeve cuff to glove) and the leg (shorts hem to shoe) are cut out and rebuilt as clean 8-sided tubes,
# denser at the elbow and knee; each ring is ray-cast onto the voxel surface, so the shape is the Tripo shape.
from mathutils.bvhtree import BVHTree
SURF = BVHTree.FromBMesh(VOXBM)
SIDES = 8
def tube(bm, axis, a0, a1, ring_pos, sel, centre_of, side_dirs, cutsel=None):
    cutsel = cutsel or sel
    """cut the mesh at axis=a0 and a1 inside sel, remove what is between, bridge with rings at ring_pos"""
    for a in (a0, a1):
        fs = [f for f in bm.faces if all(cutsel(v.co) for v in f.verts)]
        no = [0, 0, 0]; no[axis] = 1; co = [0, 0, 0]; co[axis] = a
        bmesh.ops.bisect_plane(bm, geom=fs + list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}), plane_co=co, plane_no=no)
    lo_, hi_ = min(a0, a1), max(a0, a1)
    kill = [f for f in bm.faces if all(sel(v.co) for v in f.verts) and lo_ - 1e-6 <= f.calc_center_median()[axis] <= hi_ + 1e-6]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bnd = [e for e in bm.edges if e.is_boundary]
    ends = {a: [e for e in bnd if all(abs(v.co[axis] - a) < 1e-4 for v in e.verts)] for a in (a0, a1)}
    rings_v = []
    for a in ring_pos:
        c = centre_of(a); r = []
        for k in range(SIDES):
            th = 2 * math.pi * k / SIDES
            d = side_dirs[0] * math.cos(th) + side_dirs[1] * math.sin(th)
            far = c + d * 0.06
            hit = SURF.ray_cast(far, -d, 0.06)
            p = hit[0] if hit[0] is not None else c + d * 0.012
            r.append(bm.verts.new(p))
        rings_v.append(r)
    for r0, r1 in zip(rings_v[:-1], rings_v[1:]):
        for k in range(SIDES):
            bm.faces.new((r0[k], r0[(k + 1) % SIDES], r1[(k + 1) % SIDES], r1[k]))
    bm.edges.ensure_lookup_table()
    ring_edges = lambda r: [bm.edges.get((r[k], r[(k + 1) % SIDES])) for k in range(SIDES)]
    bmesh.ops.bridge_loops(bm, edges=ends[a0] + ring_edges(rings_v[0]))
    bmesh.ops.bridge_loops(bm, edges=ring_edges(rings_v[-1]) + ends[a1])
    return len(ends[a0]), len(ends[a1])
VX = Vector((1, 0, 0)); VY = Vector((0, 1, 0)); VZ = Vector((0, 0, 1))
def slab_centre(axis, a, keep):
    q = VOXP[(np.abs(VOXP[:, axis] - a) < 0.002) & keep]
    return Vector(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2))
R = lambda lo_, hi_, st: [float(x) for x in np.arange(lo_, hi_ - 1e-9, st)]
arm_x = [0.183, 0.194] + R(0.203, 0.250, 0.008) + R(0.262, 0.336, 0.0145)
for sg in (1, -1):
    sel = lambda c, sg=sg: sg * c.x > 0.16 and c.z > 0.66 and sg * c.x < 0.36
    cut = lambda c, sg=sg: sg * c.x > 0.13 and c.z > 0.64
    keep = (sg * VOXP[:, 0] > 0.16) & (VOXP[:, 2] > 0.68) & (VOXP[:, 2] < 0.78)
    n = tube(bm, 0, sg * 0.172, sg * 0.345, [sg * x for x in arm_x], sel, lambda a, keep=keep: slab_centre(0, a, keep), (VY, VZ * sg), cut)
    print('OT arm tube', sg, 'boundary edges', n)
leg_z = R(0.118, 0.20, 0.0135) + R(0.205, 0.276, 0.0095)
for sg in (1, -1):
    sel = lambda c, sg=sg: sg * (c.x - 0.006) > 0.0 and 0.09 < c.z < 0.31 and abs(c.x) < 0.13 and c.y < -0.012
    keep = (sg * (VOXP[:, 0] - 0.006) > 0.0) & (np.abs(VOXP[:, 0]) < 0.13) & (VOXP[:, 1] < -0.012)
    cut = lambda c, sg=sg: sg * (c.x - 0.006) > 0.0 and 0.0 < c.z < 0.36 and abs(c.x) < 0.13 and c.y < -0.012
    n = tube(bm, 2, 0.285, 0.105, list(reversed(leg_z)), sel, lambda a, keep=keep: slab_centre(2, a, keep), (VX * sg, VY), cut)
    print('OT leg tube', sg, 'boundary edges', n)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(lo.data); bm.free()
lo.vertex_groups.clear()
for p in lo.data.polygons: p.use_smooth = True
tris = len(lo.data.polygons)
P = np.empty(len(lo.data.vertices) * 3); lo.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
cen = np.array([np.mean([P[v] for v in p.vertices], axis=0) for p in lo.data.polygons])
ax = np.abs(cen[:, 0])
reg = {'head': cen[:, 2] > 0.765, 'hands': (ax > 0.345) & (cen[:, 2] > 0.65), 'arms': (ax > 0.09) & (ax <= 0.345) & (cen[:, 2] > 0.66),
       'tail': (cen[:, 1] > 0.01) & (cen[:, 2] < 0.62) & (ax < 0.06), 'shoes': cen[:, 2] < 0.10}
print('OT low tris', tris, {k: int(v.sum()) for k, v in reg.items()}, round(time.time() - t0), 's')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WD, 'ot_mesh.blend'))

# looks: flat-shaded low, front and side
sc = bpy.context.scene
hi.hide_render = True
for p in lo.data.polygons: p.use_smooth = False
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
sc.render.resolution_x = 900; sc.render.resolution_y = 1000
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.05
for nm, loc in (('front', (0, -3, 0.5)), ('side', (3, 0, 0.5)), ('back', (0, 3, 0.5))):
    cam.location = loc; cam.rotation_euler = (Vector((0, 0, 0.5)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(WD, f'low_{nm}.png'); bpy.ops.render.render(write_still=True)
cam.data.ortho_scale = 0.3
for nm, loc, tg in (('head', (0, -3, 0.87), (0, 0, 0.87)), ('handL', (0.4, -3, 0.73), (0.4, 0, 0.73)), ('headside', (3, -0.06, 0.87), (0, -0.06, 0.87))):
    cam.location = loc; cam.rotation_euler = (Vector(tg) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(WD, f'low_{nm}.png'); bpy.ops.render.render(write_still=True)
print('OT_MESH_DONE', round(time.time() - t0), 's')
