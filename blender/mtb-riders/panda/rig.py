# rig.py: the Mixamo skeleton for Penny the panda (65 joints, hare-ride.glb's names and hierarchy) + skin weights.
#   blender -b panda_baked.blend -P rig.py -- <hare_decoded.glb> <out_dir>
# Joints are placed by hand from ortho grid renders and mesh slice centroids (Blender coords: the Tripo panda faces +X, left = +Y,
# feet on z=0). Each joint's rest frame = hare's rest frame (armature space) turned by the shortest arc that takes hare's bone
# direction onto ours, so hare's clip rotations retarget as world-space deltas (D = R_hare(t) R_hare_rest^-1).
# Writes <out>/rig.json (joint local TRS in glTF armature space, IBMs) and <out>/mesh.json + mesh_*.bin (the skinned body,
# glTF coords), and <out>/panda_rig.blend (armature + weighted mesh, for looking).
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[sys.argv.index('--') + 1:]
HARE, OUT = args[0], args[1]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
from rd_lib import Gltf, trs_matrix

P = 'mixamorig:'
# ---- joint positions, Blender coords, left side (+Y); the right side mirrors y -> -y
J = {
    'Hips': (-0.005, 0, 0.425), 'Spine': (-0.004, 0, 0.475), 'Spine1': (-0.002, 0, 0.530), 'Spine2': (0.0, 0, 0.590),
    'Neck': (-0.004, 0, 0.684), 'Head': (0.0, 0, 0.722), 'HeadTop_End': (0.0, 0, 0.975),
    'LeftShoulder': (-0.010, 0.026, 0.655), 'LeftArm': (-0.018, 0.106, 0.675), 'LeftForeArm': (-0.025, 0.212, 0.673),
    'LeftHand': (-0.013, 0.316, 0.683),
    'LeftHandThumb1': (0.008, 0.330, 0.676), 'LeftHandThumb2': (0.016, 0.347, 0.670), 'LeftHandThumb3': (0.022, 0.362, 0.666), 'LeftHandThumb4': (0.029, 0.377, 0.664),
    'LeftHandIndex1': (0.006, 0.370, 0.686), 'LeftHandIndex2': (0.006, 0.386, 0.686), 'LeftHandIndex3': (0.006, 0.398, 0.686), 'LeftHandIndex4': (0.006, 0.409, 0.686),
    'LeftHandMiddle1': (-0.008, 0.372, 0.686), 'LeftHandMiddle2': (-0.008, 0.389, 0.686), 'LeftHandMiddle3': (-0.008, 0.401, 0.686), 'LeftHandMiddle4': (-0.008, 0.413, 0.686),
    'LeftHandRing1': (-0.022, 0.369, 0.686), 'LeftHandRing2': (-0.022, 0.384, 0.686), 'LeftHandRing3': (-0.022, 0.396, 0.686), 'LeftHandRing4': (-0.022, 0.407, 0.686),
    'LeftHandPinky1': (-0.034, 0.364, 0.684), 'LeftHandPinky2': (-0.034, 0.376, 0.684), 'LeftHandPinky3': (-0.034, 0.386, 0.684), 'LeftHandPinky4': (-0.034, 0.395, 0.684),
    'LeftUpLeg': (-0.006, 0.048, 0.415), 'LeftLeg': (-0.006, 0.052, 0.252), 'LeftFoot': (-0.018, 0.058, 0.078),
    'LeftToeBase': (0.045, 0.062, 0.026), 'LeftToe_End': (0.094, 0.064, 0.024),
}
for k in list(J):
    if k.startswith('Left'):
        x, y, z = J[k]; J['Right' + k[4:]] = (x, -y, z)
MAIN = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head', 'Head': 'HeadTop_End'}
for s in ('Left', 'Right'):
    MAIN.update({s + 'Shoulder': s + 'Arm', s + 'Arm': s + 'ForeArm', s + 'ForeArm': s + 'Hand', s + 'Hand': s + 'HandMiddle1',
                 s + 'UpLeg': s + 'Leg', s + 'Leg': s + 'Foot', s + 'Foot': s + 'ToeBase', s + 'ToeBase': s + 'Toe_End'})
    for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        for i in (1, 2, 3):
            MAIN[f'{s}Hand{f}{i}'] = f'{s}Hand{f}{i + 1}'

