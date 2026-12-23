"""ULTRA rivals, the light model inside the Ultra file gets the colours of the fine one, so that nobody sees the change at 10 m (today's Rob is three times darker than the fine one):
blender -b --factory-startup -P rv_lod.py -- <work> who …      <who>-full.glb + <who>-body.npz + riv/<who>-mtb.jpeg  ->  <who>-lod.webp (1024, on today's own layout)"""
import sys, json, struct, numpy as np, OpenImageIO as oiio
from mathutils.bvhtree import BVHTree
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def glb(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = CT[a['componentType']]; c = NC[a['type']]; z = t().itemsize; r = np.ndarray((a['count'], c), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or c * z, z)).copy(); return r / np.iinfo(t).max if a.get('normalized') else r.astype(float)
    return j, acc, B
def pic(p): return lin(oiio.ImageBuf(p).get_pixels(oiio.FLOAT)[:, :, :3])
def look(I, uv):          # between four pixels
    h, w = I.shape[:2]; x, y = uv[:, 0] % 1 * w - .5, uv[:, 1] % 1 * h - .5; i, k = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - i)[:, None], (y - k)[:, None]; g = lambda q, r: I[np.clip(q, 0, h - 1), np.clip(r, 0, w - 1)]; return (g(k, i) * (1 - a) + g(k, i + 1) * a) * (1 - b) + (g(k + 1, i) * (1 - a) + g(k + 1, i + 1) * a) * b
def main(D, who, S=1024):
    j, acc, B = glb(f'{D}/{who}-full.glb'); p = j['meshes'][next(x for x in j['nodes'] if x.get('name') == 'Body')['mesh']]['primitives'][0]; P, U, F = acc(p['attributes']['POSITION']), acc(p['attributes']['TEXCOORD_0']) * S - .5, acc(p['indices']).reshape(-1, 3).astype(int); v = j['bufferViews'][j['images'][0]['bufferView']]; old = f'{D}/{who}-today.jpg'; open(old, 'wb').write(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]); was = pic(old); assert was.shape[0] == S
    pos = np.zeros((S, S, 3)); nor = np.zeros((S, S, 3)); own = np.zeros((S, S), bool)          # which place of him every pixel is (half a pixel over the edge of each face)
    for f in F:
        u = U[f]; x0, y0 = np.maximum(np.floor(u.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(u.max(0)).astype(int) + 1, S - 1); e1, e2 = u[1] - u[0], u[2] - u[0]; d = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); q = np.stack([X, Y], -1) - u[0]; b = (q[..., 0] * e2[1] - q[..., 1] * e2[0]) / d; c = (e1[0] * q[..., 1] - e1[1] * q[..., 0]) / d; w = np.stack([1 - b - c, b, c], -1); h = abs(d) / np.array([np.linalg.norm(u[2] - u[1]), np.linalg.norm(e2), np.linalg.norm(e1)]); m = (w * h > -.75).all(-1); full = (w > -1e-6).all(-1); m &= full | ~own[Y, X]
        w = np.clip(w, 0, 1); w /= w.sum(-1, keepdims=True); pos[Y[m], X[m]] = w[m] @ P[f]; nor[Y[m], X[m]] = unit(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])); own[Y[m], X[m]] = True
    Q = np.load(f'{D}/{who}-body.npz'); nb = int(Q['nb']); V, G, uv, C = Q['V'], Q['F'][nb:], Q['uv'], Q['C']; I = pic(f'{D}/riv/{who}-mtb.jpeg'); t = BVHTree.FromPolygons(V.tolist(), G.tolist()); fn = unit(np.cross(V[G[:, 1]] - V[G[:, 0]], V[G[:, 2]] - V[G[:, 0]])); y, x = np.nonzero(own); pp, nn = pos[y, x], nor[y, x]; at = np.zeros((len(y), 3)); fi = np.full(len(y), -1)
    for i in range(len(y)):          # the nearest place of the fine body that looks the same way
        best = 9
        for l, n, k, e in t.find_nearest_range(pp[i], .012):
            if e < best and fn[k] @ nn[i] > .3: best, at[i], fi[i] = e, l, k
    ok = fi >= 0; T = V[G[fi]]; a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); L = np.maximum((n * n).sum(1), 1e-20); w1 = (np.cross(at - a, c - a) * n).sum(1) / L; w2 = (np.cross(b - a, at - a) * n).sum(1) / L; w = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1); w /= w.sum(1, keepdims=True)
    new = look(I, (uv[G[fi]] * w[..., None]).sum(1)) * (C[G[fi]] * w[..., None]).sum(1); have = was[y, x]; gain = np.median(new[ok].mean(1) / np.maximum(have[ok].mean(1), .004)); new = np.where(ok[:, None], new, np.clip(have * gain, 0, 1)); O = np.zeros((S, S, 3)); O[y, x] = new; full = own.copy()
    for _ in range(12):          # a rim round every piece, for the smaller steps of the picture
        s, k = np.zeros_like(O), np.zeros((S, S))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): r = np.roll(full, (dy, dx), (0, 1)); s += np.roll(O, (dy, dx), (0, 1)) * r[..., None]; k += r
        g = ~full & (k > 0); O[g] = s[g] / k[g][:, None]; full |= g
    O[~full] = new.mean(0); A = np.clip(srgb(O) * 255 + .5, 0, 255).astype(np.uint8); np.save(f'{D}/{who}-lod.npy', A); s = oiio.ImageSpec(S, S, 3, 'uint8'); s.attribute('Compression', 'webp:88'); q = oiio.ImageBuf(s); q.set_pixels(q.roi, A.copy()); assert q.write(f'{D}/{who}-lod.webp'), q.geterror(); print('LOD', who, 'pixels', len(y), 'without a twin', round(float(1 - ok.mean()), 4), 'today x', round(float(gain), 2), 'mean before', have.mean(0).round(3), 'after', new.mean(0).round(3), flush=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for w in a[1:]: main(a[0], w)
