"""checks of an unpacked GLB: blender-asset-qa on every mesh, and rays from everywhere a camera can be: the first thing they meet must show its front (three.js draws no backs).
    blender -b --factory-startup -P hk_check.py -- <file-full.glb> [part of a name]"""
import itertools
import json
import os
import random
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')]
sys.dont_write_bytecode = True
import qa_check  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
bpy.context.view_layer.update()
info = json.load(open(a[0].replace('-full.glb', '.json')))
bad = 0
seenmesh = set()
for ob in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
    n = ob.name
    if (len(a) > 1 and a[1] not in n) or ob.data.name in seenmesh:
        continue
    seenmesh.add(ob.data.name)
    meta = info.get(n.split('_LOD')[0], {})
    r = qa_check.run(objects=[n], profile='game', eps=.0008, tol=.09, uv=False)               # (tol: panes, shutters and boards lie 5-9 cm in front of their wall, on purpose)
    e = [str(x)[:260] for x in r['errors'] if 'no UV map' not in str(x)]
    w = [str(x)[:170] for x in r['warnings'] if 'boundary' not in str(x)]
    P = [ob.matrix_world @ v.co for v in ob.data.vertices]
    fam = [ob] if meta.get('hill') else []
    if ob.parent:                                                                             # a part of a tree of nodes: it is seen together with all the others
        if n.rstrip('0123456789').startswith(('Axle_', 'Coupling_')) and not n.endswith(('Axle_0_0', 'Coupling_0')):
            continue
        if n.startswith('Car_'):
            fam = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent]
            T_, F_ = [], []
            for o in fam:
                F_ += [tuple(i + len(T_) for i in p.vertices) for p in o.data.polygons]
                T_ += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
            t = BVHTree.FromPolygons(T_, F_)
        else:
            t = None
    else:
        t = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(p.vertices) for p in ob.data.polygons])
    lo, hi = (V([f(p[i] for p in P) for i in range(3)]) for f in (min, max))
    if fam and ob.parent:
        lo, hi = (V([f(p[i] for p in T_) for i in range(3)]) for f in (min, max))
    c, R, rnd, seen, back, at = (lo + hi) / 2, (hi - lo).length / 2, random.Random(1), 0, 0, {}
    gg = meta.get('ground_at')
    g = meta.get('ground')                                                                    # [height at the origin, slope per metre towards -y (down the hill)], default flat 0
    land = (lambda p: g[0] + g[1] * -p.y) if g else (lambda p: lo.z + .02)
    if gg:
        land = lambda p: gg[max(0, min(14, round((-p.y + 14) / 2)))][max(0, min(14, round((-p.x + 14) / 2)))] + .12
    hill = meta.get('hill')                                                                   # {s: [...], d: [...], z: [[...]]}: the real slope as a mesh: what lies behind it is not seen
    if hill:
        S_, D_ = hill['s'], hill['d']
        hv = [(-d, -s, hill['z'][i][j]) for i, s in enumerate(S_) for j, d in enumerate(D_)]
        hb = BVHTree.FromPolygons(hv, [(i * len(D_) + j, i * len(D_) + j + 1, (i + 1) * len(D_) + j + 1, (i + 1) * len(D_) + j) for i in range(len(S_) - 1) for j in range(len(D_) - 1)])
        land = lambda p: -1e9
    lim = meta.get('from', -.05)                                                              # the lowest direction a lens can have
    cum = list(itertools.accumulate(p.area for p in ob.data.polygons))
    for _ in range(0 if t is None else 120000 if hill else 40000):
        d = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        if d.z < lim:
            continue
        if fam:                                                                               # aimed at the part itself, from outside of the whole
            f = rnd.choices(ob.data.polygons, cum_weights=cum)[0].vertices
            o = P[f[0]].lerp(P[f[1]], rnd.random()).lerp(P[f[2]], rnd.random()) + d * R * 2
        else:
            u = d.orthogonal().normalized()
            o = c + d * R * 2 + (u * rnd.uniform(-1, 1) + d.cross(u) * rnd.uniform(-1, 1)) * R
        h = t.ray_cast(o, -d)
        if h[0] is None or h[0].z < land(h[0]):
            continue
        if hill:
            q = hb.ray_cast(o, -d)
            if q[0] is not None and (q[0] - h[0]).dot(d) > .03:
                continue
            q = hb.ray_cast(h[0] + V((0, 0, 200)), V((0, 0, -1)))
            if q[0] is not None and q[0].z > h[0].z - .02:                                    # it lies in the ground
                continue
        seen += 1
        if h[1].dot(d) < -1e-4:
            back += 1
            k = tuple(round(x * 2) / 2 for x in h[0])
            at[k] = at.get(k, 0) + 1
    if any('z-fight' in x for x in e):                                                         # where?
        me, Q, F = ob.data, P, [tuple(p.vertices) for p in ob.data.polygons]
        bv, out = BVHTree.FromPolygons([tuple(p) for p in Q], F, epsilon=0.0), {}
        nn = [(Q[f[1]] - Q[f[0]]).cross(Q[f[2]] - Q[f[0]]).normalized() for f in F]
        for i, f in enumerate(F):
            cen = (Q[f[0]] + Q[f[1]] + Q[f[2]]) / 3
            for p in (cen, *(cen.lerp(Q[k], .6) for k in f)):
                for _, _, j, _ in bv.find_nearest_range(p, .0008):
                    if j != i and not set(f) & set(F[j]) and nn[i].dot(nn[j]) > .999 and qa_check._point_in_tri(p - nn[j] * nn[j].dot(p - Q[F[j][0]]), *(Q[k] for k in F[j]), nn[j]):
                        k = tuple(round(x, 1) for x in p) + tuple(round(x, 1) for x in nn[i])
                        out[k] = out.get(k, 0) + 1
        print('   COPLANAR (place, normal):', list(out)[:14])
    ok = not e and back <= seen * .006
    bad += not ok
    print('QA', 'PASS' if ok else 'FAIL', n, 'tris', len(ob.data.polygons), 'backs %.2f %%' % (100 * back / max(1, seen)), sorted(at.items(), key=lambda x: -x[1])[:6] if back else '', 'ERR', e, 'WARN', w)
print('QA total', len(seenmesh), 'failed', bad)