def b2g(v):
    return Vector((v[0], v[2], -v[1]))
def g2b(v):
    return Vector((v[0], -v[2], v[1]))

g = Gltf(HARE)
names = [n for n in g.names if n.startswith(P)]
skin = g.j['skins'][0]
joint_order = [g.names[i] for i in skin['joints']]
arm_i = g.node('Armature')
parent = {}
for n in names:
    pi = g.parent[g.node(n)]
    parent[n] = g.names[pi] if g.names[pi].startswith(P) else None

# hare rest world (armature space, glTF)
HW = {}
def hw(n):
    if n in HW: return HW[n]
    m = trs_matrix(*g.rest(g.node(n)))
    if parent[n]: m = hw(parent[n]) @ m
    HW[n] = m; return m
for n in names: hw(n)

pos = {P + k: b2g(v) for k, v in J.items()}
assert set(pos) == set(names), set(names) ^ set(pos)
# my rest frames
R = {}
def frame(n):
    if n in R: return R[n]
    k = n[len(P):]
    Rh = HW[n].to_quaternion()
    if k in MAIN:
        c = P + MAIN[k]
        dh = (HW[c].translation - HW[n].translation).normalized(); dp = (pos[c] - pos[n]).normalized()
        R[n] = (dh.rotation_difference(dp) @ Rh).normalized()
    else:   # leaf: the parent's turn
        pn = parent[n]; frame(pn)
        Rhp = HW[pn].to_quaternion()
        R[n] = ((R[pn] @ Rhp.inverted()) @ Rh).normalized()
    return R[n]
for n in names: frame(n)
if True:   # Hips keeps hare's frame (no Hips rotation channel in the clips)
    R[P + 'Hips'] = HW[P + 'Hips'].to_quaternion()
W = {n: Matrix.Translation(pos[n]) @ R[n].to_matrix().to_4x4() for n in names}
rig = {'joints': {}, 'order': joint_order, 'parent': parent}
for n in names:
    L = (W[parent[n]].inverted() @ W[n]) if parent[n] else W[n]
    t, q, s = L.decompose()
    hr = g.rest(g.node(n))[1]   # node rotation = hare's own local rest rotation (clips copy hare's local rotations)
    rig['joints'][n] = {'t': list(t), 'r': hr, 'r_bind': [q.x, q.y, q.z, q.w], 'world': [list(r) for r in W[n]],
                        'ibm': [x for col in zip(*[list(r) for r in W[n].inverted()]) for x in col]}   # column-major
rig['hare_rest_world'] = {n: [list(r) for r in HW[n]] for n in names}
# hare rest check: T-pose?
print('HARE_REST LeftHand', [round(x, 3) for x in HW[P + 'LeftHand'].translation], 'LeftArm', [round(x, 3) for x in HW[P + 'LeftArm'].translation])
print('PANDA LeftHand', [round(x, 3) for x in pos[P + 'LeftHand']], 'LeftArm', [round(x, 3) for x in pos[P + 'LeftArm']])

# ---- Blender armature + automatic weights
sc = bpy.context.scene
lo = bpy.data.objects['PandaLo']
arm_d = bpy.data.armatures.new('Armature'); arm = bpy.data.objects.new('Armature', arm_d); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in sc.objects: o.select_set(False)
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n in names:   # parents first
    pass
def add(n):
    if n in eb: return eb[n]
    if parent[n]: add(parent[n])
    b = arm_d.edit_bones.new(n)
    h = g2b(pos[n]); k = n[len(P):]
    if k in MAIN:
        tl = g2b(pos[P + MAIN[k]])
        if (tl - h).length < 1e-4: tl = h + Vector((0, 0, 0.01))
    else:
        d = (h - g2b(pos[parent[n]])); tl = h + d.normalized() * max(0.008, d.length * 0.5)
    b.head = h; b.tail = tl
    if parent[n]: b.parent = eb[parent[n]]
    b.use_deform = not (k.endswith('_End') or k.endswith('4'))
    eb[n] = b; return b
