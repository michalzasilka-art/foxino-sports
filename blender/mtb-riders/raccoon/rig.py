# rig.py <hare_dec.glb> <joints_rac.json> <in.blend low> <out.blend> <out rig.json>
# Builds the raccoon's 65-joint Mixamo skeleton from hare-ride's skeleton (same names / hierarchy / local rotations),
# bind frames = hare's bind frames swung onto the raccoon's bone directions, bone-heat weights on RacLow.
import bpy, sys, json, math
import numpy as np
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-ready')
from rd_lib import Gltf, world
from mathutils import Matrix, Vector, Quaternion
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
HARE, JR, OUTB, OUTJ = a[0], a[1], a[2], a[3]
XOFF, ZG = -0.04, 0.4905
def b2a(v): return Vector((v[0] + XOFF, v[2] + ZG, -v[1]))       # Blender (Tripo) -> Armature space (glTF axes)
def a2b(v): return Vector((v[0] - XOFF, -v[2], v[1] - ZG))
g = Gltf(HARE)
sk = g.j['skins'][0]; JN = [g.names[j] for j in sk['joints']]; S = lambda n: n[10:]
ibm = g.acc(sk['inverseBindMatrices'])
AW = world(g, None, g.node('Armature'), 0); Ai = AW.inverted()
Bh, Ph, par = {}, {}, {}
for k, j in enumerate(sk['joints']):
    M = Matrix([list(ibm[k][c * 4:(c + 1) * 4]) for c in range(4)]).transposed()
    W = Ai @ M.inverted(); n = S(g.names[j])
    Bh[n] = W.to_quaternion(); Ph[n] = W.translation.copy()
    par[n] = S(g.names[g.parent[j]]) if g.names[g.parent[j]].startswith('mixamorig') else None
kids = {}
for n, p in par.items(): kids.setdefault(p, []).append(n)
def prim(n):
    c = kids.get(n, [])
    if not c: return None
    pref = {'Hips': 'Spine', 'Spine2': 'Neck', 'LeftHand': 'LeftHandMiddle1', 'RightHand': 'RightHandMiddle1'}
    return pref.get(n, c[0])
JRd = json.load(open(JR))
Pr = {}
for k, v in JRd.items():
    if k.startswith('_'): continue
    Pr[k] = b2a(v)
    if k.startswith('Left'):
        Pr['Right' + k[4:]] = b2a((v[0], -v[1], v[2]))
# order: parents before children (hare skin order is not guaranteed)
order = []; 
def walk(n):
    order.append(n)
    for c in kids.get(n, []): walk(c)
walk('Hips')
Q = {}
def anchor(n):
    for side in ('Left', 'Right'):
        if n.startswith(side + 'Hand') and n != side + 'Hand': return side + 'Hand'
    return None
for n in order:
    c = prim(n); an = anchor(n)
    if an and n not in Pr:
        mid = an + 'Middle1'
        s_ = (Pr[mid] - Pr[an]).length / (Ph[mid] - Ph[an]).length
        Pr[n] = Pr[an] + Q[an] @ ((Ph[n] - Ph[an]) * s_)
    if an:
        Q[n] = Q[an]
    elif c and c in Pr:
        Q[n] = Quaternion() if n == 'Hips' else (Ph[c] - Ph[n]).rotation_difference(Pr[c] - Pr[n])
    else:
        Q[n] = Q[par[n]]
# second pass for derived chains: Q from their own (derived) child direction == Q[hand], fine
Br = {n: Q[n] @ Bh[n] for n in order}
# local rest translations (raccoon) and rotations (hare's own rest values)
rig = {'joints': JN, 'order': order, 'parent': par, 'p': {}, 'q': {}, 'lt': {}, 'lr': {}, 'ibm': {}, 'xoff': XOFF, 'zg': ZG}
for n in order:
    i = g.node('mixamorig:' + n)
    rig['lr'][n] = list(g.rest(i)[1])
    if par[n] is None: lt = Pr[n]
    else: lt = Br[par[n]].inverted() @ (Pr[n] - Pr[par[n]])
    rig['lt'][n] = list(lt); rig['p'][n] = list(Pr[n]); q = Br[n]; rig['q'][n] = [q.w, q.x, q.y, q.z]
    M = AW @ (Matrix.Translation(Pr[n]) @ Br[n].to_matrix().to_4x4())
    rig['ibm'][n] = [x for col in M.inverted().transposed() for x in col]   # column-major
# ---- Blender armature in Tripo/Blender coords for bone heat
sc = bpy.context.scene
lo = bpy.data.objects['RacLow']
ad = bpy.data.armatures.new('RacArm'); ao = bpy.data.objects.new('RacArm', ad); sc.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
for o in sc.objects: o.select_set(o == ao)
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n in order:
    b = ad.edit_bones.new('mixamorig:' + n)
    h = a2b(Pr[n]); c = prim(n)
    if c: tl = a2b(Pr[c])
    else: tl = a2b(Pr[n] + Br[n] @ Vector((0, 0.025, 0)))
    if (tl - h).length < 1e-3: tl = h + Vector((0, 0, 0.02))
    b.head = h; b.tail = tl
    if par[n]: b.parent = eb[par[n]]
    eb[n] = b
bpy.ops.object.mode_set(mode='OBJECT')
END = lambda n: n.endswith('_End') or n.endswith('4')
for b in ad.bones:
    b.use_deform = not END(b.name[10:])
for o in sc.objects: o.select_set(o in (lo, ao))
bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
# unweighted verts: nearest weighted vertex
me = lo.data
vg = {g_.index: g_.name for g_ in lo.vertex_groups}
W = [dict() for _ in me.vertices]
for v in me.vertices:
    for ge in v.groups:
        if ge.weight > 1e-4: W[v.index][vg[ge.group]] = ge.weight
co = [lo.matrix_world @ v.co for v in me.vertices]
kd = KDTree(len(co))
for i, c in enumerate(co):
    if W[i]: kd.insert(c, i)
kd.balance(); nfill = 0
for i, c in enumerate(co):
    if not W[i]:
        _, j, _ = kd.find(c); W[i] = dict(W[j]); nfill += 1
# tail: rigid with Hips (TailMask from tail.py, ramped at the root)
ntail = 0
tmg = lo.vertex_groups.get('TailMask')
TM = {}
if tmg:
    for v in me.vertices:
        for ge in v.groups:
            if ge.group == tmg.index and ge.weight > 0: TM[v.index] = ge.weight
for i, t in TM.items():
    ntail += 1
    W[i] = {k: v * (1 - t) for k, v in W[i].items() if k != 'TailMask'}
    W[i]['mixamorig:Hips'] = W[i].get('mixamorig:Hips', 0) + t
for i in range(len(W)):
    W[i].pop('TailMask', None)
# limit 4, normalize
out = []
for i in range(len(W)):
    it = sorted(W[i].items(), key=lambda kv: -kv[1])[:4]
    s = sum(v for _, v in it) or 1.0
    out.append([(k, v / s) for k, v in it])
for gname in list(vg.values()):
    lo.vertex_groups[gname].remove(range(len(me.vertices)))
if tmg: lo.vertex_groups.remove(tmg)
for i, it in enumerate(out):
    for k, v in it:
        lo.vertex_groups[k].add([i], v, 'REPLACE')
rig['nfill'] = nfill; rig['ntail'] = ntail
json.dump(rig, open(OUTJ, 'w'))
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print('RIG ok joints', len(order), 'fill', nfill, 'tail', ntail, 'verts', len(me.vertices))
