# eyevis.py: how much of each painted eye (white / iris / pupil faces) can be seen at a given key mix
# blender -b k.blend -P eyevis.py -- eyes_rep.json out.json Key=val ...   (env POSE=clip@frame for a clip frame)
# ortho rays every 0.7 mm over an 11 x 9 cm window centred on each eye, from directions in a 75 deg cone round the eye
# normal (and below it), first hit counted double-sided; a hit on a face whose texture is mostly eye colour counts.
import bpy, json, sys, math, os
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from cliputil import setclip
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
rep = json.load(open(a[0])); out = a[1]; vals = {kv.split('=')[0]: float(kv.split('=')[1]) for kv in a[2:]}
ob = bpy.data.objects['Body']; arm = bpy.data.objects['Foxino']; me = ob.data
NV0 = rep['lid_first_vertex']
# eye faces: original faces whose texture samples are mostly white/green/dark-inside-eye
img = [i for i in bpy.data.images if 'BaseColor' in i.name][0]; W, H = img.size; px = np.array(img.pixels[:], np.float32).reshape(H, W, 4)[:, :, :3]
uvl = me.uv_layers.active.data
def eyefrac(p):
    uv = [uvl[l].uv.copy() for l in p.loop_indices]; n = 0; k = 0
    for i in range(7):
        for j in range(7 - i):
            w = (i / 6, j / 6, (6 - i - j) / 6); u = uv[0] * w[0] + uv[1] * w[1] + uv[2] * w[2]
            c = px[min(H - 1, int(u.y * H)), min(W - 1, int(u.x * W))]; n += 1
            if (c.min() > 0.82 and c.max() - c.min() < 0.12) or (c[1] > c[0] + 0.15 and c[1] > c[2] + 0.05): k += 1
    return k / n
eyef = set(); eyef_s = {'L': set(), 'R': set()}
for s in ('L', 'R'):
    c = np.array(rep[s]['frame']['c'])
    for p in me.polygons:
        if p.vertices[0] < NV0 and np.linalg.norm(np.array(p.center[:]) - c) < 0.06 and eyefrac(p) > 0.35: eyef.add(p.index); eyef_s[s].add(p.index)   # each eye counts only its own faces
POSE = os.environ.get('POSE', '')
if POSE:
    clip, fr = POSE.split('@'); setclip(clip, fr)
else:
    setclip(None)
    for p in arm.pose.bones:
        p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0)
        for c in p.constraints: c.mute = True
for kb in me.shape_keys.key_blocks[1:]: kb.value = vals.get(kb.name, 0.0)
bpy.context.view_layer.update()
Hb = arm.pose.bones['mixamorig:Head']; TM = arm.matrix_world @ Hb.matrix @ Hb.bone.matrix_local.inverted() @ arm.matrix_world.inverted() @ ob.matrix_world; TR = TM.to_3x3().normalized()   # body (canonical) rest -> posed world
dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).to_mesh()
NLF = min(p.index for p in me.polygons if p.vertices[0] >= NV0)
bvh = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in em.vertices], [tuple(p.vertices) for p in em.polygons])
res = {}
IMG = os.environ.get('IMG')
for s in ('L', 'R'):
    f = rep[s]['frame']; c = TM @ Vector(f['c']); n0 = Vector(f['n']); up0 = Vector(f['up']); rt0 = Vector(f['rt'])
    tot = 0; worst = (0, None)
    for el in range(-60, 46, 15):
        for az in range(-75, 76, 15):
            e, z_ = math.radians(el), math.radians(az)
            d = (n0 * (math.cos(e) * math.cos(z_)) + rt0 * (math.cos(e) * math.sin(z_)) + up0 * math.sin(e)).normalized()
            d = TR @ d; upv = TR @ up0; u = d.cross(upv).normalized(); v = u.cross(d).normalized()
            k = 0
            want = IMG and f'{s}:{el},{az}' in IMG.split(';')
            if IMG and not want: continue
            I_ = np.arange(-0.055, 0.0551, 0.0007); J_ = np.arange(-0.045, 0.0451, 0.0007); im = np.ones((len(J_), len(I_), 4), np.float32)
            for jj, j in enumerate(J_):
                for ii, i in enumerate(I_):
                    o = c + u * float(i) + v * float(j) + d * 0.3
                    loc, nn, fi, dist = bvh.ray_cast(o, -d, 0.6)
                    if fi is not None and fi in eyef_s[s]: k += 1; im[jj, ii, :3] = (1, 0, 1)
                    elif fi is not None:
                        sh = 0.35 + 0.6 * abs(nn.dot(d)); im[jj, ii, :3] = ((0.55, 0.4, 0.75) if fi >= NLF else (sh, sh * 0.92, sh * 0.85))
                    else: im[jj, ii, :3] = (0.8, 0.9, 1)
            if want:
                bi = bpy.data.images.new('h', len(I_), len(J_)); bi.pixels[:] = im.ravel(); bi.filepath_raw = os.path.join(os.path.dirname(out), f'ev_{s}_{el}_{az}.png'); bi.file_format = 'PNG'; bi.save()
            tot += k
            if k > worst[0]: worst = (k, (el, az))
    res[s] = {'rays_on_eye': tot, 'worst_view': worst}
print('EYEVIS', POSE or 'bind', vals, json.dumps(res))
json.dump({'pose': POSE or 'bind', 'keys': vals, 'eye_faces': len(eyef), 'result': res}, open(out, 'w'))
