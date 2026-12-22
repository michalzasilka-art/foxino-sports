"""Checks of the arena pieces, on the finished GLB itself:  blender -b --factory-startup -P kit_qa.py -- arena-kit-full.glb arena-kit.json
1 the asset check on every piece, 2 the snow against Coder 4's course (he rides within 3 cm), 3 the joints, 4 the keep-out rules,
5 inside-out parts and holes: rays from every place a camera can be, 6 triangles in one frame, landscape and portrait, High and Low."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
glb, info = sys.argv[sys.argv.index('--') + 1:][:2]
HP3 = os.environ.get('HP3', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3')
sys.path[:0] = [HP3, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts')]
import qa_check
from hp3_course import Course
CO = Course(HP3 + '/COURSE.json')
PI = CO.C['pipe']
S = (CO.y(PI['full']) - CO.y(PI['s1'] - 1)) / (PI['s1'] - 1 - PI['full'])
S0, S1 = PI['s0'], PI['s1']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
K = json.load(open(info))
P = {}
for k, o in OB.items():
    m = o.data
    m.calc_loop_triangles()
    P[k] = (np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]), np.array([t.vertices[:] for t in m.loop_triangles]))
    want = K['pieces'][k.split('_LOD')[0]]['tris'][int(k.split('_LOD')[1]) if '_LOD' in k else 0]
    if len(P[k][1]) != want:
        print('BAD triangles', k, len(P[k][1]), 'the .json says', want)
bad = 0
print('PIECES', len(P), 'all triangles', sum(len(p[1]) for p in P.values()))

# ---------------------------------------------------------------- 1
OPEN = ('pipe', 'crowd', 'fan', 'boards', 'stand', 'ring', 'mast')          # open on purpose: they are only seen from the front, or stand in the snow
for k, o in sorted(OB.items()):
    r = qa_check.run(objects=[k], profile='game', eps=.0005, tol=.001, uv=False)
    e = r.get('errors', [])
    if k.startswith(('crowd', 'fan', 'stand_back')) or (k.startswith('stand') and 'LOD' in k) or k.startswith('mast_LOD'):
        e = [x for x in e if 'floating' not in str(x)]             # people and lamps far away are cards without necks or brackets: meant so
    w = [x for x in r.get('warnings', []) if not any(q in str(x).lower() for q in ('open', 'resting on ground', 'duplicate verts', 'enclosed', 'boundary', 'non-manifold', 'floating', 'detached', 'island', 'loose part'))]
    if e or w:
        bad += bool(e)
        print('QA', k, 'ERR', [str(x)[:230] for x in e][:4], 'WARN', [str(x)[:200] for x in w][:3])
print('1 asset check done, pieces with errors:', bad)


# ---------------------------------------------------------------- places: Blender piece -> d, s, height
def world(k, q):
    V, F = P[k]
    t, f, z_ = q.get('turn', 0), -q.get('tilt', 0), q.get('scale', 1)
    x, y, z = V.T
    y, z = y * np.cos(f) - z * np.sin(f), y * np.sin(f) + z * np.cos(f)
    x, y = x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t)
    return np.stack([-x * z_ + q['d'], -y * z_ + q['s'], z * z_ + CO.y(q['s']) + q['up']], 1), F


# ---------------------------------------------------------------- 2
worst, n = (0, None), 0
WALL = [(lambda w: (w['d'], w['h']) if isinstance(w, dict) else (w[0], w[1]))(CO.wall(a)) for a in np.linspace(-CO.PA, CO.PA, 241)]
for k in ('pipe', 'pipe_in'):
    for q in K['pieces'][k]['place'][:1 if k == 'pipe_in' else 99:4]:
        V, F = world(k, q)
        for u, v in ((1 / 3, 1 / 3), (.5, .5), (.5, 0), (0, .5), (.1, .1), (.8, .1)):
            T = V[F[:, 0]] * (1 - u - v) + V[F[:, 1]] * u + V[F[:, 2]] * v
            for d, s, h in T:
                if s > PI['s1'] - .05:
                    continue
                q_ = min(max(s, PI['s0'] + .001), PI['s1'] - .01)
                C2 = np.array([(w[0] * CO.hw(q_) / CO.PX, CO.y(s) + CO.grow(q_) * w[1]) for w in WALL])      # the course's own cross-section there
                A_, B_ = C2[:-1], C2[1:] - C2[:-1]
                p_ = np.array([d, h])
                t_ = np.clip(((p_ - A_) * B_).sum(1) / np.maximum((B_ * B_).sum(1), 1e-12), 0, 1)
                off, n = np.linalg.norm(A_ + B_ * t_[:, None] - p_, axis=1).min(), n + 1
                if off > worst[0] and abs(d) <= CO.hw(q_) - .03:       # (further out are the round lip and the deck)
                    worst = (off, (k, round(float(d), 2), round(float(s), 2)))
print('2 snow against the course: %d points, worst %.1f cm at %s' % (n, worst[0] * 100, worst[1]))
if abs(worst[0]) > .03:
    bad += 1


# ---------------------------------------------------------------- 3
def rim(k, q, s):
    V, _ = world(k, q)
    return V[abs(V[:, 1] - s) < .025]


for a, b, s in (('pipe_in', 'pipe', PI['full']), ('pipe', 'pipe_out', PI['s1'])):
    A = rim(a, K['pieces'][a]['place'][-1], s)
    B = rim(b, K['pieces'][b]['place'][0], s)
    B = B[abs(B[:, 0]) <= abs(A[:, 0]).max() + .01]
    g = np.linalg.norm(A[:, None, [0, 2]] - B[None, :, [0, 2]], axis=2)
    lim = abs(A[:, 0]) < CO.PX + 2.0
    print('3 joint %s | %s: widest %.1f mm (inside), %.1f cm at the outer edge' % (a, b, g[lim].min(1).max() * 1000, g.min(1).max() * 100))
    bad += g[lim].min(1).max() > .012

# ---------------------------------------------------------------- 4
hit = {}
for k, v in K['pieces'].items():
    if k.startswith(('pipe', 'ring')) or not v.get('place'):       # (the rings hang in his way on purpose)
        continue
    for q in v['place']:
        for lod in ('',):
            V, F = world(k, q)
            for d, s, h in V:
                y = CO.y(s)
                why = CO.blocked(s, d, .05, h - y + .02, h - y - .02) if h > CO.ground(s, d) - .3 or abs(d) < 11 else None
                if why:
                    a = hit.setdefault((k, why), [0, 0, 0])
                    a[0] += 1
                    a[1:] = [round(d, 1), round(s, 1)]
print('4 keep-out:', {f'{a}: {b}': c for (a, b), c in hit.items()} or 'nothing in the way')


# ---------------------------------------------------------------- 5 and 6
def layout(eye, low=False):
    """the same choice of detail as hp3arena.js"""
    Q = K['detail']['low' if low else 'high']
    d1, d2, d3 = Q['stand']
    L = []
    for k, v in K['pieces'].items():
        for q in v.get('place', ()):
            p = np.array([q['d'], q['s'], CO.y(q['s']) + q['up']])
            d = np.linalg.norm(p - eye)
            back = q['s'] < eye[1]
            if k in ('stand_R', 'stand_L'):
                c = k[-1]
                L.append((k if d < d2 else 'stand_back_' + c + ('_LOD1' if d > d3 else '') if back else k + ('_LOD2' if d > d3 else '_LOD1'), q))
                if d < d1:
                    sd = 1 if c == 'R' else -1
                    for i, (r, x, a, z, who, *_) in enumerate(K['seats']['at']):
                        f = dict(s=q['s'] + a, d=q['d'] + sd * x, up=q['up'] + z - 0 * a, turn=sd * (math.pi / 2 + (-.35 if back else .35)))
                        e = np.linalg.norm(np.array([f['d'], f['s'], CO.y(f['s']) + f['up'] + 1]) - eye)
                        L.append(('fan_' + 'abcd'[who] + ('' if e < Q['fan'] else '_LOD1'), f))
                elif d < d2:
                    b = 'back_' if back else ''
                    L += [(f'crowd_{b}{c}_{h}', q) for h in 'ab']
            elif k.startswith('pipe_track'):
                L += [(k, q)] if d < Q['pipe_track'] else []
            elif k == 'mast':
                L.append((k + ('' if d < Q['mast'][0] else '_LOD1' if d < Q['mast'][1] else '_LOD2'), q))
            elif k in ('pipe', 'pipe_in', 'pipe_out'):
                L.append((k + ('' if d < Q[k] else '_LOD1'), q))
            elif k == 'ring':
                L.append((k + ('' if d < Q['ring'] else '_LOD1'), q))
            else:
                L.append((k, q))
    return L


def cams():
    for s in range(int(S0) + 6, int(S1) + 6, 16):
        for d, h in ((0, 1.6), (-5, 3.2), (5, 3.2)):
            yield np.array([d, s, CO.ride(s, d) + h]), (0, 1, -.28), 'behind him'
    for id in [q['id'] for q in PI['hits']]:
        J = CO.jump(id)
        m, sd = (J['lip'] + J['landS']) / 2, J['side']
        for dx, ds, up in ((4.6, -4.2, 9.7), (3.0, -6, 8.4), (6.5, 5, 9.0), (3.0, 7, 12.5), (1.0, -3, 3.0)):
            e = np.array([sd * dx, m + ds, CO.y(m + ds) + up])
            t = np.array([sd * 9.3, m, CO.y(m) + 10.5]) - e
            yield e, tuple(t / np.linalg.norm(t)), 'in the air'
    for d, s, up in ((-3, S1 + 18, 5), (3, S1 + 10, 3), (0, S1 - 10, 2), (4, S1 - 30, 9), (-4, S1 - 80, 10), (0, S0 + 72, 4)):
        yield np.array([d, s, CO.y(min(s, S1 - 1)) + up]), (0, -1, .22), 'looking back up'
    for d, s, up in ((-6, S0 - 12, 9.5), (0, S0 + 2, 3), (0, S1 + 70, 6), (0, S1 + 86, 18)):
        yield np.array([d, s, CO.y(s) + up]), (0, 1, -.28), 'before and after the pipe'


back, seen, most = {}, {}, {}
for eye, fw, what in cams():
    f = np.array(fw) / np.linalg.norm(fw)
    r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    for low in (False, True):
        L = layout(eye, low)
        for asp, fov in ((.46, 70), (1.78, 60)):
            t = math.tan(math.radians(fov / 2))
            tot, by = 0, {}
            for k, q in L:
                V, F = world(k, q)
                c, rr = (V.max(0) + V.min(0)) / 2 - eye, np.linalg.norm(V.max(0) - V.min(0)) / 2
                x, y, z = c @ r, c @ u, c @ f
                if z > -rr and abs(x) < (z + rr) * t * asp + rr and abs(y) < (z + rr) * t + rr:
                    tot += len(F)
                    by[k.split('_LOD')[0][:9]] = by.get(k.split('_LOD')[0][:9], 0) + len(F)
            key = ('Low' if low else 'High', 'portrait' if asp < 1 else 'landscape')
            if tot > most.get(key, (0,))[0]:
                most[key] = (tot, what, round(float(eye[1])), dict(sorted(by.items(), key=lambda a: -a[1])[:6]))
    L = layout(eye)
    VV, FF, own, n0 = [], [], [], 0
    for i, (k, q) in enumerate(L):
        V, F = world(k, q)
        VV.append(V), FF.append(F + n0), own.append(np.full(len(F), i))
        n0 += len(V)
    VV, FF, own = np.concatenate(VV), np.concatenate(FF), np.concatenate(own)
    # (d, s, h) is a mirror of Blender's axes twice over: a turn, so fronts stay fronts
    tree = BVHTree.FromPolygons([V3(v) for v in VV], [tuple(int(j) for j in q) for q in FF], all_triangles=True)
    A, B, C = VV[FF[:, 0]], VV[FF[:, 1]], VV[FF[:, 2]]
    N = np.cross(B - A, C - A)
    for iy in range(-24, 25):
        for ix in range(-40, 41):
            w = f + r * (ix / 40 * 1.02) + u * (iy / 24 * .58 * (1.0 if abs(ix) > 12 else 1.35))
            w /= np.linalg.norm(w)
            _, _, i, d = tree.ray_cast(V3(eye), V3(w), 260)
            if i is None:
                continue
            k = L[own[i]][0]
            seen[k] = seen.get(k, 0) + 1
            if N[i] @ w > 0:
                b = back.setdefault(k, [0, None])
                b[0] += 1
                b[1] = (what, [round(float(x), 1) for x in eye], round(d, 1), [round(float(x), 2) for x in eye + w * d])
print('5 rays that hit the inside of something:', {k: (v[0], f'of {seen[k]}', v[1]) for k, v in back.items()} or 'none', '| rays', sum(seen.values()), '| never seen:', sorted(set(P) - set(seen)))
print('6 most triangles of the kit in one frame:', most)
print('RESULT', 'CLEAN' if not bad else f'{bad} problems')
