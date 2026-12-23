"""Checks of the ULTRA pieces on the finished GLB:  blender -b --factory-startup -P ku_qa.py -- <folder with arena-*-u-full.glb and .json> [names that begin with ..]
1 the asset check (z-fighting, loose parts, normals), 2 triangles against the .json, 3 not nearer to the rider than the model of High, 4 rays from everywhere a camera can be: what shows its inside?"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ARG = sys.argv[sys.argv.index('--') + 1:]
DIR, ONLY = ARG[0], ARG[1:]
sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts'))
import qa_check
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_lib import CO, PI                                       # the course: what lies over a piece in the game

SIDE = ('stand_', 'level_')                                         # only seen from the pipe's side, in a row without gaps
ZZ = CO.C['moments']['big']['bridge']['s'] - 102


def snow_over(name, P):
    """the world's own snow over a piece that is open there: quads in Blender's directions round the piece's place"""
    pl = P[name]['place'][0]
    s0 = pl['s']
    p0, h0, y0 = CO.pos(s0, 0), CO.heading(s0), CO.y(s0)
    sn, cs = math.sin(h0), math.cos(h0)

    def at(s, d, h):
        p = CO.pos(s, d)
        x, z = p[0] - p0[0], p[-1] - p0[-1]
        return (x * cs - z * sn, -(x * sn + z * cs), h - y0)
    ln = {'scaffold': (ZZ + 18, ZZ + 81, 4.06, lambda s: CO.y(min(s, ZZ + 79.99)) - .47), 'landing': (ZZ + 112.0, ZZ + 124, 4.4, lambda s: CO.y(max(s, ZZ + 112.2)) - .02),
          'big-kicker': (ZZ + 60, ZZ + 80.1, 3.5, lambda s: CO.y(min(s, ZZ + 79.99)) + 5.4 * max(0, (s - ZZ - 64) / 16) ** 1.5 - .1)}[name]
    q, n = [], 40
    for i in range(n):
        a, b = (ln[0] + (ln[1] - ln[0]) * (i + j) / n for j in (0, 1))
        q.append([at(a, -ln[2], ln[3](a)), at(b, -ln[2], ln[3](b)), at(b, ln[2], ln[3](b)), at(a, ln[2], ln[3](a))])
    return q


