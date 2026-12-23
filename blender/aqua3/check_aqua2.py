# check_aqua2.py - does the longer map match the plan?   blender -b --factory-startup -P check_aqua2.py -- <old map> <new map>
import bpy, bmesh, sys, os, math
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from course import *
a = sys.argv[sys.argv.index('--') + 1:]; K = Course(); D = Vector((math.cos(TH), -math.sin(TH), 0)); N = Vector((-D.y, D.x, 0)); SH = D * ADD
CUT = [Vector((K.route(u)[0], -K.route(u)[1], 0)) for u in K.cuts]
def load(p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); r = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        assert o.matrix_world.translation.length < 1e-6 and o.parent is None, o.name
        cl = o.data.color_attributes.active_color; r[o.name] = ([v.co.copy() for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons], [tuple(cl.data[q.loop_start].color_srgb)[:3] for q in o.data.polygons] if cl else None)
    return r, [m.name for m in bpy.data.materials]
old, m0 = load(a[0]); new, m1 = load(a[1])
print('NODES', sorted(old) == sorted(new), len(new), 'materials', m0, m1, 'tris', sum(len(v[1]) for v in old.values()), '->', sum(len(v[1]) for v in new.values()))
# 1. every old vertex stands where the plan puts it: west unchanged, east + 50 m along -4 deg
worst = {}
for nm, (V, F, _) in old.items():
    kd = KDTree(len(new[nm][0])); [kd.insert(v, i) for i, v in enumerate(new[nm][0])]; kd.balance(); miss = 0; mx = 0
    P = CUT[0]; one = {'Breakwater', 'Coral garden', 'Coral Key', 'Golden wings', 'Landing lanes 2', 'Landing lanes 3'}; zero = {'Fox waterfall', 'Landing lanes 1', 'Landing lanes 4', 'Pearl shell', 'Pontoon', 'Shell Cove', 'Shipwreck'}
    for v in V:
        P = CUT[0] if v.y > 0 else CUT[1]; c = [v, v + SH]; c = c[1:] if nm in one else c[:1] if nm in zero else c if abs((v - P).dot(D)) < 6 else [c[(v - P).dot(D) > 0]]
        d = min(kd.find(x)[2] for x in c)
        if d > .003: miss += 1
        else: mx = max(mx, d)
    worst[nm] = (miss, round(mx, 5))
print('OLD VERTS not found at their place (ramps: the chevrons and the hidden deck are meant to go):', {k: v for k, v in worst.items() if v[0]}, 'largest offset of the others %.4f m' % max(v[1] for v in worst.values()))
# 2. the water along the new lap: half widths from the river's middle, heights
V, F, _ = new['Lagoon water']; bv = BVHTree.FromPolygons(V, F)
def water(u, side):
    x, z = K.route2(u, side); h = bv.ray_cast(Vector((x, -z, 5)), Vector((0, 0, -1)), 10); return None if h[0] is None else h[0].z
def half(u, s):
    q = 0.0
    while q < 14 and water(u, s * (q + .05)) is not None: q += .05
    return q
gap = lambda u: any(K.new(K.lift(i)) - .3 < u < K.new(K.land(i)) + .3 for i in range(4))
A, B = K.cuts; hs = {}; z = []
for k in range(int(K.L2)):
    u = float(k)
    if gap(u): continue
    hs[u] = (half(u, 1), half(u, -1)); z += [w for w in (water(u, q) for q in (-4, 0, 4)) if w is not None]
print('WATER half width min over the lap: left %.2f right %.2f; heights %.3f..%.3f' % (min(v[0] for v in hs.values()), min(v[1] for v in hs.values()), min(z), max(z)))
for nm, u0 in (('A', A), ('B', B + ADD)):
    S_ = [(u, v) for u, v in hs.items() if u0 < u < u0 + ADD]; print('  new straight', nm, 'u %.2f..%.2f' % (u0, u0 + ADD), 'left %.2f..%.2f right %.2f..%.2f' % (min(v[0] for _, v in S_), max(v[0] for _, v in S_), min(v[1] for _, v in S_), max(v[1] for _, v in S_)))
# 3. nothing in the riders' way on the new straights (solid things over the water inside +-5.1 m, up to 6 m high)
for nm, obj, u0 in (('A', 'East Palms', A), ('B', 'Sunset Bay', B + ADD)):
    V, F, _ = new[obj]; hit = []; near = 99
    for v in V:
        for i, P in enumerate(CUT):
            if (P.y > 0) != (v.y > 0) : continue
            t, q = (v - P).dot(D), (v - P).dot(N)
            if 0 <= t <= ADD and v.z > .03:
                near = min(near, abs(q))
                if abs(q) < 4.6: hit.append((round(t, 1), round(q, 1), round(v.z, 1)))
    print('  closest thing to the middle of straight', nm, '%.2f m' % near, 'inside 4.6 m:', hit[:6])
# 4. the ramps' tracks: colour and height under each lane (the ride's line is 0.27 m over his curve)
def near(c): return min((('magenta', (232, 79, 181)), ('gold', (255, 201, 40)), ('blue', (47, 107, 255)), ('white', (255, 255, 255))), key=lambda k: sum((x * 255 - y) ** 2 for x, y in zip(c, k[1])))[0]
for i, nm in enumerate(('Pontoon', 'Breakwater', 'Golden wings', 'Pearl shell')):
    V, F, Cc = new[nm]; bv = BVHTree.FromPolygons(V, F); u1 = K.new(K.lift(i)); row = {}; off = []
    for lane, side in (('left', 6.15), ('mid', 0), ('right', -6.15)):
        for f in (.12, .2, .5, .7, .9, .99):
            u = u1 - RUN[i] * (1 - f); x, zz = K.route2(u, side); h = bv.ray_cast(Vector((x, -zz, 9)), Vector((0, 0, -1)), 12); off.append(h[0].z - LIPS[i] * f * f); row.setdefault(lane, []).append(near(Cc[h[2]]))
    print('RAMP', i + 1, nm, 'track over his curve %.3f..%.3f' % (min(off), max(off)), {k: v[0] + (' + white shape' if 'white' in v else '') for k, v in row.items()})
print('CHECK_DONE')
