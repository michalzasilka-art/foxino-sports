"""ULTRA rivals, the bodies: the finest model there is of Rob, Bruno and Holly (their mountain bike figures, sports/snow/models/mtb/*-ride.glb: the same design, the same 65 joints to the millimetre as in the Halfpipe),
made round where its outline still shows corners: every edge that bends away from the true curve gets a new point ON the curve (the largest gaps first, until the triangles are used up).
dump(base): what dump.mjs unpacked. body(who, D, full) -> dict(V, N, F, uv, W (points x 66 joints of the rider file), tex)"""
import os, sys, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'hp3-riders')]
import hr_rig as R
ROOT = os.path.dirname(os.path.dirname(HERE)); short = lambda n: n.split(':')[-1].replace('mixamorig', ''); unit = lambda q: q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-12)


def dump(base, tex=True):
    h = json.load(open(base + '.json')); a = np.fromfile(base + '.bin', np.float32); o = 0; r = {}
    for k, w, n in h['parts']: r[k] = a[o:o + n].reshape(-1, w).astype(float); o += n
    r['F'] = r['F'].astype(int); r['J'] = r['J'].astype(int); r['joints'] = [short(x) for x in h['joints']]
    b = open(os.path.join(ROOT, h['file'].replace('../', '')), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); m = next((m for m in j['materials'] if 'tripo' in m.get('name', '')), j['materials'][0])
    t = m['pbrMetallicRoughness']['baseColorTexture'].get('extensions', {}).get('KHR_texture_transform', {}); r['uv'] = r['uv'] * t.get('scale', [1, 1]) + t.get('offset', [0, 0])
    if tex:
        import OpenImageIO as oiio
        i = oiio.ImageInput.open(base + '.jpeg'); r['tex'] = np.asarray(i.read_image('uint8'))[..., :3]; i.close()
    return r


def near(P, V, F, k=14):
    """the closest place of a surface to each point: triangle and the three shares"""
    mid = V[F].mean(1); T = np.zeros(len(P), int); S = np.zeros((len(P), 3)); D = np.full(len(P), 9.)
    for i in range(0, len(P), 400):
        p = P[i:i + 400]; c = np.argpartition(((p[:, None] - mid[None]) ** 2).sum(2), k, 1)[:, :k]
        for j in range(k):
            t = c[:, j]; a, b, d = V[F[t, 0]], V[F[t, 1]], V[F[t, 2]]; ab, ad, ap = b - a, d - a, p - a; g = np.cross(ab, ad); q = (g * g).sum(1) + 1e-20; w = (np.cross(ab, ap) * g).sum(1) / q; v = (np.cross(ap, ad) * g).sum(1) / q; s = np.clip(np.stack([1 - v - w, v, w], 1), 0, 1); s /= s.sum(1, keepdims=True); e = np.linalg.norm(a * s[:, :1] + b * s[:, 1:2] + d * s[:, 2:] - p, axis=1); m = e < D[i:i + 400]; I = np.nonzero(m)[0] + i; D[I] = e[m]; T[I] = t[m]; S[I] = s[m]
    return T, S, D


def rounder(V, N, F, extra, room, big=.0006, weight=None):
    """one round: extra = list of tables that go along (uv, weights); room = how many triangles more"""
    _, w = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True); w = w.reshape(-1); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); EW = np.sort(w[E], 1); u, inv, cnt = np.unique(EW, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); fn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); own = np.tile(np.arange(len(F)), 3)
    a, b, na, nb = V[E[:, 0]], V[E[:, 1]], N[E[:, 0]], N[E[:, 1]]; d = b - a; L = np.linalg.norm(d, axis=1); mv = ((-(d * na).sum(1))[:, None] * na + ((d * nb).sum(1))[:, None] * nb) * .125          # the middle of the curve that leaves both ends along their surfaces, seen from the middle of the straight edge
    S = np.zeros((len(u), 3)); np.add.at(S, inv, mv); S /= cnt[:, None]; diff = np.zeros(len(u)); np.maximum.at(diff, inv, np.linalg.norm(mv - S[inv], axis=1)); ln = np.zeros(len(u)); ln[inv] = L; h = np.linalg.norm(S, axis=1); good = np.ones(len(u), bool); np.logical_and.at(good, inv, ((na * fn[own]).sum(1) > .35) & ((nb * fn[own]).sum(1) > .35)); wt = np.ones(len(u))
    if weight is not None: wt[inv] = weight((a + b) / 2)
    ok = (cnt == 2) & good & (diff < .35 * h + 1e-5) & (h < .16 * ln) & (h > big) & (ln > .006); s = np.where(ok, h * wt, 0); o = np.argsort(-s)[:max(0, room // 2)]; pick = np.zeros(len(u), bool); pick[o] = s[o] > 0
    key = {}; nv, nn, ne = [], [], [[] for _ in extra]; mid = np.full(len(E), -1); n0 = len(V)
    for i in np.nonzero(pick[inv])[0]:
        x, y = E[i]; k = (min(x, y), max(x, y))
        if k not in key:
            key[k] = n0 + len(nv); nv.append((V[x] + V[y]) / 2 + S[inv[i]]); m = unit(N[x] + N[y]); t = unit(V[y] - V[x]); nn.append(unit(m - t * (m @ t)) if abs(m @ t) < .5 else m); [q.append((e[x] + e[y]) / 2) for q, e in zip(ne, extra)]
        mid[i] = key[k]
    if not nv: return V, N, F, extra
    V, N = np.concatenate([V, nv]), np.concatenate([N, nn]); extra = [np.concatenate([e, q]) for e, q in zip(extra, ne)]; M = mid.reshape(3, -1).T; out = []
    for (x, y, z), (p, q, r) in zip(F.tolist(), M.tolist()):          # p between x y, q between y z, r between z x
        k = (p >= 0) + (q >= 0) + (r >= 0)
        if k == 0: out.append((x, y, z)); continue
        if k == 3: out += [(x, p, r), (p, y, q), (r, q, z), (p, q, r)]; continue
        while (k == 1 and p < 0) or (k == 2 and r >= 0): x, y, z, p, q, r = y, z, x, q, r, p
        if k == 1: out += [(x, p, z), (p, y, z)]
        elif np.linalg.norm(V[p] - V[z]) < np.linalg.norm(V[x] - V[q]): out += [(p, y, q), (x, p, z), (p, q, z)]
        else: out += [(p, y, q), (x, p, q), (x, q, z)]
    return V, N, np.array(out), extra


def body(who, D, full, room, head=None, tex=True):
    q = dump(f'{D}/riv/{who}-mtb', tex); r = R.Rider(full); J = [short(r.name[i]) for i in r.j['skins'][0]['joints']]; V, N, F, uv = q['V'], unit(q['N']), q['F'], q['uv']; W = np.zeros((len(V), len(J)))
    for c in range(4): np.add.at(W, (np.arange(len(V)), [J.index(q['joints'][i]) for i in q['J'][:, c]]), q['W'][:, c])
    W /= W.sum(1, keepdims=True); n = len(F); ex = [uv, W]; wt = (lambda p: 1 + .6 * (p[:, 1] > head)) if head else None
    for share in (.55, .75, 1.):
        V, N, F, ex = rounder(V, N, F, ex, int((room - (len(F) - n)) * share), weight=wt)
    return dict(V=V, N=N, F=F, uv=ex[0], W=ex[1] / ex[1].sum(1, keepdims=True), tex=q.get('tex'), r=r, J=J, n0=n)
