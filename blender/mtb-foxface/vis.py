# vis.py: can any mouth-inside face (cavity, tongue, teeth) be seen?  ortho rays from a sphere of view directions
# blender -b k.blend -P vis.py -- cls.json out.json Key=val ...
import bpy, json, sys, math, os
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from cliputil import setclip
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
cls = json.load(open(a[0])); out = a[1]; vals = {kv.split('=')[0]: float(kv.split('=')[1]) for kv in a[2:]}
inside = set(cls['inside']); import os; CULL = os.environ.get('CULL', '0') == '1'
if os.environ.get('VIS_RED') == '1':
    # count only faces that READ as mouth inside: mostly red / pink / white texture (not the skin-toned lip underside)
    _ob = bpy.data.objects['Body']; _me = _ob.data; _uv = _me.uv_layers.active.data
    _img = [i for i in bpy.data.images if 'BaseColor' in i.name][0]; _W, _H = _img.size
    _px = np.array(_img.pixels[:], np.float32).reshape(_H, _W, 4)[:, :, :3]
    def _red(f):
        p = _me.polygons[f]; uv = [_uv[l].uv.copy() for l in p.loop_indices]; n = k = 0
        for i in range(5):
            for j in range(5 - i):
                w = (i / 4, j / 4, (4 - i - j) / 4); u = uv[0] * w[0] + uv[1] * w[1] + uv[2] * w[2]
                c = _px[min(_H - 1, int(u.y * _H)), min(_W - 1, int(u.x * _W))]; n += 1
                if (c[0] - c[1] > 0.28 and c[0] > 0.35) or (c.min() > 0.8 and c.max() - c.min() < 0.12): k += 1
        return k / n > 0.4
    inside = {f for f in inside if _red(f)}
    print('VIS_RED faces counted', len(inside))
ob = bpy.data.objects['Body']; arm = bpy.data.objects['Foxino']
POSE = os.environ.get('POSE', '')
if POSE:
    clip, fr = POSE.split('@'); setclip(clip, fr)
else:
    setclip(None)
    for p in arm.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
Hb = arm.pose.bones['mixamorig:Head']; TM = arm.matrix_world @ Hb.matrix @ Hb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ ob.matrix_world; TR = TM.to_3x3().normalized()   # body (canonical) rest -> posed world
for kb in ob.data.shape_keys.key_blocks[1:]: kb.value = vals.get(kb.name, 0.0)
dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
V = [ob.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
bvh = BVHTree.FromPolygons(V, F)
C = TM @ Vector(tuple(float(x) for x in os.environ.get('VC', '0,-0.075,0.68').split(','))); res = {}; tot = 0; worst = []
for el in range(-70, 51, 10):
    for az in range(-100, 101, 10):
        e, z_ = math.radians(el), math.radians(az)
        d = Vector((math.sin(z_) * math.cos(e), -math.cos(z_) * math.cos(e), math.sin(e)))   # from C toward the eye
        d = TR @ d; up = TR @ Vector((0, 0, 1)); u = d.cross(up).normalized(); v = u.cross(d).normalized()
        hits = set(); n = 0
        for i in np.arange(-0.06, 0.0601, 0.001):
            for j in np.arange(-0.04, 0.0401, 0.001):
                o = C + u * float(i) + v * float(j) + d * 0.5
                for _ in range(6):                       # the game culls back faces: look through them
                    loc, nrm, fi, dist = bvh.ray_cast(o, -d, 1.0)
                    if fi is None or nrm.dot(d) > 0 or not CULL: break
                    o = loc - d * 1e-5
                if fi is not None and fi in inside: hits.add(fi); n += 1
        if n: res[f'{el},{az}'] = [n, sorted(hits)]; tot += n
print('MAT', [(m.name, m.use_backface_culling) for m in ob.data.materials]); print('HITF', {f: (tuple(round(x, 4) for x in me.polygons[f].center), tuple(round(x, 2) for x in me.polygons[f].normal)) for f in {f for n_, h in res.values() for f in h}})
import os
R = json.load(open(os.path.join(os.path.dirname(a[0]), 'roles.json'))); fl = set(R['floor']); lo = set(R['lower']); up = set(R['upper']); te = set(R['teeth'])
def role(f):
    vs = set(me.polygons[f].vertices)
    if vs & te: return 'teeth'
    if vs <= (fl | lo) : return 'floor'
    if vs & fl: return 'floor+'
    if vs & lo and vs & up: return 'wall'
    return 'roof'
import collections
rc = collections.Counter()
for k_, (n_, h_) in res.items():
    for f in h_: rc[role(f)] += 1
print('ROLES', dict(rc))
print('VIS total inside-hit rays', tot, 'views with hits', len(res))
for k, (n, h) in sorted(res.items(), key=lambda t: -t[1][0])[:12]: print('  view el,az', k, 'rays', n, 'faces', h[:12])
json.dump({'pose': POSE or 'bind', 'keys': vals, 'total_rays_on_inside': tot, 'views': res, 'ray_step_mm': 1.0}, open(out, 'w'))
