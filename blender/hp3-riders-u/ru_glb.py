"""ULTRA Foxino, step 3: python ru_glb.py <work> <today's full file> <face.webp> <out.glb>
today's rider file (uncompressed, foxino-hp3.glb of 335ccfc) stays inside byte for byte as Body_LOD1 and BoardMesh_LOD1, without its clips (the game takes them from the file of High); beside it the new figure on the same 23 joints:
node Body: Head (picture, the three face keys), M_ToyCloth and M_ToyShiny (colours at the points)."""
import sys, os, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'hp3-riders')); import hr_rig as R
from ru_lib import BONES, ss
SHINY = ['lens', 'buckle', 'metal', 'deck', 'bolt', 'boltrim', 'goggle', 'rim', 'edge', 'side', 'side2', 'base', 'stopper']; KEYS = ['MouthClosed', 'MouthSmile', 'EyesClosed']; SH = np.array([.42, .30, .62])
short = lambda n: n.split(':')[-1].replace('mixamorig', '')
def joints(r): J = r.j['skins'][0]['joints']; return J, [short(r.name[i]) for i in J]
def world(r, T, S):
    """4 x 4 of every joint of the skin"""
    P, Q = r.fk(T, S); J, _ = joints(r); M = np.tile(np.eye(4), (len(J), 1, 1)); M[:, :3, :3] = R.qmat(Q[J]) * r.SW[J][:, None, None]; M[:, :3, 3] = P[J]; return M
def pose(r, T, S, V, N, W, inv=None):
    """points of the new figure in a pose; W in the order of BONES"""
    inv = np.linalg.inv(world(r, r.T0, r.R0)) if inv is None else inv; _, n = joints(r); M = world(r, T, S) @ inv; A = np.einsum('vj,jab->vab', W[:, [BONES.index(k) for k in n]], M); return np.einsum('vab,vb->va', A[:, :3, :3], V) + A[:, :3, 3], np.einsum('vab,vb->va', A[:, :3, :3], N)
class Glb:
    def __init__(s, j, d): s.j, s.d = j, d
    def put(s, a, typ, norm=False, target=None, mm=False):
        a = np.ascontiguousarray(a); s.j['bufferViews'].append(dict(buffer=0, byteLength=a.nbytes, **({'target': target} if target else {}))); s.d.append(a.tobytes()); q = dict(bufferView=len(s.d) - 1, componentType={'uint8': 5121, 'uint16': 5123, 'uint32': 5125, 'float32': 5126}[a.dtype.name], count=len(a) if a.ndim > 1 else a.size, type=typ)
        if norm: q['normalized'] = True
        if mm: q['min'], q['max'] = a.min(0).tolist(), a.max(0).tolist()
        s.j['accessors'].append(q); return len(s.j['accessors']) - 1
    def save(s, f):
        B = b''
        for v, d in zip(s.j['bufferViews'], s.d): v['byteOffset'] = len(B); B += d + b'\0' * (-len(d) % 4)
        s.j['buffers'] = [{'byteLength': len(B)}]; t = json.dumps(s.j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + B)
def thin(j, d):
    """what nobody uses any more goes (the clips)"""
    used = set()
    for m in j['meshes']:
        for p in m['primitives']: used |= {p['indices'], *p['attributes'].values(), *(v for t in p.get('targets', []) for v in t.values())}
    used |= {s['inverseBindMatrices'] for s in j['skins']}; ka = sorted(used); na = {a: i for i, a in enumerate(ka)}; j['accessors'] = [j['accessors'][a] for a in ka]; vu = {i['bufferView'] for i in j['images']}
    for a in j['accessors']:
        if 'bufferView' in a: vu.add(a['bufferView'])
        if 'sparse' in a: vu |= {a['sparse']['indices']['bufferView'], a['sparse']['values']['bufferView']}
    kv = sorted(vu); nv = {v: i for i, v in enumerate(kv)}; j['bufferViews'] = [j['bufferViews'][v] for v in kv]; d = [d[v] for v in kv]
    for a in j['accessors']:
        if 'bufferView' in a: a['bufferView'] = nv[a['bufferView']]
        if 'sparse' in a: a['sparse']['indices']['bufferView'] = nv[a['sparse']['indices']['bufferView']]; a['sparse']['values']['bufferView'] = nv[a['sparse']['values']['bufferView']]
    for i in j['images']: i['bufferView'] = nv[i['bufferView']]
    for m in j['meshes']:
        for p in m['primitives']:
            p['indices'] = na[p['indices']]; p['attributes'] = {k: na[v] for k, v in p['attributes'].items()}
            if 'targets' in p: p['targets'] = [{k: na[v] for k, v in t.items()} for t in p['targets']]
    for s in j['skins']: s['inverseBindMatrices'] = na[s['inverseBindMatrices']]
    return j, d
