"""where the water ends on both sides, to 5 cm: blender -b --factory-startup -P aq_shore.py -- map.glb shore.json
shore.json: du = 1 m; L, R = metres from the middle to the sand on his left / right (at the gaps: the width of the falls); reach = [[u, u], ...] the four stretches of river"""
import bpy, sys, os, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from course import Course
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
K = Course(); V, F, N = [], [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or not any(o.name.startswith(n) for n in ('Coral Key', 'East Palms', 'Shell Cove', 'Sunset Bay')): continue
    b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([b + i for i in p.vertices]); N.append(p.normal.z)
T = BVHTree.FromPolygons(V, F)
def high(u, q):
    x, z = K.route2(u, -q)
    return floor(x, z)
def floor(x, z):
    o = Vector((x, -z, 1.6))
    for _ in range(8):
        loc, n, f, d = T.ray_cast(o, Vector((0, 0, -1)))
        if loc is None: return -9
        if abs(N[f]) > .55: return loc.z
        o = loc - Vector((0, 0, .01))
    return -9
def free(u, q):
    x, z = K.route2(u, -q)
    D = ((0, 0), (.4, 0), (-.4, 0), (0, .4), (0, -.4), (.3, .3), (-.3, .3), (.3, -.3), (-.3, -.3)); top = max(floor(x + a, z + b) for a, b in D)
    for dx, dz in D:                                                                              # (a bush, a rock or a trunk stands here: nobody else does)
        loc, n, f, d = T.ray_cast(Vector((x + dx, -z - dz, max(top, 0) + 1.7)), Vector((0, 0, -1)))
        if loc is not None and loc.z > top + .4: return False
    return True
n = int(K.L2); S = {}
for nm, s in (('L', -1), ('R', 1)):
    row = []
    for u in range(n):
        q = 5.0
        while q < 11.6 and not all(high(u, s * (q + d)) > 0.0 for d in (0, .3, .6, .9, 1.2, 1.5, 1.8)): q += .05       # (1.8 m of land in a row: a buoy, a plank or a rock in the water is not the shore)
        row.append(q if q < 11.6 else 10.35)
    m = [sorted(row[(i + d) % n] for d in range(-2, 3))[2] for i in range(n)]
    S[nm] = [round((m[i - 1] + 2 * m[i] + m[(i + 1) % n]) / 4, 2) for i in range(n)]
EDGE = [55.15, 75.65, 175.45, 194.05, 336.75, 356.05, 454.38, 477.98]
reach = [[75.65, 175.45], [194.05, 336.75], [356.05, 454.38], [477.98, round(K.L2 + 55.15, 2)]]
block = [[u % n, q] for u in range(478, 608) for s in (-1, 1) for q in [s * (6 + .5 * i) for i in range(18)] if high(u % n, q) > .05 and not free(u % n, q)]
json.dump(dict(du=1, L=S['L'], R=S['R'], reach=reach, block=block), open(out, 'w'))
print('u 0 blocked', len(block))
for u in range(490, 530, 2): print('u  ', u, ''.join(('#' if [u, q] in block else '.' if high(u, q) > .05 else ' ') for q in [-(14.5 - .5 * i) for i in range(18)]), '|', ''.join(('#' if [u, q] in block else '.' if high(u, q) > .05 else ' ') for q in [6 + .5 * i for i in range(18)]))
for a in (16, 90, 296, 370, 512): print('u ', a, 'L', S['L'][a:a + 16], 'R', S['R'][a:a + 16])
