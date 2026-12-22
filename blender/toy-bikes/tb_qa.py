"""blender-asset-qa on every detail level of every bike, and a look from all sides: blender -b --factory-startup -P tb_qa.py -- <skill scripts> <folder with bike-*.glb> [riders]   (a rider name like lite-rob: the light bike)
No UV check (vertex colours, no picture). The pieces are checked together, as they hang in the rest pose.
SEEN: 26 views x 90 x 90 rays; the first thing a ray meets must be the OUTER side of a face. A back side = a face that is inside out or a hole (asset QA does not see that on open shapes such as a tyre)."""
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[0]); import qa_check


def seen(obs, res=90):
    V, F, name = [], [], []
    for o in obs: n = len(V); V += [v.co[:] for v in o.data.vertices]; F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]; name += [o.name] * len(o.data.polygons)
    t = BVHTree.FromPolygons(V, F); X = np.array(V); c = (X.min(0) + X.max(0)) / 2; r = np.linalg.norm(X - c, axis=1).max(); bad, tot = {}, 0
    for d in [np.array((x, y, z), float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]:
        d /= np.linalg.norm(d); u = np.cross(d, [.13, .37, .92]); u /= np.linalg.norm(u); w = np.cross(d, u)
        for i in np.linspace(-1, 1, res):
            for j in np.linspace(-1, 1, res):
                h = t.ray_cast(Vector(c + d * 2 * r + (u * i + w * j) * r), Vector(-d))
                if h[0] is not None: tot += 1; k = h[1].dot(Vector(-d)) > .02; bad[name[h[2]]] = bad.get(name[h[2]], 0) + k
    return tot, {k: v for k, v in bad.items() if v}


for who in (a[2].split() if len(a) > 2 else ('foxino', 'rob', 'bear', 'hare')):
    for L in range(1 if who.startswith('lite-') else 3):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{a[1]}/{who}.glb' if who.startswith('lite-') else f'{a[1]}/bike-{who}.glb', import_shading='NORMALS'); obs = [o for o in bpy.data.objects if o.type == 'MESH']
        for o in obs: M = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(M); o.matrix_world.identity()
        use = [o for o in obs if f'_LOD{L}' in o.name or '_LITE' in o.name]; r = qa_check.run(objects=[o.name for o in use], profile='game'); er = [e for e in r['errors'] if 'UV' not in str(e)]; tot, bad = seen(use); ok = not er and sum(bad.values()) <= tot * .0005
        print('QA', who, 'LOD', L, 'PASS' if ok else 'FAIL', 'triangles', sum(len(o.data.polygons) for o in use), er[:8], 'SEEN back sides', bad, 'of', tot, 'warnings', [str(w)[:110] for w in r['warnings']][:6], flush=True)
