# ot_rig.py - Ollie (otter) step 3: the Mixamo skeleton (65 joints, hare-ride.glb's names and parents) and the skin weights.
#   blender -b <work_dir>/ot_baked.blend -P ot_rig.py -- <work_dir> <joints_bw.json> <hare-joints.json>
# Bones from joints_bw.json (bind = the Tripo T-pose), parents from hare's skin (hare-joints.json, joints.mjs).
# Weights: Blender bone heat, then
#  - the tail -> Hips only (the clips never rotate the Hips: the tail keeps its bent-up shape on the bike),
#  - the hanging piece behind the helmet -> Head,
#  - unweighted vertices -> the nearest weighted vertex's weights,
#  - at most 4 influences, normalised.
# Writes ot_rig.blend and ot_body.npz (glTF-ready vertex streams in the ride scene's glTF world frame).
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index('--') + 1:]
WD, JF, HF = a[0], a[1], a[2]
J = {k: Vector(v) for k, v in json.load(open(JF)).items() if not k.startswith('_')}
H = json.load(open(HF))
PAR = {k.replace('mixamorig:', ''): v['parent'].replace('mixamorig:', '') for k, v in H.items()}
ORDER = [k.replace('mixamorig:', '') for k in H.keys()]          # hare's skin joint order
assert set(ORDER) == set(J.keys()), set(ORDER) ^ set(J.keys())
CHILD = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', 'Head': 'HeadTop_End'}
for s in ('Left', 'Right'):
    CHILD.update({s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'Hand': s + 'HandMiddle1',
                  s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': s + 'Toe_End'})
    for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        for i in (1, 2, 3):
            CHILD[f'{s}Hand{f}{i}'] = f'{s}Hand{f}{i + 1}'
NODEF = lambda n: n.endswith('4') or n.endswith('_End') or 'Pinky' in n

sc = bpy.context.scene
lo = bpy.data.objects['OT_low']
# clean-up for asset-qa: collapse the decimate's slivers (they turn degenerate or zero-UV-area after gltfpack's quantization) on their shortest
# edge; the baked UVs of every other face stay as they are
def _uv_area(f, uvl):
    p = [l[uvl].uv for l in f.loops]
    return abs(sum(p[i].x * p[(i + 1) % len(p)].y - p[(i + 1) % len(p)].x * p[i].y for i in range(len(p))))
bm = bmesh.new(); bm.from_mesh(lo.data); uvl = bm.loops.layers.uv.active
n_fix = 0
for _ in range(60):
    bad = [f for f in bm.faces if f.calc_area() < 3e-8 or _uv_area(f, uvl) < 4e-7 or min(e.calc_length() for e in f.edges) < 3e-4]
    if not bad: break
    f = bad[0]; e = min(f.edges, key=lambda e: e.calc_length())
    bmesh.ops.collapse(bm, edges=[e], uvs=True); n_fix += 1
bm.to_mesh(lo.data); bm.free(); lo.data.update()
print('OT slivers collapsed', n_fix, 'tris', sum(len(p.vertices) - 2 for p in lo.data.polygons))
ad = bpy.data.armatures.new('Armature'); arm = bpy.data.objects.new('Armature', ad); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in sc.objects: o.select_set(o == arm)
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n in ORDER:
    b = ad.edit_bones.new('mixamorig:' + n); b.head = J[n]
    if n in CHILD:
        b.tail = J[CHILD[n]]
    else:   # leaf: continue the parent's direction
        p = PAR[n]; d = (J[n] - J[p]).normalized(); b.tail = J[n] + d * (0.03 if n == 'HeadTop_End' else 0.012)
    if (b.tail - b.head).length < 1e-4: b.tail = b.head + Vector((0, 0, 0.01))
    b.use_deform = not NODEF(n)
    eb[n] = b
for n in ORDER:
    if PAR[n] in eb: eb[n].parent = eb[PAR[n]]
bpy.ops.object.mode_set(mode='OBJECT')

# bone heat
for o in sc.objects: o.select_set(o in (lo, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
me = lo.data; nv = len(me.vertices)
P = np.array([v.co[:] for v in me.vertices])
gname = {g.index: g.name.replace('mixamorig:', '') for g in lo.vertex_groups}
W = np.zeros((nv, len(ORDER)))
col = {n: i for i, n in enumerate(ORDER)}
for v in me.vertices:
    for g in v.groups:
        n = gname[g.group]
        if n in col and g.weight > 0: W[v.index, col[n]] = g.weight
heat_zero = int((W.sum(1) < 1e-6).sum())
# tail -> Hips, the piece behind the helmet -> Head
tail = (P[:, 1] > 0.012) & (P[:, 2] > 0.36) & (P[:, 2] < 0.66) & (np.abs(P[:, 0]) < 0.07)
W[tail] = 0; W[tail, col['Hips']] = 1.0
back = (P[:, 1] > 0.0) & (P[:, 2] > 0.69) & (np.abs(P[:, 0]) < 0.07)
W[back] = 0; W[back, col['Head']] = 1.0
# fill empties from the nearest weighted vertex
ok = W.sum(1) > 1e-6
kd = KDTree(int(ok.sum()))
idx = np.nonzero(ok)[0]
for k, i in enumerate(idx): kd.insert(P[i], k)
kd.balance()
for i in np.nonzero(~ok)[0]:
    _, k, _ = kd.find(P[i]); W[i] = W[idx[k]]
# 4 influences, normalised
top = np.argsort(-W, axis=1)[:, :4]
Wt = np.take_along_axis(W, top, 1); Wt[Wt < 0.01] = 0
Wt /= Wt.sum(1, keepdims=True)
print('OT weights: heat-empty', heat_zero, 'tail', int(tail.sum()), 'back-of-head', int(back.sum()), 'max infl used', int((Wt > 0).sum(1).max()))
# write back to the vertex groups (for Blender previews)
for g in list(lo.vertex_groups): lo.vertex_groups.remove(g)
vgs = {n: lo.vertex_groups.new(name='mixamorig:' + n) for n in ORDER}
for i in range(nv):
    for c in range(4):
        if Wt[i, c] > 0: vgs[ORDER[top[i, c]]].add([i], float(Wt[i, c]), 'REPLACE')

# glTF vertex streams: split by (position, normal, uv); glTF world = (x, z, -y) of the Blender ride frame
me.calc_loop_triangles()
uvl = me.uv_layers.active.data
lt = me.loop_triangles
corner_n = np.array([l.vector[:] for l in me.corner_normals]) if hasattr(me, 'corner_normals') else None
key2v = {}; pos = []; nor = []; uv = []; jo = []; we = []; ind = []
for t in lt:
    for li, vi in zip(t.loops, t.vertices):
        n = Vector(corner_n[li]) if corner_n is not None else me.loops[li].normal
        u = uvl[li].uv
        k = (vi, round(n.x, 4), round(n.y, 4), round(n.z, 4), round(u.x, 6), round(u.y, 6))
        if k not in key2v:
            key2v[k] = len(pos); c = me.vertices[vi].co
            pos.append((c.x, c.z, -c.y)); nor.append((n.x, n.z, -n.y)); uv.append((u.x, 1.0 - u.y))
            jo.append(top[vi]); we.append(Wt[vi])
        ind.append(key2v[k])
pos = np.array(pos, np.float32); nor = np.array(nor, np.float32); nor /= np.linalg.norm(nor, axis=1, keepdims=True)
np.savez(os.path.join(WD, 'ot_body.npz'), pos=pos, nor=nor, uv=np.array(uv, np.float32), joints=np.array(jo, np.uint16),
         weights=np.array(we, np.float32), ind=np.array(ind, np.uint32), order=np.array(ORDER), bind_ok=np.array([1]))
json.dump({'pos': pos.round(6).tolist(), 'nor': nor.round(5).tolist(), 'uv': np.array(uv).round(6).tolist(), 'joints': np.array(jo).tolist(), 'weights': np.array(we).round(5).tolist(), 'ind': ind},
          open(os.path.join(WD, 'ot_body.json'), 'w'))
print('OT body', len(pos), 'verts', len(ind) // 3, 'tris', 'bbox', pos.min(0).round(3), pos.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WD, 'ot_rig.blend'))
print('OT_RIG_DONE')
