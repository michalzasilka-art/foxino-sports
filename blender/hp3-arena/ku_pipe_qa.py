"""ULTRA's pipe against High's: blender -b --factory-startup -P ku_pipe_qa.py -- <arena-kit-u-full.glb>
1 the ridden snow: rays from the middle of the pipe onto both; 2 the joints: the cross-section at both ends of a piece is High's"""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])


def soup(n):
    o = bpy.data.objects[n]
    o.data.calc_loop_triangles()
    snow = [i for i, m in enumerate(o.data.materials) if 'Snow' in m.name]
    return np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]), [tuple(t.vertices) for t in o.data.loop_triangles if t.material_index in snow]


bad = 0
for n, L, a0, a1 in (('pipe', 10, .3, 9.7), ('pipe_M', 10, .3, 9.7), ('pipe_in', 22, 9, 21.7), ('pipe_out', 12.6, .3, 5)):
    (Vu, Fu), (Vh, Fh) = soup(n), soup(n.replace('_M', '') + '_H')
    Tu, Th = (BVHTree.FromPolygons([V3(v) for v in V], F, all_triangles=True) for V, F in ((Vu, Fu), (Vh, Fh)))
    D = []
    for a in np.linspace(a0, a1, 60):
        low = Th.ray_cast(V3((.01, -a, 30)), V3((0, 0, -1)))[0]
        for t in np.radians(np.linspace(-172, -8, 80)):
            e, d = low + V3((0, 0, 5.8)), V3((math.cos(t), 0, math.sin(t)))
            u, h = Tu.ray_cast(e, d), Th.ray_cast(e, d)
            if u[0] and h[0] and h[3] < 12:
                k = Tu.find_nearest(h[0])[3]                       # the straight distance (where the wall runs out a ray only grazes it)
                D.append((math.copysign(min(k, abs(h[3] - u[3])), h[3] - u[3]), round(float(a), 1), round(math.degrees(t))))      # + = Ultra's snow is nearer to the rider
    d = np.array([x[0] for x in D])
    print('SURFACE', n, len(D), 'rays: Ultra nearer by at most %.1f cm, further away by at most %.1f cm, on average %.1f cm' % (100 * d.max(), -100 * d.min(), 100 * d.mean()), max(D), min(D))
    d = np.array([x[0] for x in D if n != 'pipe_out' or -140 < x[2] < -40])      # (the last metres of the walls: nobody rides there)
    print('  ridden part: %.1f .. %.1f cm' % (100 * d.min(), 100 * d.max()), sorted((round(x[0] * 100, 1), *x[1:]) for x in D if n == 'pipe_out' and -140 < x[2] < -40 and abs(x[0]) > .03)[:6])
    k = .035 if n == 'pipe_out' else .03
    bad += d.max() > k or d.min() < -k
    ends = (0, -10.02) if L == 10 else (0, -22.02) if n == 'pipe_in' else (0,)
    for y in ends:
        E = lambda V, F: V[[i for i in {j for f in F for j in f} if abs(V[i, 1] - y) < .001]]
        A, B = E(Vu, Fu), E(Vh, Fh)
        A, B = (np.unique(np.round(x[np.abs(x[:, 0]) < 11.56], 4), axis=0) for x in (A, B))      # (further out no other piece joins)
        far = []
        for p in A:                                                # distance of every end point of Ultra to High's section (a line through its points)
            q = B[np.abs(B[:, 0] - p[0]).argsort()]
            best = min(np.linalg.norm(p - x) for x in B)
            for i in range(len(B)):
                for j in np.argsort(np.linalg.norm(B - B[i], axis=1))[1:6]:
                    e = B[j] - B[i]
                    t = np.clip((p - B[i]) @ e / max(1e-9, e @ e), 0, 1)
                    best = min(best, np.linalg.norm(p - B[i] - e * t))
            far.append(best)
        print('JOINT', n, 'at', y, len(A), 'points, High', len(B), 'furthest %.1f mm' % (1000 * max(far)))
        bad += max(far) > .012
print('RESULT', 'CLEAN' if not bad else f'{bad} problems')
