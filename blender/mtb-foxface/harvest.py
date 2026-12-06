# harvest.py: face blend (Body with the 5 face keys, new mouth-line + lid geometry, unified lip weights) -> face.json for inject.cjs
# blender -b anim_face.blend -P harvest.py -- dec.glb map.json face.json
# Everything is written in the GLB's own units: POSITION deltas in quantised units (node scale), UVs as raw uint16, joints as skin indices.
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltflib import GLB
a = sys.argv[sys.argv.index('--') + 1:]
g = GLB(a[0]); mp = json.load(open(a[1])); out = a[2]
KEYS = ['MouthClosed', 'MouthSmile', 'EyesClosed', 'EyeClosedL', 'EyeClosedR']
ob = bpy.data.objects['Body']; me = ob.data; arm = bpy.data.objects['Foxino']
for o in bpy.context.scene.objects:
    if o.animation_data: o.animation_data.action = None
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
prim = g.j['meshes'][0]['primitives'][0]; node0 = g.j['nodes'][0]
T0 = np.array(node0['translation']); S0 = node0['scale'][0]
Q = g.acc(prim['attributes']['POSITION'], raw=True).astype(np.int64)[:, :3]
NRM = g.acc(prim['attributes']['NORMAL'], raw=True)[:, :3]
UVQ = g.acc(prim['attributes']['TEXCOORD_0'], raw=True)
JQ = g.acc(prim['attributes']['JOINTS_0'], raw=True); WQ = g.acc(prim['attributes']['WEIGHTS_0'], raw=True)
NG = len(Q); gmap = np.array(mp['gmap']); NB = mp['NB']
uvL, uvS = np.array(mp['uvL']), np.array(mp['uvS'])
joints = [g.j['nodes'][k]['name'] for k in g.j['skins'][0]['joints']]; jidx = {n: i for i, n in enumerate(joints)}
c2g = lambda c: np.stack([c[..., 0], c[..., 2], -c[..., 1]], -1)            # canonical (Blender Body) -> glTF node-local
# ---- sanity: the basis matches the GLB vertices -------------------------------------------------------------------
B = np.array([v.co[:] for v in me.vertices]); NV = len(B)
G = T0 + Q * S0
err = np.abs(c2g(B[gmap]) - G).max()
print('HARVEST basis vs GLB max err m', err, 'Body verts', NV, 'old', NB, 'new', NV - NB)
assert err < 1e-5
# ---- key positions and normals --------------------------------------------------------------------------------------
kb = me.shape_keys.key_blocks
def state(vals):
    for k in kb[1:]: k.value = vals.get(k.name, 0.0)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
    m = ev.to_mesh(); m.calc_normals_split() if hasattr(m, 'calc_normals_split') else None
    co = np.array([v.co[:] for v in m.vertices]); nn = np.array([v.normal[:] for v in m.vertices]); ev.to_mesh_clear(); return co, nn
# evaluate with the armature off (rest = bind): mute the modifier
for md in ob.modifiers: md.show_viewport = False
B0, N0 = state({})
keys = {}
for k in KEYS:
    Ck, Nk = state({k: 1.0})
    keys[k] = (Ck - B0, Nk - N0)
for k in kb[1:]: k.value = 0.0
# ---- original vertices: sparse deltas -----------------------------------------------------------------------------
res = {'NG': NG, 'keys': KEYS, 'targets': {}}
for k in KEYS:
    dP, dN = keys[k]
    dq = c2g(dP[gmap]) / S0                                       # quantised units
    dn = c2g(dN[gmap])
    mov = np.where((np.abs(dq).max(1) > 1e-3) | (np.abs(dn).max(1) > 2e-3))[0]
    res['targets'][k] = {'idx': mov.tolist(), 'dp': np.round(dq[mov], 4).tolist(), 'dn': np.round(dn[mov], 5).tolist()}
# ---- weights: the merged vertices whose skin weights the mouth unified ----------------------------------------------
gi = {gr.index: gr.name for gr in ob.vertex_groups}
def wq(v):
    w = sorted(((gr.weight, gi[gr.group]) for gr in me.vertices[v].groups if gr.weight > 0), reverse=True)[:4]
    tot = sum(x for x, _ in w); w = [(x / tot, n) for x, n in w]
    q = [int(round(x * 255)) for x, _ in w]; q[0] += 255 - sum(q)
    j = [jidx[n] for _, n in w] + [0] * (4 - len(w)); q = q + [0] * (4 - len(q))
    return j, q
def wvec(j, q):
    d = np.zeros(len(joints));
    for a_, b_ in zip(j, q): d[a_] += b_
    return d
chg = []
for gv in range(NG):
    j, q = wq(int(gmap[gv]))
    if np.abs(wvec(j, q) - wvec(JQ[gv], WQ[gv])).max() > 2: chg.append([gv, j, q])
res['weights'] = chg
print('HARVEST weights changed on', len(chg), 'GLB verts')
# ---- new vertices (mouth line, lids) and their faces ----------------------------------------------------------------
uvl = me.uv_layers.active.data
vuv = {}
for p in me.polygons:
    for li, v in zip(p.loop_indices, p.vertices):
        if v >= NB: vuv.setdefault(v, uvl[li].uv[:])
nv = list(range(NB, NV))
def uvraw(u):
    ug = (u[0] - uvL[0]) / uvS[0]; vg = 1 - (u[1] - uvL[1]) / uvS[1]
    return [int(np.clip(round(ug * 65535), 0, 65535)), int(np.clip(round(vg * 65535), 0, 65535))]
# check the UV conversion on old vertices
chk = []
for p in me.polygons[:400]:
    for li, v in zip(p.loop_indices, p.vertices):
        gvs = np.where(gmap == v)[0]
        if len(gvs) == 1: chk.append(np.abs(np.array(uvraw(uvl[li].uv[:])) - UVQ[gvs[0]].astype(int)).max())
print('HARVEST uv round-trip worst (uint16 steps)', max(chk))
newv = []
for v in nv:
    gq = np.round((c2g(B0[v]) - T0) / S0).astype(int).tolist()
    n = c2g(N0[v]); n = n / np.linalg.norm(n)
    j, q = wq(v)
    newv.append({'q': gq, 'n': [int(round(x * 127)) for x in n], 'uv': uvraw(vuv[v]), 'j': j, 'w': q})
res['new'] = newv
nf = [list(p.vertices) for p in me.polygons if min(p.vertices) >= NB]
bad = [list(p.vertices) for p in me.polygons if max(p.vertices) >= NB and min(p.vertices) < NB]
assert not bad, ('new faces touching old verts', len(bad))
assert all(len(f) == 3 for f in nf)
res['faces'] = [[NG + (v - NB) for v in f] for f in nf]
# new face order must follow the old ones (the GLB triangle list is the old faces in order, then these)
old_tris = [list(p.vertices) for p in me.polygons if max(p.vertices) < NB]
print('HARVEST new verts', len(newv), 'new tris', len(nf), 'old tris', len(old_tris))
for k in KEYS:
    dP, dN = keys[k]
    res['targets'][k]['new_dp'] = np.round(c2g(dP[NB:]) / S0, 4).tolist(); res['targets'][k]['new_dn'] = np.round(c2g(dN[NB:]), 5).tolist()
    print('HARVEST', k, 'old verts moved', len(res['targets'][k]['idx']), 'max mm', round(float(np.abs(dP).max() * 1000), 2))
json.dump(res, open(out, 'w'))