for n in names: add(n)
bpy.ops.object.mode_set(mode='OBJECT')
for o in sc.objects: o.select_set(False)
lo.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
K = os.path.expanduser('~/.claude/skills/blender-character-rigging/scripts'); sys.path.insert(0, K)
import bind_mesh
print('BIND', bind_mesh.run(armature='Armature', meshes=['PandaLo'], method=os.environ.get('BIND', 'auto'), limit=4, clean=0.01))
me = lo.data
nv = len(me.vertices)
gi = {vg.index: vg.name for vg in lo.vertex_groups}
Wt = np.zeros((nv, len(joint_order)), dtype=np.float64)
jidx = {n: i for i, n in enumerate(joint_order)}
for v in me.vertices:
    for gr in v.groups:
        nm = gi[gr.group]
        if nm in jidx: Wt[v.index, jidx[nm]] = gr.weight
co = np.array([v.co[:] for v in me.vertices])
zero = Wt.sum(1) < 1e-6
print('UNWEIGHTED', int(zero.sum()))
if zero.any():   # nearest weighted vertex fills the rest
    from mathutils.kdtree import KDTree
    kd = KDTree(int((~zero).sum()))
    ids = np.where(~zero)[0]
    for i in ids: kd.insert(co[i], int(i))
    kd.balance()
    for i in np.where(zero)[0]:
        _, j, _ = kd.find(co[i]); Wt[i, :] = Wt[j, :]
# top 4, normalised
J4 = np.argsort(-Wt, axis=1)[:, :4]
W4 = np.take_along_axis(Wt, J4, 1)
W4 = W4 / W4.sum(1, keepdims=True)
W4[W4 < 1e-4] = 0; W4 = W4 / W4.sum(1, keepdims=True)
# write back the cleaned weights so the Blender file matches the export
for vg in lo.vertex_groups: vg.remove(range(nv))
for i in range(nv):
    for k in range(4):
        if W4[i, k] > 0: lo.vertex_groups[joint_order[J4[i, k]]].add([i], float(W4[i, k]), 'REPLACE')
# ---- export the body: one vertex per unique (vertex, uv, normal) corner
me.calc_loop_triangles()
uvl = me.uv_layers.active.data
corner_key = {}; vp = []; vn = []; vt = []; vj = []; vw = []; idx = []
ln = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get('vector', ln); ln = ln.reshape(-1, 3)
for tri in me.loop_triangles:
    for li in tri.loops:
        vi = me.loops[li].vertex_index; uv = uvl[li].uv; nrm = ln[li]
        key = (vi, round(uv[0], 6), round(uv[1], 6), round(nrm[0], 4), round(nrm[1], 4), round(nrm[2], 4))
        k = corner_key.get(key)
        if k is None:
            k = len(vp); corner_key[key] = k
            vp.append(list(b2g(co[vi]))); vn.append(list(b2g(nrm).normalized())); vt.append([uv[0], 1.0 - uv[1]])
            vj.append([int(x) for x in J4[vi]]); vw.append([float(x) for x in W4[vi]])
        idx.append(k)
os.makedirs(OUT, exist_ok=True)
def wbin(name, arr, dt):
    a = np.asarray(arr, dtype=dt); a.tofile(os.path.join(OUT, name)); return a.shape
meta = {'POSITION': wbin('mesh_pos.bin', vp, '<f4'), 'NORMAL': wbin('mesh_nrm.bin', vn, '<f4'), 'TEXCOORD_0': wbin('mesh_uv.bin', vt, '<f4'),
        'JOINTS_0': wbin('mesh_jnt.bin', vj, '<u2'), 'WEIGHTS_0': wbin('mesh_wgt.bin', vw, '<f4'), 'indices': wbin('mesh_idx.bin', idx, '<u4')}
meta['tris'] = len(idx) // 3; meta['verts'] = len(vp)
json.dump(meta, open(os.path.join(OUT, 'mesh.json'), 'w'))
json.dump(rig, open(os.path.join(OUT, 'rig.json'), 'w'))
print('RIG_DONE tris', meta['tris'], 'verts', meta['verts'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'panda_rig.blend'), compress=True)
