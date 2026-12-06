# zf_find.py: z-fighting pairs of the skinned body in some posed frames (qa_check.py's test, 1 mm), with the triangle indices.
#   blender -b --factory-startup -P zf_find.py -- <decoded ride.glb>
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=a[0])
body = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]
for clip, fr in (('stand', 0), ('ready', 30), ('pedal', 12), ('ready', 0), ('pump', 15), ('tuck', 15)):
    act = bpy.data.actions[clip]
    for o in sc.objects:
        ad = o.animation_data
        if not ad: continue
        sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
        ad.action = act if sl else None
        if sl: ad.action_slot = sl[0]
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
    me = body.evaluated_get(dg).to_mesh(); mw = body.matrix_world
    V = [mw @ v.co for v in me.vertices]; T = [tuple(p.vertices) for p in me.polygons]
    bvh = BVHTree.FromPolygons(V, T, epsilon=0.0)
    def nrm(t):
        a_, b_, c_ = (V[i] for i in t); n = (b_ - a_).cross(c_ - a_); return n.normalized() if n.length > 1e-12 else Vector()
    N = [nrm(t) for t in T]; S = [set(t) for t in T]
    def inside(p, a_, b_, c_, n):
        return all((v - u).cross(p - u).dot(n) >= -1e-9 for u, v in ((a_, b_), (b_, c_), (c_, a_)))
    pairs = set()
    for ti, t in enumerate(T):
        n = N[ti]
        if n.length < 0.5: continue
        a_, b_, c_ = (V[i] for i in t); cen = (a_ + b_ + c_) / 3
        for p in (cen, cen.lerp(a_, .6), cen.lerp(b_, .6), cen.lerp(c_, .6)):
            for _, _, tj, _ in bvh.find_nearest_range(p, 0.001):
                if tj is None or tj == ti or S[ti] & S[tj]: continue
                d = n.dot(N[tj])
                if d < 0.999: continue
                a2, b2, c2 = (V[i] for i in T[tj]); q = p - N[tj] * N[tj].dot(p - a2)
                if inside(q, a2, b2, c2, N[tj]): pairs.add((min(ti, tj), max(ti, tj)))
    print('ZF', clip, fr, sorted(pairs), [(tuple(round(x, 3) for x in (sum((V[k] for k in T[i]), Vector()) / 3))) for i, j in sorted(pairs)])
    body.evaluated_get(dg).to_mesh_clear()
