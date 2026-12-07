# ot_zfix.py - Ollie (otter) step 5b: skin folds that z-fight in the asset-qa poses, pushed apart in the bind mesh.
#   blender -b --factory-startup -P ot_zfix.py -- <otter-ride.plain.tmp.glb> <otter-dec.glb> <WD>
#   (rewrites WD/ot_body.npz + ot_body.json)
# plain = ot_pack.mjs's file before gltfpack (OT_KEEP_PLAIN=1): its body vertices are ot_body's, in order.
# dec   = the packed file decoded (decode.mjs): what asset-qa sees (quantized positions).
# Both are posed as ot_assetqa.py does (stand@0, ready@30, pedal@13); in each, the body's own same-facing triangles
# closer than 1 mm whose areas overlap are found (qa_check's z-fight test: at the shoulders, where the skin folds over
# itself with the arms down). The packed file's finds are mapped to the plain mesh by the posed triangle centre. Of each
# pair the lower layer (along the upper one's normal) is pushed PUSH into the body along its bind normals: both layers
# belong to the same bones, so the fold keeps that order in every pose.
# Prints ZFIX <n vertices moved>; 0 = nothing to do (then run.sh does not rerun the clips).
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_pose

plain, dec, WD = sys.argv[sys.argv.index('--') + 1:][:3]
EPS = 0.001; PUSH = 0.0015
POSES = (('stand', 0), ('ready', 30), ('pedal', 13))
sc = bpy.context.scene
sc.render.fps = 30


def _load(f):
    for o in list(sc.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=f)
    return [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]


def _pip(q, a, b, c, n):
    for p0, p1 in ((a, b), (b, c), (c, a)):
        if (p1 - p0).cross(q - p0).dot(n) < -1e-9:
            return False
    return True


def _posed(body, clip, frame):
    rd_pose.set_action(sc, clip); sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get(); me = body.evaluated_get(dg).to_mesh()
    V = [body.matrix_world @ v.co for v in me.vertices]; me.calc_loop_triangles()
    T = [tuple(t.vertices) for t in me.loop_triangles]
    body.evaluated_get(dg).to_mesh_clear()
    return V, T


def _lower(V, T):
    """the lower layer of every same-facing overlapping pair: their centres"""
    S = [set(t) for t in T]; N = [((V[t[1]] - V[t[0]]).cross(V[t[2]] - V[t[0]])) for t in T]
    bvh = BVHTree.FromPolygons(V, T, epsilon=0.0); out = set()
    for ti, t in enumerate(T):
        if N[ti].length < 1e-12:
            continue
        n = N[ti].normalized(); a, b, c = (V[i] for i in t); cen = (a + b + c) / 3
        for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
            for _, _, tj, _ in bvh.find_nearest_range(p, EPS):
                if tj is None or tj == ti or S[ti] & S[tj] or N[tj].length < 1e-12:
                    continue
                n2 = N[tj].normalized()
                if n.dot(n2) < 0.999:
                    continue
                a2, b2, c2 = (V[i] for i in T[tj])
                if not _pip(p - n2 * n2.dot(p - a2), a2, b2, c2, n2):
                    continue
                cj = sum((V[i] for i in T[tj]), Vector()) / 3
                out.add(ti if (cj - cen).dot(n) >= 0 else tj)
    return [tuple((sum((V[i] for i in T[k]), Vector()) / 3)[:]) for k in out]


# the packed file's finds (centres, per pose)
bd = _load(dec)
cen_dec = {cf: _lower(*_posed(bd, *cf)) for cf in POSES}
# the plain file: its own finds, and the packed ones mapped by centre
bp = _load(plain)
d = np.load(os.path.join(WD, 'ot_body.npz'))
pos = d['pos'].copy(); nor = d['nor']
assert len(pos) == len(bp.data.vertices), 'not the plain (pre-gltfpack) file of this ot_body'
lv = set(); n_low = 0
for cf in POSES:
    V, T = _posed(bp, *cf)
    C = [sum((V[i] for i in t), Vector()) / 3 for t in T]
    kd = KDTree(len(C))
    for i, c in enumerate(C):
        kd.insert(c, i)
    kd.balance()
    for c in _lower(V, T) + cen_dec[cf]:
        _, k, dd = kd.find(Vector(c))
        if dd < 0.001:
            lv.update(T[k]); n_low += 1
moved = 0
if lv:
    # every split copy at the same bind position moves
    kp = KDTree(len(pos))
    for i, p in enumerate(pos):
        kp.insert(Vector(p), i)
    kp.balance()
    hit = set()
    for vi in lv:
        hit.update(j for _, j, _ in kp.find_range(Vector(pos[vi]), 1e-6))
    for i in sorted(hit):
        pos[i] = pos[i] - nor[i] * PUSH; moved += 1
    np.savez(os.path.join(WD, 'ot_body.npz'), **{k: (pos if k == 'pos' else d[k]) for k in d.files})
    js = json.load(open(os.path.join(WD, 'ot_body.json')))
    js['pos'] = pos.round(6).tolist()
    json.dump(js, open(os.path.join(WD, 'ot_body.json'), 'w'))
print('ZFIX', moved, 'vertices moved', PUSH * 1000, 'mm from', n_low, 'lower layers')
