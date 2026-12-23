"""what lies beside the river: rays down on Michal's map. blender -b --factory-startup -P aq_ground.py -- map.glb ground.json
ground.json: step 1 m along u; per u a list for q = -15 .. 15 (every 0.5 m, + = the rider's RIGHT): [height, 0 nothing | 1 water | 2 sand | 3 grass | 4 other]"""
import bpy, sys, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from course import Course
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
K = Course(); V, F, C = [], [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or not any(o.name.startswith(n) for n in ('Coral Key', 'East Palms', 'Shell Cove', 'Sunset Bay', 'Lagoon')): continue
    me = o.data; b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; col = me.color_attributes[0]
    for p in me.polygons:
        F.append([b + i for i in p.vertices]); c = [0, 0, 0]
        for li in p.loop_indices:
            q = col.data[li if col.domain == 'CORNER' else me.loops[li].vertex_index].color
            for k in range(3): c[k] += q[k] / len(p.loop_indices)
        C.append((o.name[:6], c, p.normal.z))
T = BVHTree.FromPolygons(V, F); G = []
for u in range(int(K.L2) + 1):
    row = []
    for i in range(61):
        q = -15 + i * .5; x, z = K.route2(u, -q); o = Vector((x, -z, 2.2)); h = None
        for _ in range(8):                                                       # (from 2.2 m: under the palm crowns; trunks, flowers and rocks are passed: only faces that look up and are wide)
            loc, n, f, d = T.ray_cast(o, Vector((0, 0, -1)))
            if loc is None: break
            if abs(C[f][2]) > .55: h = (loc.z, f); break
            o = loc - Vector((0, 0, .01))
        if h is None or h[0] < -1.5: row.append([-99, 0]); continue
        nm, c, _ = C[h[1]]; r, g, b = c
        row.append([round(h[0], 2), 1 if nm == 'Lagoon' else 3 if g > r * 1.25 and g > b * 1.6 else 2 if r > b * 1.15 else 4])
    G.append(row)
json.dump(dict(q0=-15, dq=.5, du=1, rows=G), open(out, 'w'))
S = '.~sg?'
for u in list(range(92, 140, 4)) + list(range(326, 368, 3)) + list(range(476, 568, 4)):
    r = G[u % len(G)]; print('%3d ' % u + ''.join(S[c] for h, c in r) + '  sand edge %s / %s  heights %s' % (next((-15 + (30 - i) * .5 for i in range(30) if r[30 - i][1] != 1), None), next((-15 + (30 + i) * .5 for i in range(30) if r[30 + i][1] != 1), None), [r[i][0] for i in range(4, 61, 4)]))
