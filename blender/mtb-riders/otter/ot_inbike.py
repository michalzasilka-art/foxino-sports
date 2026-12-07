# ot_inbike.py - body / bike interpenetration on EVERY frame of every clip, both ways (Blender 5.2, headless):
#   blender -b --factory-startup -P ot_inbike.py -- <decoded ride glb> <out.json> [clip,clip...]
# rd_qa_run.py checks every 6th frame and only bike vertices in the body; this checks all integer frames and:
#  bike_in_body : bike vertices inside the skinned body (nearest body face behind them, confirmed by ray parity on 2 of 3
#                 rays), depth = distance to the body surface. Per bike part and body region (that face's leading bone).
#  body_in_bike : body vertices inside a bike part (the same test against the part's own mesh), depth = distance to the
#                 part's surface. Per bike part and per body region (the vertex's leading bone).
# A hit must be deeper than 1 mm to count. Out: per clip, per part, the worst depth (mm) and its frame (30 fps = the keys).
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_pose, rd_qa

a = sys.argv[sys.argv.index('--') + 1:]
glb, out = a[0], a[1]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30          # the clips' keys are at 30 fps: frame = key
bpy.ops.import_scene.gltf(filepath=glb)
body = rd_qa.body_obj(sc)
parts = {o.parent.name if o.parent else o.name: o for o in rd_qa.bike_meshes(sc)}
VG = {g.index: g.name.replace('mixamorig:', '') for g in body.vertex_groups}
lead = [VG[max(v.groups, key=lambda g: g.weight).group] if v.groups else '?' for v in body.data.vertices]
DIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
TOL = 0.001

def parity(tree, p):
    odd = 0
    for d in DIRS:
        o2 = p.copy(); hits = 0
        for _ in range(32):
            h = tree.ray_cast(o2, d, 3.0)
            if h[0] is None: break
            hits += 1; o2 = h[0] + d * 1e-5
        odd += hits % 2
    return odd >= 2

def inside(tree, pts, maxd=0.04):
    """worst depth of pts inside the closed mesh of tree (the index of that point, the face it is nearest)"""
    best = (0.0, -1, -1)
    for i, p in enumerate(pts):
        loc, nor, idx, dist = tree.find_nearest(p, maxd)
        if loc is None or dist <= TOL or (p - loc).dot(nor) >= 0 or dist <= best[0]: continue
        if parity(tree, p): best = (dist, i, idx)
    return best

# the bike parts' meshes (static; their nodes move: the trees are built in world space every frame, the meshes are
# quantized so their local units are not metres)
PT = {pn: ([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for pn, o in parts.items()}

res = {'file': glb, 'tol_mm': TOL * 1000, 'clips': {}}
ONLY = a[2].split(',') if len(a) > 2 else None
for an in [x.name for x in bpy.data.actions]:
    if ONLY and an not in ONLY: continue
    rd_pose.set_action(sc, an); act = bpy.data.actions[an]
    f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
    worst = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        e = body.evaluated_get(dg); me = e.to_mesh()
        bw = [body.matrix_world @ v.co for v in me.vertices]; bp = [tuple(p.vertices) for p in me.polygons]
        e.to_mesh_clear()
        btree = BVHTree.FromPolygons(bw, bp)
        for pn, o in parts.items():
            Mw = o.matrix_world; pv, pp = PT[pn]; pw = [Mw @ v for v in pv]
            d, i, fi = inside(btree, pw)
            k = 'bike_in_body:' + pn + (':' + lead[bp[fi][0]] if fi >= 0 else '')
            if d > worst.get(k, (0, 0))[0]: worst[k] = (d, f)
            # body vertices in the part
            d, i, _ = inside(BVHTree.FromPolygons(pw, pp), bw)
            if i >= 0:
                k = 'body_in_bike:' + pn + ':' + lead[i]
                if d > worst.get(k, (0, 0))[0]: worst[k] = (d, f)
    res['clips'][an] = {k: [round(v[0] * 1000, 1), v[1]] for k, v in sorted(worst.items(), key=lambda kv: -kv[1][0])}
    print('IB', an, res['clips'][an], flush=True)
allw = {}
for cn, c in res['clips'].items():
    for k, (d, f) in c.items():
        if d > allw.get(k, [0])[0]: allw[k] = [d, cn, f]
res['worst'] = dict(sorted(allw.items(), key=lambda kv: -kv[1][0]))
json.dump(res, open(out, 'w'), indent=1)
print('IB_WORST', res['worst'])
print('IB_DONE')
