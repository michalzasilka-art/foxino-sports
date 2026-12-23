"""Checks on the finished models:  blender -b --factory-startup -P hall_qa.py -- board-full.glb hall-full.glb hall.json
1 the asset check on every piece; 2 the whole hall put together as dt2hall.js does it, looked at from every place a camera can be: a back side seen first = inside-out or a hole; two fronts closer than
1.2 mm = they would flicker."""
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
board, hall, info = sys.argv[sys.argv.index('--') + 1:][:3]
sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts'))
import qa_check
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in (board, hall):
    bpy.ops.import_scene.gltf(filepath=f)
bpy.context.view_layer.update()
OB = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
I = json.load(open(info))
P, bad = {}, 0
for k, o in OB.items():
    o.data.calc_loop_triangles()
    P[k] = (np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]), np.array([t.vertices[:] for t in o.data.loop_triangles]))
print('PIECES', len(P))
SKIP = ('open', 'resting on ground', 'duplicate verts', 'enclosed', 'boundary', 'non-manifold', 'floating', 'detached', 'island', 'loose part')
for k in sorted(OB):
    r = qa_check.run(objects=[k], profile='game', eps=.0002, tol=.001, uv=False)
    e, w = r.get('errors', []), [x for x in r.get('warnings', []) if not any(q in str(x).lower() for q in SKIP)]
    if e or w:
        bad += bool(e)
        print('QA', k, 'ERR', [str(x)[:260] for x in e][:4], 'WARN', [str(x)[:180] for x in w][:2])
print('1 asset check done, pieces with errors:', bad)

L = []


def put(k, x=0, h=0, z=0, turn=0, s=1):
    V, F = P[k]
    c, q = math.cos(turn), math.sin(turn)
    L.append((k, np.stack([(V[:, 0] * c - V[:, 1] * q) * s + x, (V[:, 0] * q + V[:, 1] * c) * s - z, V[:, 2] * s + h], 1), F))


bx, by, bz = I['board']
put('board', bx, by, bz), put('board_light', bx, by, bz)
for i, (x, y) in enumerate(((-.28, .24), (.29, .05), (-.05, -.29), (.02, .36))[:3]):
    put('target_%d' % i, bx + x, by + y, bz + .09), put('plate', bx + x, by + y - .165, bz + .14)
for k in ('tower', 'tower_glow', 'top_star'):
    put(k, *I['tower'])
put('screen', *I['screen'])
sz, sr = I['stage']
for k in ('stage', 'stage_glow', 'wall', 'ground'):
    put(k, 0, 0, sz)
put('lane'), put('ramp')
for k in ('gate', 'gate_star', 'gate_glow'):
    put(k, *I['gate'], math.pi)
put('rig_in', *I['rigs'][0]), put('rig_out', *I['rigs'][1])
x, h, z = I['trophy']
put('column', x, h, z), put('trophy', x, h + .85, z)
T = sorted(I['tables'], key=lambda a: math.hypot(a[0], a[2] + 4))
for i, t in enumerate(T):
    put('table' if i < 4 else 'table_LOD1', *t)
for i, t in enumerate(I['trees']):
    put('tree_LOD1' if i else 'tree', *t), put('tree_star', *t)
VV, FF, own, n = [], [], [], 0
for i, (k, V, F) in enumerate(L):
    VV.append(V), FF.append(F + n), own.append(np.full(len(F), i))
    n += len(V)
VV, FF, own = np.concatenate(VV), np.concatenate(FF), np.concatenate(own)
print('2 the hall:', len(L), 'pieces,', len(FF), 'triangles')
B = BVHTree.FromPolygons([tuple(v) for v in VV], [tuple(map(int, f)) for f in FF], epsilon=0)
R = random.Random(3)
eyes = [(.3, 1.6, 3.5, 0, 1.5, 0), (.6, 1.3, 1.9, .3, 1.3, .6), (-.6, 1.8, 1.6, 0, 1.5, 0), (1.5, 1.7, 5.2, 0, 1.6, -4), (.5, 1.5, 4, 0, 1.1, 14), (.9, 1.9, 13.6, 0, 1.6, 0), (9, 5.2, 9, 0, 1.2, -1), (-10, 5.5, 4, 0, 1.2, 0), (-1.2, 1.4, 1.5, -1.75, 1, -.3), (2, 5.4, 4, 3.4, 7.2, -1.6),
        (0, .6, 6, 0, 8, -4), (3.5, 1.4, 0, 8, 1.2, -6), (-3.4, .7, 2.2, 0, .9, -.6), (3.3, .5, .4, 0, .6, -.8), (0, 1.0, 12, 0, 2, 17), (2.2, 2.1, -1.4, 0, 1.6, -.4), (-1.2, 3.2, 1.8, 0, 2.9, -.6), (5.0, .2, 7.0, 0, -.4, 1), (0, 2.6, .9, 0, 2.6, 0), (.2, .5, 1.2, 0, .1, 0), (-9, 1.0, -7, 0, 2, 0)]
back, flick, rays = {}, {}, 0
for ex, eh, ez, tx, th, tz in eyes:
    e = V3((ex, -ez, eh))
    f = (V3((tx, -tz, th)) - e).normalized()
    r = f.cross(V3((0, 0, 1))).normalized()
    u = r.cross(f)
    for _ in range(9000):
        d = (f + r * R.uniform(-.8, .8) + u * R.uniform(-.8, .8)).normalized()
        p, nn, i, t = B.ray_cast(e, d)
        if i is None:
            continue
        rays += 1
        k = L[own[i]][0]
        if nn.dot(d) > .02:
            a = back.setdefault(k, [0, None])
            a[0] += 1
            a[1] = tuple(round(c, 2) for c in (p.x, p.z, -p.y))
        elif t > .02:
            c = -nn.dot(d)
            p2, n2, j, t2 = B.ray_cast(p + d * 1e-5, d)
            if j is not None and t2 * c < .0012 and n2.dot(nn) > .9 and L[own[j]][0] + L[own[i]][0] not in ():
                a = flick.setdefault((k, L[own[j]][0]), [0, 9, None])
                a[0] += 1
                a[1], a[2] = min(a[1], round(t2 * c * 1000, 2)), tuple(round(c, 2) for c in (p.x, p.z, -p.y))
print('  rays', rays, '| back sides seen first:', back or 'none')
print('  too close together (piece, piece: hits, mm, place):', flick or 'none')
