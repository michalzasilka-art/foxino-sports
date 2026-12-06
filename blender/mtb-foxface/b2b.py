# b2b.py: where are asset-qa's back-to-back pairs and duplicate verts (same tests as qa_check.py), for one object
import bpy, sys
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_point_tri
nm = sys.argv[sys.argv.index('--') + 1]
o = bpy.data.objects[nm]; dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh()
V = [o.matrix_world @ v.co for v in me.vertices]; me.calc_loop_triangles()
T = [tuple(t.vertices) for t in me.loop_triangles]; P = [t.polygon_index for t in me.loop_triangles]
N = [(V[b] - V[a]).cross(V[c] - V[a]).normalized() for a, b, c in T]
bvh = BVHTree.FromPolygons(V, T, epsilon=0.0); S = [set(t) for t in T]; out = set()
for ti, t in enumerate(T):
    a, b, c = (V[i] for i in t); n = N[ti]
    if n.length < 0.5: continue
    cen = (a + b + c) / 3
    for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
        for _, _, tj, _ in bvh.find_nearest_range(p, 0.001):
            if tj is None or tj == ti or S[ti] & S[tj]: continue
            d = n.dot(N[tj])
            if abs(d) < 0.999: continue
            a2, b2, c2 = (V[i] for i in T[tj]); q = p - N[tj] * N[tj].dot(p - a2)
            if intersect_point_tri(q, a2, b2, c2) is not None: out.add((min(ti, tj), max(ti, tj), 'zf' if d > 0 else 'b2b'))
for i, j, k in sorted(out): print('PAIR', k, 'faces', P[i], P[j], 'verts', T[i], T[j], 'at', tuple(round(x, 4) for x in (V[T[i][0]])))
kd = KDTree(len(V))
for i, v in enumerate(V): kd.insert(v, i)
kd.balance()
for i, v in enumerate(V):
    r = kd.find_range(v, 1e-5)
    if len(r) > 1 and i == min(x[1] for x in r): print('DUP', [x[1] for x in r], tuple(round(x, 4) for x in v))
