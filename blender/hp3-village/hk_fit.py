"""do the pieces fit the course? The ridden tops under what the code draws (never higher than 2 cm under it, never deeper than 14 cm), nothing in the free space of his flights.
    blender -b --factory-startup -P hk_fit.py -- <folder with *-full.glb>"""
import math
import os
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import hk_house as H  # noqa: E402

a = sys.argv[sys.argv.index('--') + 1:]
CR, bad = H.CR, 0


def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(a[0], f))
    bpy.context.view_layer.update()


def tree(n):
    o = bpy.data.objects[n]
    P = [o.matrix_world @ v.co for v in o.data.vertices]
    return P, BVHTree.FromPolygons([tuple(p) for p in P], [tuple(p.vertices) for p in o.data.polygons])


if os.path.exists(os.path.join(a[0], 'hp3-houses-full.glb')):
    load('hp3-houses-full.glb')
    for n, R in H.ROOF.items():
        F = H.FEAT[n + '-roof']
        z0, s1 = H.C_Y(R['ridge']), R['ridge']
        for q in ('', '_LOD1'):
            P, T = tree(n + q)
            hi, lo, at = -9, 9, None
            for i in range(121):
                s = F['s0'] + .01 + (F['s1'] - F['s0'] - .02 - (.6 if n == 'house-b' else 0)) * i / 120
                for d in [x * (F['halfWidth'] - .02) / 8 for x in range(-8, 9)]:
                    h = T.ray_cast(V((-d, -(s - s1), 30)), V((0, 0, -1)))
                    e = h[0].z + z0 - CR.ride(s, 0)
                    if e > hi:
                        hi, at = e, (round(s, 1), round(d, 1))
                    lo = min(lo, e)
            ok = hi < -.02 and lo > -.18
            bad += not ok
            print('FIT', 'PASS' if ok else 'FAIL', n + q, 'this snow lies %.3f to %.3f m under the ridden snow' % (-hi, -lo), 'nearest at', at)
        P, T = tree(n)
        why = {}
        for p in P:                                                      # the flights and the lens: the roof under him belongs to the course, the rest must stay out
            s, d = s1 - p.y, -p.x
            y = p.z + z0
            up = y - (CR.ride(s, 0) if F['s0'] < s < F['s1'] else CR.y(s))
            for B in CR.C['keepOut']['boxes']:
                if B['s0'] < s < B['s1'] and -B.get('left', B.get('half', 0)) < d < B.get('right', B.get('half', 0)) and B.get('bottom', 0) < up < B['top']:
                    k = B['id']
                    v = why.get(k)
                    if not v or up > v[0]:
                        why[k] = (round(up, 2), round(s, 1), round(d, 1))
            if abs(d) < F['halfWidth'] + .15 and F['s0'] < s < F['s1'] and up > .02:
                why['on the ridden snow'] = (round(up, 2), round(s, 1), round(d, 1))
        print('FIT free space', n, 'highest corner in each box (over the ridden snow or the slope, s, d):', why or 'nothing')
for f, n, j in (('hp3-church-full.glb', 'steps', 'q8'), ('hp3-trunk-full.glb', 'trunk', 'q4')):              # the two rails: their tops against the course, at most 3 cm off
    if not os.path.exists(os.path.join(a[0], f)):
        continue
    load(f)
    D, R = CR.set(n), CR.jump(j)['rail']
    y0 = CR.y(D['s'])
    for q in ('', '_LOD1'):
        P, T = tree(n + q)
        w = [-9, 9]
        for i in range(201):
            s = R['s0'] + (R['s1'] - R['s0']) * i / 200
            for d in ((0,) if R['r'] < .2 else (-.25, -.12, 0, .12, .25)):
                h = T.ray_cast(V((-d, -(s - D['s']), 30)), V((0, 0, -1)))
                e = (h[0].z if h[0] else -99) + y0 - (R['y0'] + (R['y1'] - R['y0']) * (s - R['s0']) / (R['s1'] - R['s0']))
                if d == 0 or e > 0:
                    w = [max(w[0], e), min(w[1], e)]
        ok = w[0] < .03 and w[1] > -.03
        bad += not ok
        print('FIT', 'PASS' if ok else 'FAIL', n + q, 'top of the rail against the course: %.3f to %.3f m' % (w[1], w[0]))
for f in ('hp3-church', 'hp3-trunk', 'hp3-street'):                                                          # everything else: out of the flights, off the course (blocked() of the course itself)
    if not os.path.exists(os.path.join(a[0], f + '-full.glb')):
        continue
    load(f + '-full.glb')
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and '_LOD' not in o.name]:
        try:
            D = CR.set(o.name)
        except StopIteration:
            continue
        y0 = CR.ground(D['s'], D['d']) if D['d'] else CR.y(D['s'])
        why = {}
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            s, d = (D['s'] + p.x, D['d'] - p.y) if D.get('face') and D['d'] < 0 else (D['s'] - p.x, D['d'] + p.y) if D.get('face') else (D['s'] - p.y, -p.x)
            up = p.z + y0 - CR.y(s)
            k = CR.blocked(s, d, 0, up + .01, up)
            if k and up > .30 and (k not in why or up > why[k][0]):
                why[k] = (round(up, 2), round(s, 1), round(d, 1))
        print('FIT free space', o.name, 'highest corner over 0.3 m in what must stay free (height, s, d):', why or 'nothing')
f = os.path.join(a[0], 'hp3-street.json')                                                                       # pieces with a list of places: free space, and the foot of every wall in the snow
if os.path.exists(f):
    import json
    load('hp3-street-full.glb')
    for n, I in json.load(open(f)).items():
        for P in I.get('place') or []:
            y0, why, over, c, s_ = CR.ground(P['s'], P['d']) + P.get('up', 0), {}, -9, math.cos(P['turn']), math.sin(P['turn'])
            vs = [bpy.data.objects[n].matrix_world @ v.co for v in bpy.data.objects[n].data.vertices]
            low = min(p.z for p in vs)
            ct, st = math.cos(P.get('tilt', 0)), math.sin(P.get('tilt', 0))
            for p in vs:
                p0, p = p, V((p.x, p.y * ct - p.z * st, p.y * st + p.z * ct))
                x, z = p.x * c - p.y * s_, -p.x * s_ - p.y * c
                s, d = P['s'] + z, P['d'] - x
                up = p.z + y0 - CR.y(s)
                k = CR.blocked(s, d, 0, up + .01, up)
                if k and up > .30 and (k not in why or up > why[k][0]):
                    why[k] = (round(up, 2), round(s, 1), round(d, 1))
                if p0.z < low + .01:
                    over = max(over, p.z + y0 - CR.ground(s, d))
            bad += bool(why) + (over > -.05 and n.startswith('home'))
            print('FIT', 'PASS' if not why and (over < -.05 or not n.startswith('home')) else 'FAIL', n, 'at s', P['s'], 'd', P['d'], 'foot over the snow %.2f' % over, why or '')
print('FIT wrong', bad)