def main(D, old, webp, out):
    r = R.Rider(old); j = json.loads(json.dumps(r.j)); d = [r.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]; j.pop('animations', None); [v.pop('byteOffset', 0) for v in j['bufferViews']]; j, d = thin(j, d); names = [x.get('name', '') for x in j['nodes']]; root = names.index('Foxino')
    for n in ('Body', 'BoardMesh'): j['nodes'][names.index(n)]['name'] = n + '_LOD1'
    G = Glb(j, d); Q = np.load(D + '/body.npz'); V, N, F, C, ao, W, part, uv, nb, KP, KN = [Q[k] for k in ('V', 'N', 'F', 'C', 'ao', 'W', 'part', 'uv', 'nb', 'KP', 'KN')]; nb = int(nb); J, nm = joints(r); Wj = W[:, [BONES.index(k) for k in nm]]; top = np.argsort(-Wj, 1)[:, :4]; w4 = np.take_along_axis(Wj, top, 1); lost = 1 - w4.sum(1).min(); w4 = w4 / w4.sum(1, keepdims=True); top = np.where(w4 > 1e-4, top, 0); w4 = np.where(w4 > 1e-4, w4, 0)
    inv = np.linalg.inv(world(r, r.T0, r.R0)); j['skins'].append(dict(name='FoxinoU', joints=list(J), inverseBindMatrices=G.put(np.transpose(inv, (0, 2, 1)).reshape(-1, 16).astype(np.float32), 'MAT4'))); j['bufferViews'].append(dict(buffer=0, byteLength=os.path.getsize(webp))); d.append(open(webp, 'rb').read()); j['images'].append(dict(name='foxino-hp3-u', bufferView=len(d) - 1, mimeType='image/webp')); j['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(j['images']) - 1)))); pbr = dict(metallicFactor=0, roughnessFactor=.9)
    for m in j['materials']: m.pop('doubleSided', None)          # near, today's model only throws the shadow: with one side it throws it from its far side, so no dots of shadow on the new figure that lies a few millimetres under it
    m0 = len(j['materials']); j['materials'] += [dict(name='FoxinoU', pbrMetallicRoughness=dict(pbr, baseColorTexture=dict(index=len(j['textures']) - 1))), dict(name='M_ToyCloth', doubleSided=True, pbrMetallicRoughness=pbr), dict(name='M_ToyShiny', pbrMetallicRoughness=dict(pbr, roughnessFactor=.4))]
    def prim(ix, idx, mat, col, U=None, keys=False):
        at = dict(POSITION=G.put(V[ix].astype(np.float32), 'VEC3', target=34962, mm=True), NORMAL=G.put(R_unit(N[ix]).astype(np.float32), 'VEC3', target=34962), COLOR_0=G.put((np.clip(np.c_[col, np.ones(len(col))], 0, 1) * 65535 + .5).astype(np.uint16), 'VEC4', True, 34962), JOINTS_0=G.put(top[ix].astype(np.uint8), 'VEC4', target=34962), WEIGHTS_0=G.put(w4[ix].astype(np.float32), 'VEC4', target=34962))
        if U is not None: at['TEXCOORD_0'] = G.put(U.astype(np.float32), 'VEC2', target=34962)
        p = dict(attributes=at, indices=G.put(idx.reshape(-1).astype(np.uint32), 'SCALAR', target=34963), material=mat)
        if keys: p['targets'] = [dict(POSITION=G.put(a[ix].astype(np.float32), 'VEC3', target=34962, mm=True), NORMAL=G.put(b[ix].astype(np.float32), 'VEC3', target=34962)) for a, b in zip(KP, KN)]
        return p, len(ix)
    R_unit = lambda q: q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    h = F[nb:]; k, first, i = np.unique(np.concatenate([h.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65536)], 1), axis=0, return_index=True, return_inverse=True); ix = h.reshape(-1)[first]; t = 1 - (1 - np.clip(ao[ix] * 1.25, 0, 1)) * .55; t = np.where(np.isin(ix, np.unique(F[np.isin(part, ['lid'])])), 1, t); P1, n1 = prim(ix, i, m0, SH + (1 - SH) * t[:, None], uv.reshape(-1, 2)[first], True)
    gl = np.isin(part[:nb], SHINY); L = []
    for m, sel in ((m0 + 1, ~gl), (m0 + 2, gl)): u, i = np.unique(F[:nb][sel], return_inverse=True); L.append(prim(u, i, m, C[u]))
    j['meshes'] += [dict(name='Head', primitives=[P1], weights=[1, 0, .15], extras=dict(targetNames=KEYS)), dict(name='Wear', primitives=[p for p, _ in L])]; k = len(j['nodes']); s = len(j['skins']) - 1; j['nodes'] += [dict(name='Head_U', mesh=len(j['meshes']) - 2, skin=s), dict(name='Body', mesh=len(j['meshes']) - 1, skin=s)]; j['nodes'][root]['children'] += [k, k + 1]; G.save(out); print(os.path.basename(out), 'new', len(F), 'triangles', n1 + sum(n for _, n in L), 'points; weights cut off at most', round(float(lost), 3), os.path.getsize(out) // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:])
