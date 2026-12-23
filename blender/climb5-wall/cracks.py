"""Rays from the heights of the game lens through a finished wall: where does the sky shine through?   blender -b --factory-startup -P cracks.py -- <raw wall-3.glb> (the unpacked file of the work folder)"""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    V, F, Nn = [], [], 0
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = o.data; mw = o.matrix_world; b = len(V); V += [mw @ v.co for v in m.vertices]; m.calc_loop_triangles(); F += [[b + i for i in t.vertices] for t in m.loop_triangles]
    A = np.array([v[:] for v in V]); print(f[-14:], 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % tuple(np.stack([A.min(0), A.max(0)], 1).ravel()), len(F))
    # blender: x = game x = -X, y = -z_game = d , z = up
    T = BVHTree.FromPolygons(V, F); sg = 1 if A[:, 1].max() > 2.0 or abs(A[:, 1].max()) > abs(A[:, 1].min()) - 9 else -1
    holes = {}
    for cam in [(-0.5, h, 10.0) for h in np.arange(-3, 17, 1.0)] + [(-0.4, h, 15.5) for h in np.arange(-3, 17, 2.0)]:
        for y in np.arange(max(0.2, cam[1] - 3), min(16.7, cam[1] + 8), 0.05):
            for X in np.arange(-5.4, 5.6, 0.035):
                o = Vector((-cam[0], cam[2], cam[1])); t = Vector((-X, 0, y)); d = (t - o).normalized()
                if T.ray_cast(o, d)[0] is None: holes.setdefault((round(X * 5) / 5, round(y * 2) / 2), []).append(cam)
    for k in sorted(holes, key=lambda k: -len(holes[k]))[:24]: print('  hole at X %.1f y %.1f seen by %d rays, camera heights %s' % (k[0], k[1], len(holes[k]), sorted(set(c[1] for c in holes[k]))[:6]))
    print('  places', len(holes), flush=True)