bad = 0
for kit in ('arena-kit-u', 'arena-big-u'):
    f = f'{DIR}/{kit}-full.glb'
    if not os.path.exists(f):
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f)
    K = json.load(open(f'{DIR}/{kit}.json'))
    OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}

    def soup(o):
        m = o.data
        m.calc_loop_triangles()
        return np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]), np.array([t.vertices[:] for t in m.loop_triangles])

    for name, steps in K['detail']['ultra']['fine'].items():
        if ONLY and not any(name.startswith(k) for k in ONLY):
            continue
        for i, k in enumerate((name, name + '_M')):
            if k not in OB:
                continue
            o = OB[k]
            V, F = soup(o)
            want = K['pieces'][name]['fine'][i]
            if len(F) != want:
                bad += 1
                print('BAD triangles', k, len(F), 'json', want)
            r = qa_check.run(objects=[k], profile='game', eps=.0005, tol=.001, uv=False)
            e = r.get('errors', [])
            gm = [j for j, m in enumerate(o.data.materials) if 'Glow' in m.name]
            gc = [np.mean([(o.matrix_world @ o.data.vertices[v].co)[:] for v in p.vertices], 0) for p in o.data.polygons if p.material_index in gm]
            if k.endswith('_M'):                                   # (from 20 m on the lamps hang without their wire: meant so)
                lamp = [str(q['center']) for q in r['floating'] if gc and min(np.linalg.norm(c - np.array(q['center'])) for c in gc) < .15]
                e = [x for x in e if not any(c in str(x) for c in lamp)]
            w = [x for x in r.get('warnings', []) if not any(q in str(x).lower() for q in ('open', 'resting on ground', 'duplicate verts', 'enclosed', 'boundary', 'non-manifold'))]
            print('QA', k, len(F), 'ERR', [str(x)[:420] for x in e][:5], 'WARN', [str(x)[:260] for x in w][:4])
            bad += bool(e)
            # 3
            H, _ = soup(OB[name + '_H'])
            box = lambda A: [[round(float(x), 2) for x in A.min(0)], [round(float(x), 2) for x in A.max(0)]]
            print('  box', box(V), 'High', box(H))
            if name.startswith(SIDE):
                s = -1 if name.endswith('R') else 1                 # Blender x of the right side is negative: the edge to the pipe is the largest x
                a, b = (V[:, 0] * -s).min() if s < 0 else (V[:, 0]).min(), (H[:, 0] * -s).min() if s < 0 else (H[:, 0]).min()
                near = lambda A: float(A[:, 0].max()) if name.endswith('R') else float(-A[:, 0].min())
                print('  edge to the pipe: new %.3f, High %.3f (larger = nearer to the rider)' % (near(V), near(H)))
                if near(V) > near(H) + .10:
                    bad += 1
                    print('  BAD nearer to the rider')
            # 4
            if name.startswith(SIDE):
                n = len(V)
                fall = K.get('fall', .30) if name.startswith('stand') else 0
                VV = np.concatenate([V + np.array([0, -8.0 * j, -8.0 * j * fall]) for j in (-1, 0, 1)])
                FF = np.concatenate([F + n * j for j in range(3)])
                sg = 1 if name.endswith('R') else -1
                b = len(VV)                                        # the deck of the pipe in front of it and under it
                VV = np.concatenate([VV, [(sg * x, y, -y * -fall - .35) for x, y in ((2.4, -14), (2.4, 14), (-7, 14), (-7, -14))]])
                FF = np.concatenate([FF, [(b, b + 1, b + 2), (b, b + 2, b + 3)] if sg > 0 else [(b, b + 2, b + 1), (b, b + 3, b + 2)]])
                eyes = [V3((sg * x, y, z)) for x in (1.2, 4, 9, 16) for y in (-9, -3.5, 0, 3.5, 9) for z in (.5, 3, 7, 11)]
            else:
                VV, FF = V, F
                R = np.linalg.norm(V.max(0) - V.min(0)) / 2
                c = (V.max(0) + V.min(0)) / 2
                extra = []
                if name in ('scaffold', 'landing', 'big-kicker'):
                    extra = snow_over(name, K['pieces'])
                elif name in ('pipe', 'pipe_in', 'pipe_out'):      # the ground under the snow
                    lo = float(V[:, 2].min()) - 30
                    extra = [[(-60, -60, lo), (60, -60, lo), (60, 60, lo), (-60, 60, lo)]]
                if extra:
                    b = len(VV)
                    VV = np.concatenate([VV, np.array(extra, float).reshape(-1, 3)])
                    FF = np.concatenate([FF, [t for j in range(len(extra)) for t in ((b + 4 * j, b + 4 * j + 1, b + 4 * j + 2), (b + 4 * j, b + 4 * j + 2, b + 4 * j + 3))]])
                eyes = [V3(c) + V3((math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u))) * R * q for t in np.arange(0, math.tau, math.tau / 12) for u in (-.35, 0, .4, .9) for q in (.55, 1.4)]
            if name in ('pipe', 'pipe_in', 'pipe_out'):            # the lens is over the snow
                fall = (CO.y(960) - CO.y(1000)) / 40
                L_ = float(-V[:, 1].min())
                eyes = [V3((d, -a, h_ - fall * a)) for d in (-9.5, -6, -2, 0, 2, 6, 9.5) for a in (.1 * L_, .5 * L_, .9 * L_) for h_ in ((8.4, 11) if abs(d) > 7 else (3.4, 6, 11))]
            tree = BVHTree.FromPolygons([V3(v) for v in VV], [tuple(int(j) for j in q) for q in FF], all_triangles=True)
            A, B, C = VV[FF[:, 0]], VV[FF[:, 1]], VV[FF[:, 2]]
            N = np.cross(B - A, C - A)
            rg, hit, inside, where = np.random.default_rng(5), 0, 0, {}
            tgt = np.concatenate([V, V]) + rg.normal(0, .12, (2 * len(V), 3))
            for e_ in eyes:
                for t in tgt[rg.integers(0, len(tgt), 260)]:
                    d = V3(t) - e_
                    if d.length < 1e-6:
                        continue
                    d.normalize()
                    p, _, ix, dist = tree.ray_cast(e_, d, 200)
                    if ix is None:
                        continue
                    hit += 1
                    if ix >= (len(F) * 3 if name.startswith(SIDE) else len(F)):
                        continue
                    if N[ix] @ np.array(d) > 1e-12:
                        inside += 1
                        key = tuple(round(x * 2) / 2 for x in p)
                        where[key] = where.get(key, 0) + 1
            print('  rays', hit, 'inside', inside, '%.2f %%' % (100 * inside / max(1, hit)), sorted(where.items(), key=lambda a: -a[1])[:6])
print('RESULT', 'CLEAN' if not bad else f'{bad} problems')
