"""does a new piece stand inside something of the map? blender -b --factory-startup -P aq_where.py -- map.glb OUT(aqua3-full.glb + aqua3.json) [pieces]
prints, for every place, which faces of the map cross it (by the map's part, its height and its colour), without what lies under the ground"""
import bpy, sys, os, json, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from course import Course
src, out, *only = sys.argv[sys.argv.index('--') + 1:]
K = Course(); J = json.load(open(out + '/aqua3.json')); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src); V, F, I = [], [], []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name.startswith(('Lagoon', 'Waterfalls')): continue
    b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; col = o.data.color_attributes[0]
    for p in o.data.polygons:
        F.append([b + i for i in p.vertices]); li = p.loop_indices[0]; c = col.data[li if col.domain == 'CORNER' else o.data.loops[li].vertex_index].color; I.append((o.name, '#%02x%02x%02x' % tuple(round(255 * max(0, min(1, (x * 12.92 if x < .0031 else 1.055 * x ** (1 / 2.4) - .055)))) for x in c[:3])))
T = BVHTree.FromPolygons(V, F); bpy.ops.import_scene.gltf(filepath=out + '/aqua3-full.glb')
scan = [a for a in only if a.startswith('u=')]; only = [a for a in only if not a.startswith('u=')]        # 'u=530-550': try the piece at every metre there
for n, P in J['pieces'].items():
    if only and n not in only: continue
    if scan:
        a, b = map(int, scan[0][2:].split('-')); P = dict(P, places=[dict(P['places'][0], u=u) for u in range(a, b + 1)])
    o = bpy.data.objects.get(n)
    if not o: continue
    for p in P['places']:
        x, z = K.route2(p['u'], -p.get('r', 0)); a = K.angle(K.old(p['u'])[0]) if hasattr(K, 'old') else 0; yaw = math.pi / 2 - a + p.get('turn', 0)
        M = Matrix.Translation((x, -z, p.get('y', 0))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(p.get('k', 1), 4)
        W = BVHTree.FromPolygons([M @ (o.matrix_world @ v.co) for v in o.data.vertices], [list(q.vertices) for q in o.data.polygons]); hit = {}
        for i, j in W.overlap(T):
            c = sum((V[k] for k in F[j]), Vector()) / len(F[j]); q = min(((u, K.route2(u, 0)) for u in [p['u'] - 40 + .5 * d for d in range(160)]), key=lambda t: math.dist(t[1], (c.x, -c.y)))
            k = (I[j][0], I[j][1]); h = hit.setdefault(k, [0, 9, -9, 999, -999]); h[0] += 1; h[1] = min(h[1], c.z); h[2] = max(h[2], c.z); h[3] = min(h[3], q[0]); h[4] = max(h[4], q[0])
        print('AT', n, 'u %.0f r %.1f' % (p['u'], p.get('r', 0)), ' | '.join('%s %s x%d y %.1f..%.1f u %.0f..%.0f' % (*k, *h) for k, h in sorted(hit.items(), key=lambda t: -t[1][2])[:9]) or 'free')
