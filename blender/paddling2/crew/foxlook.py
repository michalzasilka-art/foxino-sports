"""Pictures of Foxino with his gear, bent by the game's rower: python foxlook.py <pose.json> <body.glb> <texture.npy or -> <out.png> <gear.glb,gear.glb or -> [pose:view,pose:view,..]
view = degrees round him (0 = from the front) / height; the shirt is painted purple with a white edge as in the game."""
import json, os, struct, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import pc_look as K
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


def glb(p):
    b = open(p, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; st = v.get('byteStride') or c * t.itemsize; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o)[:(a['count'] - 1) * st + c * t.itemsize], (a['count'], c * t.itemsize), (st, 1)).copy().view(t).reshape(a['count'], c)
    return j, acc


def mesh(p):
    j, acc = glb(p); q = j['meshes'][0]['primitives'][0]; a = q['attributes']; m = {k: acc(a[k]) for k in a}; m['I'] = acc(q['indices']).reshape(-1, 3).astype(int); m['j'] = j; m['acc'] = acc; return m


def bend(m, P):
    """P: the skin matrices of a pose (three.js' order)"""
    M = np.array(P).reshape(-1, 4, 4).transpose(0, 2, 1); W = m['WEIGHTS_0'].astype(float); W = W / W.sum(1, keepdims=True); S = (M[m['JOINTS_0'].astype(int)] * W[..., None, None]).sum(1)
    V = np.einsum('nij,nj->ni', S[:, :3, :3], m['POSITION']) + S[:, :3, 3]; N = np.einsum('nij,nj->ni', S[:, :3, :3], m['NORMAL']); return V, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def paint(t):
    """the game's colours: fur a deep purple"""
    a = t.astype(float); mx, mn = a.max(2), a.min(2); D = np.maximum(mx - mn, 1e-6); r, g, b = a[..., 0], a[..., 1], a[..., 2]; h = np.where(mx == r, 360 + 60 * (g - b) / D, 240 + 60 * (r - g) / D); on = (D > 36) & (g == mn) & (h > 283) & (h < 336)
    H = 266 + (h - 308) * .3; V = np.minimum(255, mx * 1.12); s = np.minimum(1, D / np.maximum(mx, 1) * 1.05); c = V * s; x = (H - 240) / 60; o = np.stack([V - c + c * x, V - c, V], -1); return np.where(on[..., None], o, a).clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    PO, BO, TX, OUT, GE = sys.argv[1:6]; VI = (sys.argv[6] if len(sys.argv) > 6 else 'rest:0,rest:50,rest:90,rest:180').split(','); size = int(os.environ.get('S', 420)); J = json.load(open(PO)); B = mesh(BO); T = paint(np.load(TX)) if TX != '-' else None; G = [mesh(g) for g in GE.split(',')] if GE != '-' else []
    row = []; zoom = float(os.environ.get('Z', 1)); hy = float(os.environ.get('Y', 0)); jn = [n for n in J['names']]; sp = jn.index('Spine2')
    for v in VI:
        p, a = v.split(':'); a, *h = a.split('/'); a = np.radians(float(a)); h = float(h[0]) if h else .25; it = []; V, N = bend(B, J['poses'][p])
        if not os.environ.get('NOBODY'): it.append((V, N, B['I'], (B['TEXCOORD_0'].astype(float), T) if T is not None else np.full(V.shape, .5)))
        for g in G: v2, n2 = bend(g, J['poses'][p]); it.append((v2, n2, g['I'], np.asarray(g['COLOR_0'], float)[:, :3]))
        M = np.array(J['poses'][p][sp]).reshape(4, 4).T; ib = B['acc'](B['j']['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); c = (M @ np.linalg.inv(ib[sp]))[:3, 3] + [0, hy, 0]
        d = 3.4 / zoom; row.append(K.render(it, c + d * np.array([np.sin(a), h, np.cos(a)]), c, 30, size, size, ss=2, shadow=False))
    n = int(os.environ.get('COLS', len(row))); row += [np.ones_like(row[0])] * (-len(row) % n); K.sheet(OUT, [row[i:i + n] for i in range(0, len(row), n)])
