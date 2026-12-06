# dump.py <rig.json> <out_dir> : RacLow (skinned) -> mesh.json (Armature-space glTF arrays, loop-split by uv/normal), jpeg pictures
import bpy, sys, os, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
R = json.load(open(a[0])); OUTD = a[1]
XOFF, ZG = R['xoff'], R['zg']
lo = bpy.data.objects['RacLow']; me = lo.data
me.calc_loop_triangles()
JN = [n[10:] for n in R['joints']]; JI = {n: i for i, n in enumerate(JN)}
vg = {g.index: g.name[10:] for g in lo.vertex_groups}
uv = me.uv_layers.active.data
# smooth normals (corner normals; mesh is smooth shaded)
cn = me.corner_normals
key2i = {}; pos = []; nor = []; uvs = []; jo = []; we = []; idx = []
def b2a(v): return [v[0] + XOFF, v[2] + ZG, -v[1]]
def n2a(v): return [v[0], v[2], -v[1]]
for lt in me.loop_triangles:
    tri = []
    for li in lt.loops:
        vi = me.loops[li].vertex_index
        u = uv[li].uv; n = cn[li].vector
        k = (vi, round(u[0], 6), round(u[1], 6), round(n[0], 4), round(n[1], 4), round(n[2], 4))
        if k not in key2i:
            key2i[k] = len(pos)
            v = me.vertices[vi]
            pos.append(b2a(v.co)); nor.append(n2a(n)); uvs.append([u[0], 1 - u[1]])
            gs = sorted([(vg[g.group], g.weight) for g in v.groups if g.weight > 0], key=lambda x: -x[1])[:4]
            s = sum(w for _, w in gs)
            j4 = [JI[n_] for n_, _ in gs] + [0] * (4 - len(gs)); w4 = [w / s for _, w in gs] + [0.0] * (4 - len(gs))
            jo.append(j4); we.append(w4)
        tri.append(key2i[k])
    idx.append(tri)
# glTF winding: Blender CCW kept (the axis change is a proper rotation)
json.dump({'pos': pos, 'nor': nor, 'uv': uvs, 'joints': jo, 'weights': we, 'idx': idx}, open(os.path.join(OUTD, 'mesh.json'), 'w'))
print('DUMP verts', len(pos), 'tris', len(idx), 'blender verts', len(me.vertices))
sc = bpy.context.scene
for nm, res in (('rac_color', 2048), ('rac_normal', 2048), ('rac_color', 1024)):
    im = bpy.data.images[nm]
    im2 = im.copy()
    if res != im2.size[0]: im2.scale(res, res)
    out = os.path.join(OUTD, f'{nm}_{res}.jpg')
    im2.filepath_raw = out; im2.file_format = 'JPEG'
    im2.save(filepath=out, quality=92 if 'normal' in nm else 90)
    print('DUMP img', out, os.path.getsize(out))
