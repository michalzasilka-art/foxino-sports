"""blender-asset-qa and the look from 26 sides on every figure (at rest): blender -b --factory-startup -P pc_qa.py -- <skill scripts> <crew.glb or paddle.glb> [names]
No UV check (vertex colours). A figure is many small open or closed pieces that stick into each other, so 'detached part' and open edges are no fault here; back sides, zero faces and z-fighting are."""
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[0]); import qa_check
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[1], import_shading='NORMALS'); allok = True
for o in sorted([o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Icosphere') and (len(a) < 3 or o.name in a[2].split(','))], key=lambda o: o.name):
    M = o.matrix_world.copy(); o.data.transform(M); o.matrix_world.identity(); X = np.array([v.co[:] for v in o.data.vertices]); F = [tuple(p.vertices) for p in o.data.polygons]; _, at = np.unique(np.round(X, 5), axis=0, return_inverse=True); at = at.ravel(); g = np.arange(at.max() + 1)
    def root(i):
        while g[i] != i: i = g[i]
        return i
    for f in F:
        for i in f[1:]: g[root(at[f[0]])] = root(at[i])
    part = [root(at[f[0]]) for f in F]; t = BVHTree.FromPolygons([tuple(v) for v in X], F); c = (X.min(0) + X.max(0)) / 2; r = np.linalg.norm(X - c, axis=1).max(); bad, tot = {}, 0
    for d in [np.array((x, y, z), float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]:
        d /= np.linalg.norm(d); u = np.cross(d, [.13, .37, .92]); u /= np.linalg.norm(u); w = np.cross(d, u)
        for i in np.linspace(-1, 1, 90):
            for j in np.linspace(-1, 1, 90):
                h = t.ray_cast(Vector(c + d * 2 * r + (u * i + w * j) * r), Vector(-d))
                if h[0] is not None:
                    tot += 1
                    if h[1].dot(Vector(-d)) > .02: k = part[h[2]]; bad.setdefault(k, []).append(np.array(h[0]))
    q = qa_check.run(objects=[o.name], profile='game'); er = [str(e)[:170] for e in q['errors'] if 'UV' not in str(e)]; hard = [e for e in er if 'detached' not in e and 'open' not in e and 'boundary' not in e]; n = sum(map(len, bad.values())); ok = not hard and n <= tot * .002; allok &= ok
    print('QA', o.name, 'PASS' if ok else 'FAIL', 'triangles', len(F), 'errors', hard, 'left out', len(er) - len(hard), 'SEEN back sides', n, 'of', tot, [(len(v), np.mean(v, 0).round(2).tolist()) for v in bad.values()][:9], flush=True)
print('ALL PASS' if allok else 'SOMETHING FAILS')
