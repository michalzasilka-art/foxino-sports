"""Checks on the finished models:  blender -b --factory-startup -P set_qa.py -- <folder with *-full.glb> gear board camp summit
1 the asset check on every piece; 2 rays at every piece from 26 sides; 3 camp and summit put together, seen from the places of the game's cameras.
A back side seen first = inside-out or a hole; two fronts closer than 1.2 mm = they would flicker."""
import itertools
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
D, *GR = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts'))
import qa_check
SKIP = ('open', 'resting on ground', 'duplicate verts', 'enclosed', 'boundary', 'non-manifold', 'floating', 'detached', 'island', 'loose part')
LOOSE = ('Break', 'IceBreak', 'IceChunk', 'Stone', 'Knot', 'IceTool', 'Quickdraw', 'Chalk')                              # can be seen from behind; all others hang on the wall: their front is -y
OPEN = ('Top', 'Clouds', 'Peaks', 'Sun', 'Flag_Top', 'Flag_Side', 'Horn')                                           # open on purpose: judged only from the game's cameras
EYES = dict(                                                                                                           # X, up, d  ->  X, up, d
    camp=[(0, 1.7, 7.5, 0, 1.5, 0), (-2.5, 1.2, 6, -6, 1, 1), (2.5, 1.2, 6, 6, 1, 1), (0, 3.5, 8, 0, 3, 0), (-1, .7, 5, -4, .7, 1), (1.5, 2.2, 5.2, 0, .6, 1.2), (6, 1.5, 6.5, 3, .8, 1.5), (-6, 1.5, 6.5, -3, .8, 1.5), (0, 5.5, 7, 0, .5, 1.5)],
    summit=[(.38, 2.1, 4.2, 2.28, 2.1, -5.6), (.1, 7.15, -12.1, -.5, 3.65, -2.8), (0, 3.1, -10.4, 0, 1.2, -3), (.38, 2.1, 4.2, -3, 2.1, -5.6), (2.5, 1.8, .5, 3.5, 1.2, -7), (0, 1.6, -7, 0, .8, -3), (-1.5, 2.4, 1.0, .5, .8, -3), (1.5, 1.7, -8, 3.6, 1.6, -7.5)])


def rays(name, P, eyes, n, spread=.8, own=None, names=None):
    VV, FF, OW, c = [], [], [], 0
    for i, (V, F) in enumerate(P):
        VV.append(V), FF.append(F + c), OW.append(np.full(len(F), i))
        c += len(V)
    VV, FF, OW = np.concatenate(VV), np.concatenate(FF), np.concatenate(OW)
    B = BVHTree.FromPolygons([tuple(v) for v in VV], [tuple(map(int, f)) for f in FF], epsilon=0)
    R, back, flick, tot = random.Random(3), {}, {}, 0
    for e, t0, sp in eyes:
        f = (t0 - e).normalized()
        r = f.cross(V3((0, 0, 1)) if abs(f.z) < .95 else V3((0, 1, 0))).normalized()
        u = r.cross(f)
        for _ in range(n):
            d = (f + r * R.uniform(-sp, sp) + u * R.uniform(-sp, sp)).normalized()
            p, nn, i, t = B.ray_cast(e, d)
            if i is None:
                continue
            tot += 1
            k = names[OW[i]]
            if nn.dot(d) > .02:
                a = back.setdefault(k, [0, None])
                a[0], a[1] = a[0] + 1, tuple(round(c, 2) for c in p)
            elif t > .02:
                p2, n2, j, t2 = B.ray_cast(p + d * 1e-5, d)
                c = -nn.dot(d)
                if j is not None and j != i and t2 * c < .0012 and n2.dot(nn) > .9:
                    a = flick.setdefault((k, names[OW[j]]), [0, 9, None])
                    a[0] += 1
                    a[1], a[2] = min(a[1], round(t2 * c * 1000, 2)), tuple(round(c, 2) for c in p)
    if n < 3000:                                                                       # a single ray through a hair-thin seam is no hole
        back = {k: v for k, v in back.items() if v[0] > .004 * tot}
        flick = {k: v for k, v in flick.items() if v[0] > .006 * tot}
    if back or flick or n > 3000:
        print('RAY', name, tot, 'rays | back sides first:', back or 'none', '| too close:', flick or 'none', flush=True)
    return bool(back or flick)


EYES['summit-low'] = EYES['summit']
for g in GR:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(D, g + '-full.glb'))
    bpy.context.view_layer.update()
    OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    P, bad, odd = {}, 0, 0
    for k, o in OB.items():
        o.data.calc_loop_triangles()
        P[k] = (np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]), np.array([t.vertices[:] for t in o.data.loop_triangles]))
    for k in sorted(OB):
        r = qa_check.run(objects=[k], profile='game', eps=.0002, tol=.001, uv=False)
        e, w = r.get('errors', []), [x for x in r.get('warnings', []) if not any(q in str(x).lower() for q in SKIP)]
        if e or w:
            bad += bool(e)
            print('QA', g, k, 'ERR', [str(x)[:230] for x in e][:4], 'WARN', [str(x)[:150] for x in w][:2], flush=True)
        if not k.startswith(OPEN):
            V = P[k][0]
            c, s = V3((V.min(0) + V.max(0)) / 2), float(np.linalg.norm(V.max(0) - V.min(0))) / 2
            low = g in ('camp', 'summit', 'summit-low')                                                                    # what stands on the ground is not looked at from below
            E = [(c + V3(a).normalized() * s * 2.6, c, .42) for a in itertools.product((-1, 0, 1), repeat=3) if any(a) and not (low and a[2] < 0) and not (g in ('gear', 'board') and not k.startswith(LOOSE) and a[1] >= 0)]
            odd += rays(g + ' ' + k, [P[k]], E, 500, names=[k])
    print('QAS', g, len(OB), 'pieces, with errors:', bad, '| pieces with odd rays:', odd, '| triangles', sum(len(f) for _, f in P.values()), flush=True)
    if g in EYES:
        al = np.concatenate([v for k, (v, _) in P.items() if not k.startswith(('Clouds', 'Peaks', 'Sun'))])
        print('BOX', g, al.min(0).round(1), al.max(0).round(1))
        ks = list(P)
        rays(g + ' together', [P[k] for k in ks], [(V3((-a, c, b)), V3((-x, z, y)), .8) for a, b, c, x, y, z in EYES[g]], 9000, names=ks)
