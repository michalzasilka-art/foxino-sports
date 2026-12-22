"""Checks of the second kit (big air, finish), on the finished GLB:  blender -b --factory-startup -P kit_big_qa.py -- arena-big-full.glb arena-big.json lens.json
1 the asset check on every piece, 2 nothing in his way (course keep-out, flight), 3 inside-out parts: rays from the lenses of real runs (kit_sim.cjs with LENS=<file>)."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
glb, info, lens = sys.argv[sys.argv.index('--') + 1:][:3]
HP3 = os.environ.get('HP3', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3')
sys.path[:0] = [HP3, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')]
import qa_check
from hp3_course import Course
CO = Course(HP3 + '/COURSE.json')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
K = json.load(open(info))
P, bad = {}, 0
for k, o in OB.items():
    m = o.data
    m.calc_loop_triangles()
    P[k] = (np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]), np.array([t.vertices[:] for t in m.loop_triangles]))
    want = K['pieces'][k.split('_LOD')[0]]['tris'][int(k.split('_LOD')[1]) if '_LOD' in k else 0]
    if len(P[k][1]) != want:
        bad += 1
        print('BAD triangles', k, len(P[k][1]), want)
for k in sorted(OB):
    r = qa_check.run(objects=[k], profile='game', eps=.0005, tol=.001, uv=False)
    e = [str(x) for x in r.get('errors', [])]
    if 'crowd' in k or 'LOD' in k or k.startswith('level_back') or k in ('crowd-bridge', 'podium', 'finish'):
        e = [x for x in e if 'floating' not in x]                  # people and lamps far away are cards; the string of lamps hangs in the air, podium blocks and searchlights stand alone on the snow
    if e:
        bad += 1
        print('QA', k, [x[:260] for x in e][:4])
print('1 asset check done, pieces with errors', bad)


def world(k, q):
    """-> points in the game's x, z, height; Blender turned like the game"""
    V, F = P[k]
    h, p = CO.heading(q['s']) + q.get('turn', 0), CO.pos(q['s'], q['d'])
    c, s = math.cos(h), math.sin(h)
    x, z = V[:, 0], -V[:, 1]                                       # Blender -> game: x, y = z, z = -y
    return np.stack([x * c + z * s + p[0], -(-x * s + z * c + p[-1]), V[:, 2] + CO.y(q['s']) + q['up']], 1), F     # (kept as x, -z, height: right-handed)


Z = CO.C['pipe']['s1']
SS = np.arange((Z + -10), (Z + 245), .2)
LINE = np.array([(*CO.pos(s, 0), CO.heading(s)) for s in SS])


def on_course(p):
    dx, dz = p[0] - LINE[:, 0], -p[1] - LINE[:, 1]
    a = dx * np.sin(LINE[:, 2]) + dz * np.cos(LINE[:, 2])
    d = -dx * np.cos(LINE[:, 2]) + dz * np.sin(LINE[:, 2])
    i = int(np.argmin(np.abs(a) + .02 * np.abs(d)))
    return SS[i] + a[i], d[i]


hit, fl = {}, CO.flight(next(j['id'] for j in CO.C['jumps'] if j.get('big')))
near = {}
for k, v in K['pieces'].items():
    for q in v.get('place', ()):
        V, _ = world(k, q)
        for p in V:
            s, d = on_course(p)
            y = CO.y(s)
            why = CO.blocked(s, d, .05, p[2] - y + .02, p[2] - y - .02) if p[2] > CO.ground(s, d) - .3 else None
            if why:
                a = hit.setdefault((k, why), [0, 0, 0, 0])
                a[0] += 1
                a[1:] = [round(float(d), 2), round(float(s), 1), round(float(p[2] - CO.ride(s, d)), 2)]
            if fl['s0'] - 1 < s < fl['s0'] + fl['D'] and abs(d) < 4.5:      # under and over the big flight
                gap = p[2] - fl['y'](min(1, max(0, (s - fl['s0']) / fl['D'])))
                if k not in near or abs(gap) < abs(near[k][0]):
                    near[k] = (round(float(gap), 2), round(float(d), 1), round(float(s), 1))
print('2 keep-out:', {f'{a}: {b}': c for (a, b), c in hit.items()} or 'nothing in the way')
print('2 nearest to his board in the big flight (within 4.5 m of the middle; minus = under him):', near)

