# recover.py -- <ride_dec.glb> <ride_m_dec.glb> <out_dir> : rig.json + mesh.json (Armature space, de-quantised) + pictures from a built ride file
import sys, json, os, struct
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-ready')
from rd_lib import Gltf, world, trs_matrix
import numpy as np
from mathutils import Matrix, Quaternion, Vector
a = sys.argv[sys.argv.index('--') + 1:]
g = Gltf(a[0]); gm = Gltf(a[1]); OUT = a[2]
def np4(m): return np.array([list(r) for r in m])
ni = [i for i, n in enumerate(g.j['nodes']) if n.get('skin') is not None][0]
nd = g.j['nodes'][ni]; sk = g.j['skins'][nd['skin']]
JN = [g.names[j] for j in sk['joints']]
S = lambda n: n[10:]
par = {}
for j in sk['joints']:
    p = g.parent.get(j); par[S(g.names[j])] = S(g.names[p]) if p is not None and g.names[p].startswith('mixamorig') else None
kids = {}
for n, p in par.items(): kids.setdefault(p, []).append(n)
order = []
def walk(n):
    order.append(n)
    for c in kids.get(n, []): walk(c)
walk('Hips')
lt = {}; lr = {}
for n in order:
    t, r, s = g.rest(g.node('mixamorig:' + n)); lt[n] = t; lr[n] = r
AW = np4(world(g, None, g.node('Armature'), 0))
Mr = {}
for n in order:
    L = np4(trs_matrix(lt[n], lr[n], [1, 1, 1]))
    Mr[n] = L if par[n] is None else Mr[par[n]] @ L
ibm_p = g.acc(sk['inverseBindMatrices'])
Qs = []
for k, n in enumerate(JN):
    IP = ibm_p[k].reshape(4, 4).T
    Qs.append(AW @ Mr[S(n)] @ IP)
Qs = np.array(Qs); Qm = Qs.mean(0)
print('REC Qm spread', np.abs(Qs - Qm).max(), 'Qm diag', np.round(np.diag(Qm), 8), 'T', np.round(Qm[:3, 3], 6))
pr = g.j['meshes'][nd['mesh']]['primitives'][0]; at = pr['attributes']
Vq = g.acc(at['POSITION']); Vs = Vq @ Qm[:3, :3].T + Qm[:3, 3]
AWi = np.linalg.inv(AW)
Va = Vs @ AWi[:3, :3].T + AWi[:3, 3]
N = g.acc(at['NORMAL']); Na = N @ AWi[:3, :3].T; Na /= np.linalg.norm(Na, axis=1, keepdims=True)
UV = g.acc(at['TEXCOORD_0'])
tt = g.j['materials'][0]['pbrMetallicRoughness']['baseColorTexture'].get('extensions', {}).get('KHR_texture_transform')
if tt: UV = np.array(tt['offset']) + UV * np.array(tt['scale'])
Jn = g.acc(at['JOINTS_0']).astype(int); Wt = g.acc(at['WEIGHTS_0']); Wt /= Wt.sum(1, keepdims=True)
idx = g.acc(pr['indices'])[:, 0].astype(int).reshape(-1, 3)
mesh = {'pos': Va.tolist(), 'nor': Na.tolist(), 'uv': UV.tolist(), 'joints': Jn.tolist(), 'weights': Wt.tolist(), 'idx': idx.tolist()}
json.dump(mesh, open(os.path.join(OUT, 'mesh.json'), 'w'))
rig = {'joints': JN, 'order': order, 'parent': par, 'lt': lt, 'lr': lr, 'p': {}, 'q': {}, 'ibm': {}}
for n in order:
    M = Mr[n]; rig['p'][n] = M[:3, 3].tolist()
    q = Matrix(M[:3, :3].tolist()).to_quaternion(); rig['q'][n] = [q.w, q.x, q.y, q.z]
    rig['ibm'][n] = np.linalg.inv(AW @ M).T.reshape(-1).tolist()   # column-major
json.dump(rig, open(os.path.join(OUT, 'rig.json'), 'w'))
def img(gg, name):
    im = [x for x in gg.j['images'] if x['name'] == name][0]; bv = gg.j['bufferViews'][im['bufferView']]
    return gg.bin[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
open(os.path.join(OUT, 'rac_color_2048.jpg'), 'wb').write(img(g, 'raccoon_BaseColor'))
open(os.path.join(OUT, 'rac_normal_2048.jpg'), 'wb').write(img(g, 'raccoon_Normal'))
open(os.path.join(OUT, 'rac_color_1024.jpg'), 'wb').write(img(gm, 'raccoon_BaseColor'))
print('REC verts', len(Va), 'tris', len(idx), 'uv range', UV.min(0), UV.max(0), 'bbox', Va.min(0), Va.max(0))
