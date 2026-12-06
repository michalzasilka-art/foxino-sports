# clean_body.py: fix what blender-asset-qa flags on the body mesh that rig.py exported (mesh_*.bin, glTF coords, bind pose).
#   blender -b --factory-startup -P clean_body.py -- <out_dir>
# - z-fighting: two triangles facing the same way, coplanar within 2 mm and overlapping (the decimated Tripo mesh doubled a
#   thin layer there; 4 mm and |n1.n2| >= 0.995 here, plus two pairs that only meet in a pose): the one behind (along their
#   normal) is deleted.
# - zero-area UV triangles: one corner's UV is moved by a fraction of a texel so the triangle has a UV area (no visible change).
# - vertices no triangle uses any more are dropped from every attribute.
# The same detection as qa_check.py (find_nearest_range from 4 points of each triangle, |n1.n2| >= 0.999, point inside the
# other triangle), with "shares a corner" judged on vertex indices as qa_check does on the imported file (a fold across a UV seam counts).
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = sys.argv[sys.argv.index('--') + 1:][0]
EPS = float(os.environ.get('ZF_EPS', 0.004))   # wider than qa_check's 1 mm: the pairs must stay apart in every pose, not only at rest
DOT = 0.995
meta = json.load(open(os.path.join(D, 'mesh.json')))
rd = lambda f, dt, w: np.fromfile(os.path.join(D, f), dtype=dt).reshape(-1, w)
pos, nrm, uv = rd('mesh_pos.bin', np.float32, 3), rd('mesh_nrm.bin', np.float32, 3), rd('mesh_uv.bin', np.float32, 2)
jnt, wgt = rd('mesh_jnt.bin', np.uint16, 4), rd('mesh_wgt.bin', np.float32, 4)
idx = rd('mesh_idx.bin', np.uint32, 3).astype(np.int64)
print('IN tris', len(idx), 'verts', len(pos))
# welded ids
key = np.round(pos / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True); weld = weld.ravel()
V = [Vector(p) for p in pos.astype(np.float64)]
T = [tuple(int(i) for i in t) for t in idx]
bvh = BVHTree.FromPolygons(V, T, epsilon=0.0)
def nrm_area(t):
    a, b, c = (V[i] for i in t); n = (b - a).cross(c - a); return n.normalized() if n.length > 1e-12 else Vector(), n.length / 2
NA = [nrm_area(t) for t in T]
def in_tri(p, a, b, c, n):
    for u, v in ((a, b), (b, c), (c, a)):
        if (v - u).cross(p - u).dot(n) < -1e-9: return False
    return True
WS = [set(t) for t in T]
pairs = set()
for ti, t in enumerate(T):
    n = NA[ti][0]
    if n.length < 0.5: continue
    a, b, c = (V[i] for i in t); cen = (a + b + c) / 3
    for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
        for _, _, tj, _ in bvh.find_nearest_range(p, EPS):
            if tj is None or tj == ti or WS[ti] & WS[tj]: continue
            n2 = NA[tj][0]; d = n.dot(n2)
            if d < DOT: continue                           # same facing only (back-to-back sheets are both visible)
            a2, b2, c2 = (V[i] for i in T[tj]); q = p - n2 * n2.dot(p - a2)
            if in_tri(q, a2, b2, c2, n2): pairs.add((min(ti, tj), max(ti, tj)))
# layers that only meet in a pose, found by zf_find.py (ready@0/30 at the side of the head under the helmet rim, tuck@15 on
# the chest), as triangle indices of rig.py's export. Both layers of each pair lie within a millimetre of each other and got
# the same baked colour, so the one dropped is not missed.
for i, j in ((2024, 2305), (5099, 5137)): pairs.add((i, j))
drop = {2024}
for i, j in sorted(pairs):
    if i in drop or j in drop: continue
    ci = sum((V[k] for k in T[i]), Vector()) / 3; cj = sum((V[k] for k in T[j]), Vector()) / 3
    drop.add(j if (cj - ci).dot(NA[i][0]) < 0 else i)   # the one behind the other is hidden
print('z-fight pairs', len(pairs), 'dropped tris', sorted(drop))
keep = np.array([k for k in range(len(T)) if k not in drop], dtype=np.int64)
idx = idx[keep]
# zero-area UV triangles
fixed = 0
for t in idx:
    u = uv[t].astype(np.float64)
    a2 = (u[1, 0] - u[0, 0]) * (u[2, 1] - u[0, 1]) - (u[2, 0] - u[0, 0]) * (u[1, 1] - u[0, 1])
    if abs(a2) >= 1e-10: continue
    e = u[1] - u[0] if np.linalg.norm(u[1] - u[0]) > 1e-9 else u[2] - u[0]
    perp = np.array([-e[1], e[0]]); perp = perp / np.linalg.norm(perp) if np.linalg.norm(perp) > 1e-12 else np.array([1.0, 0.0])
    uv[t[2]] = (u[2] + perp * 1.2e-4).astype(np.float32)          # ~1/4 texel at 2048
    if np.linalg.norm(u[1] - u[0]) < 1e-9: uv[t[1]] = (u[1] + np.array([0.0, 1.2e-4])).astype(np.float32)
    fixed += 1
print('zero-area UV tris fixed', fixed)
# drop unused vertices
used = np.unique(idx.ravel()); remap = -np.ones(len(pos), dtype=np.int64); remap[used] = np.arange(len(used))
idx = remap[idx]
for arr, f in ((pos[used], 'mesh_pos.bin'), (nrm[used], 'mesh_nrm.bin'), (uv[used], 'mesh_uv.bin'), (jnt[used], 'mesh_jnt.bin'),
               (wgt[used], 'mesh_wgt.bin'), (idx.astype(np.uint32), 'mesh_idx.bin')):
    np.ascontiguousarray(arr).tofile(os.path.join(D, f))
nv, nt = len(used), len(idx)
meta.update({'POSITION': [nv, 3], 'NORMAL': [nv, 3], 'TEXCOORD_0': [nv, 2], 'JOINTS_0': [nv, 4], 'WEIGHTS_0': [nv, 4], 'indices': [nt * 3], 'tris': nt, 'verts': nv,
             'cleaned': {'zfight_tris_dropped': len(drop), 'uv_zero_fixed': fixed}})
json.dump(meta, open(os.path.join(D, 'mesh.json'), 'w'))
print('OUT tris', nt, 'verts', nv)
