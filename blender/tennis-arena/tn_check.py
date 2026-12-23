"""blender-asset-qa on every mesh of an unpacked GLB, and rays from where a lens can be: the first thing they meet must show its front (three.js draws no backs).
    blender -b --factory-startup -P tn_check.py -- <file-full.glb> [part of a name]
arena: all pieces stand together, rays from inside the bowl and from high above (with the near end, and without it from Foxino's side); single things: from all round"""
import os
import random
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path[:0] = [os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')]
sys.dont_write_bytecode = True
import qa_check  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
bpy.context.view_layer.update()
arena = os.path.basename(a[0]).startswith('arena')
FIX = ('Court', 'Net', 'Wall', 'Stand', 'Roof', 'Trees', 'Hills', 'Poles', 'Garland', 'Snow_', 'Cut')                      # these stand together at their place
obs = sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name)
bad = 0
fixed = lambda n: n.startswith(FIX) or n in ('Snow', 'Snow_LOD1')


def tree(L):
    v, f, who = [], [], []
    for o in L:
        k = len(v)
        v += [tuple(o.matrix_world @ q.co) for q in o.data.vertices]
        f += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
        who += [o.name] * len(o.data.polygons)
    return BVHTree.FromPolygons(v, f), who, v


def rays(t, who, shots, floor=None):
    seen, back, at = 0, 0, {}
    for o, d in shots:
        h = t.ray_cast(o, d)
        if h[0] is None or (floor is not None and h[0].z < floor):
            continue
        seen += 1
        if h[1].dot(d) > 1e-4 and not any(q[1].dot(d) < 0 for q in t.find_nearest_range(h[0], .0085)):      # (thin strips have a front on both sides)
            back += 1
            k = (who[h[2]], *(round(x * 2) / 2 for x in h[0])) if arena else (who[h[2]], *(round(x, 2) for x in h[0]))
            at[k] = at.get(k, 0) + 1
    return seen, back, sorted(at.items(), key=lambda x: -x[1])[:8]


rnd = random.Random(3)
ball = lambda: V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
for ob in obs:
    n = ob.name
    if len(a) > 1 and a[1] not in n:
        continue
    r = qa_check.run(objects=[n], profile='game', eps=.0008 if arena else .0002, tol=.03 if arena else .004, uv=False)
    e = [str(x)[:260] for x in r['errors'] if 'no UV map' not in str(x)]
    w = [str(x)[:170] for x in r['warnings'] if 'boundary' not in str(x)]
    s = (0, 0, [])
    if not (arena and fixed(n)):
        t, who, v = tree([ob])
        lo, hi = (V([f(p[i] for p in v) for i in range(3)]) for f in (min, max))
        c, R = (lo + hi) / 2, (hi - lo).length / 2
        sh = []
        for _ in range(40000):
            d = ball()
            if arena and d.z < -.05:
                continue
            u = d.orthogonal().normalized()
            sh.append((c + d * R * 2 + (u * rnd.uniform(-1, 1) + d.cross(u) * rnd.uniform(-1, 1)) * R, -d))
        s = rays(t, who, sh, lo.z + .015 if arena else None)
    if n.startswith(('Hills', 'Snow')) and 'man' not in n:                 # two rows of hills, single cushions: apart on purpose
        e = [x for x in e if 'floating' not in x]
    if n == 'Screen':
        s = (1, 0, [])                                              # one face, it lies in its frame
    ok = not e and s[1] <= s[0] * .006
    bad += not ok
    print('QA', 'PASS' if ok else 'FAIL', n, 'tris', len(ob.data.polygons), 'backs %.2f %%' % (100 * s[1] / max(1, s[0])), s[2] if s[1] else '', 'ERR', e, 'WARN', w)
if arena and len(a) < 2:
    for lod in ('', '_LOD1'):
        for near in (1, 0):
            L = [o for o in obs if fixed(o.name) and (o.name.endswith('_LOD1') if lod else 'LOD' not in o.name) and ('Near' not in o.name if not near else 'Cut' not in o.name)]
            t, who, _ = tree(L)
            sh = []
            for i in range(120000):
                if near:
                    p = V((rnd.uniform(-4, 4), rnd.uniform(-9.5, 9.5), rnd.uniform(.15, 9))) if i % 3 else V((rnd.uniform(-10, 10), rnd.uniform(-16, 16), rnd.uniform(9, 20)))
                    d = ball()
                else:                                                # camera 1 and a good bit round it
                    p = V((rnd.uniform(-3, 3), rnd.uniform(-19, -14), rnd.uniform(1.6, 4)))
                    d = V((rnd.uniform(-.65, .65), 1, rnd.uniform(-.6, .4))).normalized()
                sh.append((p, d))
            s = rays(t, who, sh)
            ok = s[1] <= s[0] * .001
            bad += not ok
            print('RAYS', 'PASS' if ok else 'FAIL', 'whole arena' + lod, 'with' if near else 'without', 'the near end', s[0], 'seen, backs', s[1], s[2])
print('QA total failed', bad)
