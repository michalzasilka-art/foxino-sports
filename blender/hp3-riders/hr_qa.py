"""blender-asset-qa (game profile) on board and gear of every rider file + the look from all sides (three.js draws front sides only):
blender -b --factory-startup -P hr_qa.py -- <skill scripts folder> <file.glb> [...]"""
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, a[0]); import qa_check


def seen(obs, res=90):
    V, F, name = [], [], []
    for o in obs: n = len(V); V += [v.co[:] for v in o.data.vertices]; F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]; name += [o.name if (m := o.data.materials[p.material_index] if o.data.materials else None) is None or m.use_backface_culling else None for p in o.data.polygons]      # (None = drawn on both sides)
    t = BVHTree.FromPolygons(V, F); X = np.array(V); c = (X.min(0) + X.max(0)) / 2; r = np.linalg.norm(X - c, axis=1).max(); bad, tot, at = {}, 0, {}
    for d in [np.array((x, y, z), float) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]:
        d /= np.linalg.norm(d); u = np.cross(d, [.13, .37, .92]); u /= np.linalg.norm(u); w = np.cross(d, u)
        for i in np.linspace(-1, 1, res):
            for j in np.linspace(-1, 1, res):
                h = t.ray_cast(Vector(c + d * 2 * r + (u * i + w * j) * r), Vector(-d))
                if h[0] is not None:
                    tot += 1
                    if h[1].dot(Vector(-d)) > .02 and name[h[2]]: bad[name[h[2]]] = bad.get(name[h[2]], 0) + 1; at.setdefault(name[h[2]], []).append([round(x, 3) for x in h[0]])
    return tot, bad, {k: v[::max(1, len(v) // 4)][:4] for k, v in at.items()}


for g in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g, import_shading='NORMALS')
    for r in [o for o in bpy.data.objects if o.type == 'ARMATURE']: r.data.pose_position = 'REST'
    bpy.context.view_layer.update(); obs = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.users_scene and not o.name.startswith('Icosphere')]:
        ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = bpy.data.meshes.new_from_object(ev); m.transform(o.matrix_world); n = bpy.data.objects.new('QA_' + o.name, m); bpy.context.scene.collection.objects.link(n); obs.append(n)
    bpy.context.view_layer.update(); gear = [o for o in obs if 'Gear' in o.name]; r = qa_check.run(objects=[o.name for o in gear], profile='game'); er = [str(e)[:300] for e in r['errors'] if 'UV' not in str(e)]; body = [o for o in obs if o not in gear]; tot, bad, at = seen(obs); mine = sum(v for k, v in bad.items() if 'Gear' in k)
    print('QA', g.replace('\\', '/').split('/')[-1], 'PASS' if not er and mine <= tot * .0006 else 'FAIL', 'gear', sum(len(o.data.polygons) for o in gear), 'body', sum(len(o.data.polygons) for o in body), er[:12], '| inner sides seen', bad, 'of', tot, at, '| warnings', [str(w)[:200] for w in r['warnings']][:8], flush=True)