L = json.load(open(lens))
# the game's snow, as a cover
gs, gd = np.concatenate([np.arange((Z + -10), (Z + 16), 2), np.arange((Z + 16), (Z + 79.9), 1.6), [(Z + 79.95), (Z + 80.05)], np.arange((Z + 81), (Z + 111.9), 3), [(Z + 111.95), (Z + 112.05)], np.arange((Z + 113), (Z + 242), 1.6)]), [-70, -40, -20, -12, -8, -5, -4.05, -3.95, -3.3, -3.2, 0, 3.2, 3.3, 3.95, 4.05, 5, 8, 12, 20, 40, 70]
SV, SF = [], []
for s in gs:
    for d in gd:
        p = CO.pos(s, d)
        SV.append((p[0], -p[-1], CO.ride(s, d) if abs(d) < min(4, CO.half_all(s) + .1) and not CO.in_void(s) and not (Z + 16) <= s <= (Z + 80) else CO.y(s) if abs(d) < 4 and (Z + 16) <= s <= (Z + 64) else CO.ride(s, d) if abs(d) < 3.25 and (Z + 64) < s <= (Z + 80) else CO.y(s) - .02 if abs(d) < 4 and (Z + 64) < s <= (Z + 80) else CO.ground(s, d)))
m = len(gd)
for i in range(len(gs) - 1):
    for j in range(m - 1):
        a = i * m + j
        SF += [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]
SV, SF = np.array(SV), np.array(SF)
back, seen, D = {}, {}, K['detail']
fwd = lambda h: np.array([math.sin(h), -math.cos(h)])
for low in (0, 1):
    for c in L[::1 if not low else 2]:
        eye = np.array([c['p'][0], -c['p'][2], c['p'][1]])
        f = np.array([c['w'][0], -c['w'][2], c['w'][1]])
        r = np.cross(f, (0, 0, 1))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        VV, FF, own, n0, nm = [SV], [SF], [np.zeros(len(SF), int)], len(SV), ['snow']
        for k, v in K['pieces'].items():
            for q in v.get('place', ()):
                p = CO.pos(q['s'], q['d'])
                o = np.array([p[0], -p[-1], CO.y(q['s']) + q['up']])
                e = np.linalg.norm(o - eye)
                if e > 220:
                    continue
                n = k
                if k in ('level_R', 'level_L'):
                    bk = (eye[:2] - o[:2]) @ fwd(CO.heading(q['s']) + q['turn']) > 0
                    n = [k] + ([f'levelcrowd_{"back_" if bk else ""}{k[-1]}_{h}' for h in 'ab'] if e < 50 else []) if e < 50 else [f'level_back_{k[-1]}' if bk else k + '_LOD1']
                elif k in D['high']:
                    n = k if e < D['low' if low else 'high'][k] else k + '_LOD1'
                for m in [n] if isinstance(n, str) else n:
                    V, F = world(m, q)
                    VV.append(V), FF.append(F + n0), own.append(np.full(len(F), len(nm)))
                    nm.append(m)
                    n0 += len(V)
        VV, FF, own = np.concatenate(VV), np.concatenate(FF), np.concatenate(own)
        tree = BVHTree.FromPolygons([V3(v) for v in VV], [tuple(int(j) for j in q) for q in FF], all_triangles=True)
        # strips seen from both sides lie on themselves: never 'inside'
        _, iv, cnt = np.unique(np.round(VV[FF].sum(1), 2), axis=0, return_inverse=True, return_counts=True)
        twin = cnt[iv.ravel()] > 1
        N = np.cross(VV[FF[:, 1]] - VV[FF[:, 0]], VV[FF[:, 2]] - VV[FF[:, 0]])
        t = math.tan(math.radians(c['fov'] / 2))
        for iy in np.linspace(-1, 1, 41):
            for ix in np.linspace(-1, 1, 61):
                w = f + r * ix * t * 1.5 + u * iy * t
                w /= np.linalg.norm(w)
                _, _, i, d = tree.ray_cast(V3(eye), V3(w), 240)
                if i is None:
                    continue
                k = nm[own[i]]
                seen[k] = seen.get(k, 0) + 1
                if k != 'snow' and N[i] @ w > 0 and not twin[i]:
                    b = back.setdefault(k, [0, None])
                    b[0] += 1
                    if os.environ.get('SPOT') and k.startswith(os.environ['SPOT']) and b[0] % 3 == 1:
                        print('SPOT', k, c['s'], round(d, 1), [round(float(x), 2) for x in on_course(eye + w * d)], round(float((eye + w * d)[2]), 2), 'n', [round(float(x), 2) for x in N[i] / np.linalg.norm(N[i])])
                    s, dd = on_course(eye + w * d)
                    b[1] = ('lens s', c['s'], 'far', round(d, 1), 'at s, d, h', [round(float(x), 2) for x in (s, dd, (eye + w * d)[2])])
print('3 rays that hit the inside of something:', {k: (v[0], f'of {seen[k]}', v[1]) for k, v in back.items()} or 'none', '| rays', sum(seen.values()), '| never seen:', sorted(set(P) - set(seen)))
print('RESULT', 'CLEAN' if not bad and not hit else 'look above')
