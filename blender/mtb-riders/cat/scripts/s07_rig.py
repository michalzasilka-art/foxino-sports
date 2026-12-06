# s07_rig.py: cat rest skeleton (glTF scene space) from the joint table + hare's rest frames, Blender armature,
# bone-heat weights with fixes, mesh arrays for the GLB writer.
#   blender -b --factory-startup -P s07_rig.py -- <hare_dec.glb> <cat_lo_baked.blend> <out_dir>
import bpy, sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
from rd_lib import Gltf, world
from catlib import *
from mathutils import Matrix, Vector, Quaternion

hare_glb, lo_blend, outd = sys.argv[sys.argv.index('--') + 1:][:3]
g = Gltf(hare_glb)
skin_joints = [g.names[i] for i in g.j['skins'][0]['joints']]
HW0 = {n[len(P):]: world(g, None, g.node(n), 0.0) for n in skin_joints}
ARMW = world(g, None, g.node('Armature'), 0.0)
Pc = {k: b2g(v) for k, v in J_B.items()}
order = [n[len(P):] for n in skin_joints]
CW0 = {}
for j in order:  # skin order is parent-before-child
    HR0 = HW0[j].to_quaternion()
    if j == 'Hips':
        C = Quaternion()
    elif j in PRIMARY:
        c = PRIMARY[j]
        dh = (HW0[c].translation - HW0[j].translation).normalized(); dc = (Pc[c] - Pc[j]).normalized()
        C = dh.rotation_difference(dc)
    else:  # leaf: keep hare's local rotation relative to the parent
        p = PARENT[j]
        q = CW0[p].to_quaternion() @ (HW0[p].to_quaternion().inverted() @ HR0)
        CW0[j] = mat_from(q.to_matrix(), Pc[j]); continue
    CW0[j] = mat_from((C @ HR0).to_matrix(), Pc[j])
local = {}
for j in order:
    Wp = ARMW if PARENT[j] is None else CW0[PARENT[j]]
    L = Wp.inverted() @ CW0[j]
    t, q, s = L.decompose()
    local[j] = {'t': list(t), 'r': [q.x, q.y, q.z, q.w]}
# lengths vs hare
def L_(W, a, b): return (W[a].translation - W[b].translation).length
cmp = {}
for a, b in (('LeftUpLeg', 'LeftLeg'), ('LeftLeg', 'LeftFoot'), ('LeftFoot', 'LeftToeBase'), ('LeftArm', 'LeftForeArm'), ('LeftForeArm', 'LeftHand'),
             ('Hips', 'Neck'), ('LeftShoulder', 'LeftArm'), ('Neck', 'Head')):
    cmp[a + '-' + b] = [round(L_(HW0, a, b), 4), round(L_(CW0, a, b), 4)]
print('LEN hare/cat', json.dumps(cmp))
rig = {'order': order, 'world_rest': {j: [list(r) for r in CW0[j]] for j in order}, 'local_rest': local,
       'hare_world_rest': {j: [list(r) for r in HW0[j]] for j in order}}

# ---------------- weights in Blender
bpy.ops.wm.open_mainfile(filepath=lo_blend)
sc = bpy.context.scene
lo = bpy.data.objects['cat_lo']
arm_d = bpy.data.armatures.new('CatRig'); arm = bpy.data.objects.new('CatRig', arm_d); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for j in order:
    b = arm_d.edit_bones.new(P + j); h = Vector(J_B[j]); b.head = h
    if j in PRIMARY: b.tail = Vector(J_B[PRIMARY[j]])
    else:
        p = PARENT[j]; d = (h - Vector(J_B[p])).normalized(); b.tail = h + d * 0.02
    if (b.tail - b.head).length < 1e-4: b.tail = b.head + Vector((0, 0, 0.01))
    eb[j] = b
for j in order:
    if PARENT[j]: eb[j].parent = eb[PARENT[j]]
    eb[j].use_deform = j in DEFORM
bpy.ops.object.mode_set(mode='OBJECT')
for o in sc.objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
me = lo.data
vg = {g_.index: g_.name[len(P):] for g_ in lo.vertex_groups}
nv = len(me.vertices); jidx = {j: i for i, j in enumerate(order)}
W = np.zeros((nv, len(order)), np.float64)
for v in me.vertices:
    for ge in v.groups:
        if ge.weight > 0: W[v.index, jidx[vg[ge.group]]] = ge.weight
co = np.array([v.co[:] for v in me.vertices])
# fixes: head + helmet rigid on Head above the chin, the tail rigid on Hips, unweighted -> nearest weighted
head = co[:, 2] > 0.790; blend = (co[:, 2] > 0.765) & ~head
W[head] = 0; W[head, jidx['Head']] = 1
tail = (co[:, 1] > 0.045) & (co[:, 2] > 0.40) & (co[:, 2] < 0.70)
W[tail] = 0; W[tail, jidx['Hips']] = 1
emp = W.sum(1) < 1e-6
if emp.any():
    good = np.where(~emp)[0]
    for i in np.where(emp)[0]:
        k = good[np.argmin(((co[good] - co[i]) ** 2).sum(1))]; W[i] = W[k]
# limit 4 + normalise
top = np.argsort(-W, axis=1)[:, :4]
J4 = top.astype(np.int32); W4 = np.take_along_axis(W, top, axis=1); W4 /= W4.sum(1, keepdims=True)
print('WEIGHTS head', int(head.sum()), 'tail', int(tail.sum()), 'empty', int(emp.sum()))
# write the fixed weights back (for the preview blend)
for g_ in list(lo.vertex_groups): lo.vertex_groups.remove(g_)
grp = {j: lo.vertex_groups.new(name=P + j) for j in order}
for i in range(nv):
    for k in range(4):
        if W4[i, k] > 1e-4: grp[order[J4[i, k]]].add([i], float(W4[i, k]), 'REPLACE')
# ---------------- mesh arrays: triangulate, split by uv, glTF space
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY'); bm.to_mesh(me); bm.free()
me.update()
uvl = me.uv_layers.active.data
me.calc_loop_triangles() if hasattr(me, 'calc_loop_triangles') else None
cn = [Vector(c.vector) for c in me.corner_normals]
keymap = {}; pos = []; nor = []; uvs = []; jj = []; ww = []; idx = []
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index; u = uvl[li].uv
        k = (vi, round(u.x, 6), round(u.y, 6))
        if k not in keymap:
            keymap[k] = len(pos)
            pos.append(list(b2g(me.vertices[vi].co))); n_ = b2g(cn[li]).normalized(); nor.append(list(n_))
            uvs.append([u.x, 1.0 - u.y]); jj.append([int(x) for x in J4[vi]]); ww.append([float(x) for x in W4[vi]])
        idx.append(keymap[k])
print('MESH tris', len(idx) // 3, 'verts', len(pos))
json.dump({'pos': pos, 'nor': nor, 'uv': uvs, 'joints': jj, 'weights': ww, 'idx': idx}, open(os.path.join(outd, 'cat_mesh.json'), 'w'))
json.dump(rig, open(os.path.join(outd, 'cat_rig.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outd, 'cat_rig.blend'))
print('RIG_DONE')
