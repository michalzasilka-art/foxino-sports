"""python fx_glb.py <folder> <raw folder>: parts-*.npz + ao-*.npy -> raw .glb (then: node pack.cjs <raw folder>). The nodes are the football file's own (same names, same parents, same rest) + EarL, EarR, Curl.
COLOR_0: red = shade of the corners, green = which part (number in PARTS x 8); fox2.js makes the real colours from the two."""
import sys, os, json, struct, numpy as np, fx_rig as R
PARTS = 'fur shirt trim shorts socks boots stripe bstripe band button tongue lining slining toe sole accent stud lace shoein strap dial ring'.split()          # the same list in fox2.js
SHOES = {'boots', 'tongue', 'toe', 'sole', 'accent', 'stud', 'shoein', 'strap', 'dial'}
def nodes():
    """the old file's nodes without the mesh's data; the skin's joints in the old order, the three new ones last"""
    N = []; mesh = None
    for i, q in enumerate(R.JN):
        n = {k: (list(q[k]) if k == 'children' else q[k]) for k in ('name', 'children', 'translation', 'rotation', 'scale', 'matrix') if k in q}
        if 'mesh' in q: mesh = i; n = {'name': 'Foxino', 'mesh': 0, 'skin': 0}
        N.append(n)
    head = next(i for i, q in enumerate(N) if q['name'].endswith('Head')); J = list(R.joints)
    for k in R.EXTRA:
        M = R.LOC[k]; m = M[:3, :3]; s = np.linalg.norm(m, axis=0); m = m / s; w = np.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2; assert w > .1; q = [(m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w]
        N.append({'name': k, 'translation': [round(float(v), 7) for v in M[:3, 3]], 'rotation': [float(v) for v in q]}); assert abs(s - 1).max() < 1e-4, s; N[head].setdefault('children', []).append(len(N) - 1); J.append(len(N) - 1)
    return N, J
def write(D, name, out):
    Q = np.load(D + f'/parts-{name}.npz'); V, Nn, T, p, uv, Jt, Wt = [Q[k] for k in 'V N T p uv J W'.split()]; nh = int(Q['nh']); ao = np.load(D + f'/ao-{name}.npy'); low = name.endswith('low'); nodeL, J = nodes()
    # at sharp creases (ears, curl, tufts) the soft normal of a point can look away from one of its faces: that corner gets a normal of its own
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); f /= np.linalg.norm(f, axis=1, keepdims=True); CN = R.unit(Nn)[T]; d = (CN * f[:, None]).sum(2); bad = d < .12; CN[bad] = R.unit(CN + f[:, None] * (np.maximum(0, .22 - d) + .0)[..., None])[bad]; print('  corners with a normal of their own', int(bad.sum()), 'worst after', round(float((CN * f[:, None]).sum(2).min()), 2))
    p = np.array(['fur' if q in ('head', 'fur') else q for q in p.tolist()]); num = np.array([PARTS.index(q) for q in p.tolist()]); B, acc, view = b'', [], []
    def put(a, typ, ct, target=None, mm=False):
        nonlocal B; a = np.ascontiguousarray(a); view.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes, **({'target': target} if target else {})}); B += a.tobytes() + b'\0' * (-a.nbytes % 4); q = {'bufferView': len(view) - 1, 'componentType': ct, 'count': len(a) if typ != 'SCALAR' else a.size, 'type': typ}
        if mm: q['min'], q['max'] = a.min(0).tolist(), a.max(0).tolist()
        acc.append(q); return len(acc) - 1
    prim = []; groups = [('M_Fur', np.arange(len(T)) < nh)] + ([('M_Wear', np.arange(len(T)) >= nh)] if low else [('M_Wear', (np.arange(len(T)) >= nh) & ~np.isin(p, list(SHOES))), ('M_Shoes', (np.arange(len(T)) >= nh) & np.isin(p, list(SHOES)))]); tot = 0
    for m, (mat, sel) in enumerate(groups):
        t = T[sel]; n = len(t); c = num[sel]; U = uv[:nh].reshape(-1, 2) if mat == 'M_Fur' else np.zeros((n * 3, 2)); k = np.concatenate([t.reshape(-1, 1).astype(float), np.repeat(c, 3)[:, None], np.round(U, 6), np.round(CN[sel].reshape(-1, 3), 4)], 1); u, ix, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); i = t.reshape(-1)[ix]; cl = np.stack([np.clip(ao[i] * 255 + .5, 0, 255), u[:, 1] * 8, np.zeros(len(i)), np.full(len(i), 255)], 1).astype(np.uint8)
        at = {'POSITION': put((V[i] + R.C).astype(np.float32), 'VEC3', 5126, 34962, True), 'NORMAL': put(R.unit(CN[sel].reshape(-1, 3)[ix]).astype(np.float32), 'VEC3', 5126, 34962), 'COLOR_0': put(cl, 'VEC4', 5121, 34962), 'JOINTS_0': put(Jt[i].astype(np.uint8), 'VEC4', 5121, 34962), 'WEIGHTS_0': put(Wt[i].astype(np.uint8), 'VEC4', 5121, 34962)}; acc[at['COLOR_0']]['normalized'] = acc[at['WEIGHTS_0']]['normalized'] = True
        if mat == 'M_Fur': at['TEXCOORD_0'] = put(U[ix].astype(np.float32), 'VEC2', 5126, 34962)
        prim.append({'attributes': at, 'indices': put(inv.reshape(-1).astype(np.uint32), 'SCALAR', 5125, 34963), 'material': m}); tot += len(i)
    ibm = put(np.array([R.INV[k].T for k in R.NAMES], np.float32).reshape(-1, 16), 'MAT4', 5126); G = {'asset': {'version': '2.0', 'generator': 'FoxSports fx_glb.py'}, 'scene': 0, 'scenes': [{'nodes': [i for i in range(len(R.JN)) if i not in R.PAR]}], 'nodes': nodeL, 'meshes': [{'name': 'Foxino', 'primitives': prim}], 'skins': [{'name': 'Armature', 'inverseBindMatrices': ibm, 'joints': J}], 'materials': [{'name': g[0], 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': .7}} for g in groups], 'accessors': acc, 'bufferViews': view, 'buffers': [{'byteLength': len(B)}]}
    j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f = os.path.join(out, 'fox2-' + name + '.glb'); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B); print('fox2-' + name, len(T), 'triangles', tot, 'points', len(prim), 'materials', os.path.getsize(f) // 1024, 'KB', 'top', round(float(V[:, 1].max()), 4), 'low', round(float(V[:, 1].min()), 4))
if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True); [write(sys.argv[1], n, sys.argv[2]) for n in ('tennis', 'ball', 'tennis-low', 'ball-low')]
