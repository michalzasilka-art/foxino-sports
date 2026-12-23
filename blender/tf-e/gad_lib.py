"""TINY TEAM 2, gadgets (Blender E): small numpy shapes with clean normals and a GLB writer. Metres; y up, z ahead (the way it works), x to his left. Every shape goes into a Mesh under one of five materials: shell colour dark metal glow"""
import json, struct, numpy as np
MATS = ['shell', 'colour', 'dark', 'metal', 'glow']; TAU = 2 * np.pi
U = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def rx(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
Z2Y = rx(-90)      # a lathe turns round z; this stands it up: its z becomes y
class Mesh:
    def __init__(s): s.p = {m: [[], [], [], 0] for m in MATS}
    def add(s, mat, V, N, T, R=None, at=(0, 0, 0), k=1):
        V, N, T = np.asarray(V, float), np.asarray(N, float), np.asarray(T, int).reshape(-1, 3); k = np.broadcast_to(np.asarray(k, float), 3); V = V * k; N = U(N / k)
        if R is not None: V = V @ R.T; N = N @ R.T
        V = V + np.asarray(at, float); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10; T = T[ok]; q = s.p[mat]; q[0].append(V); q[1].append(N); q[2].append(T + q[3]); q[3] += len(V); return s
    def join(s, o, R=None, at=(0, 0, 0), k=1):
        for m in MATS:
            if o.p[m][3]: s.add(m, np.concatenate(o.p[m][0]), np.concatenate(o.p[m][1]), np.concatenate(o.p[m][2]), R, at, k)
        return s
    def tris(s): return sum(len(t) for m in MATS for t in s.p[m][2])
    def parts(s):
        for m in MATS:
            if not s.p[m][3]: continue
            V, N, T = [np.concatenate(x) for x in s.p[m][:3]]; key = np.round(np.c_[V * 2e4, N * 60]).astype(int); _, i, j = np.unique(key, axis=0, return_index=True, return_inverse=True); T = j.reshape(-1)[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; u, k = np.unique(T, return_inverse=True); yield m, V[i][u], N[i][u], k.reshape(-1, 3)
    # ---------- round shapes. groups = lists of (r, z) from low z to high z on the outside; a new group = a hard edge
    def lathe(s, mat, groups, seg, R=None, at=(0, 0, 0), k=1, turn=0., arc=1.):
        if not isinstance(groups[0], list): groups = [groups]
        n = seg + 1; a = np.linspace(0, TAU * arc, n) + np.radians(turn); C, S = np.cos(a), np.sin(a)
        for g in groups:
            P = np.array([q[:2] for q in g], float); m = len(P); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); t = np.zeros((m, 2)); t[:-1] += d; t[1:] += d; nr, nz = t[:, 1], -t[:, 0]
            for i, q in enumerate(g):
                if len(q) > 2: nr[i], nz[i] = q[2]
                elif P[i, 0] < 1e-9: nr[i] = 0
            V = np.stack([P[:, 0:1] * C, P[:, 0:1] * S, np.repeat(P[:, 1:2], n, 1)], 2).reshape(-1, 3); N = U(np.stack([nr[:, None] * C, nr[:, None] * S, np.repeat(nz[:, None], n, 1)], 2).reshape(-1, 3)); T = []
            for i in range(m - 1):
                for j in range(seg):
                    q = i * n + j
                    if P[i, 0] > 1e-9: T.append((q, q + 1, q + n))
                    if P[i + 1, 0] > 1e-9: T.append((q + 1, q + n + 1, q + n))
            if T: s.add(mat, V, N, T, R, at, k)
        return s
    def ball(s, mat, r, seg, rings, R=None, at=(0, 0, 0), k=1, lo=-90, hi=90): return s.lathe(mat, [(r * np.cos(b) * (abs(b) < 1.5707), r * np.sin(b), (np.cos(b), np.sin(b))) for b in np.radians(np.linspace(lo, hi, rings + 1))], seg, R, at, k)
    def torus(s, mat, R0, r, seg, sec, R=None, at=(0, 0, 0), k=1, turn=0., wide=1.):
        b = np.linspace(0, TAU, sec + 1) + np.radians(turn); return s.lathe(mat, [(R0 + r * np.cos(x), r * wide * np.sin(x), (np.cos(x) * wide, np.sin(x))) for x in b], seg, R, at, k)
    # ---------- a tube along points; ends: 'round', 'flat', None (open, hidden in another part)
    def tube(s, mat, pts, rad, sec, ends=('round', 'round'), closed=False, R=None, at=(0, 0, 0), flat=1., up=None, turn=0., tan=(None, None)):   # tan = the direction at an end, so two tubes meet in one ring
        P = np.array(pts, float); n = len(P); rad = np.broadcast_to(np.asarray(rad, float), n).copy(); t = np.zeros_like(P); d = np.diff(np.r_[P, P[:1]] if closed else P, axis=0); d = U(d)
        if closed: t = U(d + np.roll(d, 1, 0))
        else:
            t[:-1] += d; t[1:] += d; t = U(t)
            if tan[0] is not None: t[0] = U(tan[0])
            if tan[1] is not None: t[-1] = U(tan[1])
        e = np.array(up, float) if up is not None else np.eye(3)[np.argmin(abs(t[0]))]; E = []
        for i in range(n):
            e = U(e - t[i] * (e @ t[i])); E.append(e)
            if up is not None: e = np.array(up, float)
        E = np.array(E); B = np.cross(t, E); a = np.linspace(0, TAU, sec + 1)[:-1] + np.radians(turn); C, S = np.cos(a), np.sin(a); rings = [(P[i], t[i], E[i], B[i], rad[i], 0.) for i in range(n)]
        if closed: rings.append(rings[0])
        else:
            CAP = {'round': ((.66, .75),), 'dome': ((.5, .866), (.866, .5))}      # round = one ring and the tip, dome = two rings and the tip
            for h, w in CAP.get(ends[0], ()): rings = [(P[0] - t[0] * rad[0] * h, t[0], E[0], B[0], rad[0] * w, -h), *rings]
            for h, w in CAP.get(ends[1], ()): rings.append((P[-1] + t[-1] * rad[-1] * h, t[-1], E[-1], B[-1], rad[-1] * w, h))
        V, N = [], []
        for c, tt, e, b, r, l in rings:
            o = C[:, None] * e * flat + S[:, None] * b; no = C[:, None] * e / flat + S[:, None] * b; V += list(c + o * r); N += list(U(U(no) * np.sqrt(1 - l * l) + tt * l))
        T = [];  m = len(rings)
        for i in range(m - 1):
            for j in range(sec): q, w = i * sec + j, i * sec + (j + 1) % sec; T += [(q, w, q + sec), (w, w + sec, q + sec)]
        if not closed:
            for k, (e0, i, sg) in enumerate(((ends[0], 0, -1), (ends[1], m - 1, 1))):
                if e0 is None: continue
                c, tt, e, b, r, l = rings[i]; tip = P[0] - t[0] * rad[0] if k == 0 else P[-1] + t[-1] * rad[-1]
                if e0 in ('round', 'dome'): q = len(V); V.append(tip); N.append(tt * sg); T += [((i * sec + (j + 1) % sec, i * sec + j, q) if k == 0 else (i * sec + j, i * sec + (j + 1) % sec, q)) for j in range(sec)]
                else:
                    q = len(V); V += V[i * sec:(i + 1) * sec]; N += [tt * sg] * sec; T += [((q, q + j + 1, q + j) if k == 0 else (q, q + j, q + j + 1)) for j in range(1, sec - 1)]
        return s.add(mat, V, N, T, R, at)
    # ---------- a flat fat shape from an outline in x, y (anticlockwise, seen from +z): a pillow with a soft edge; back=False = only the front
    def pillow(s, mat, line, thick, bevel, R=None, at=(0, 0, 0), k=1, back=True, side=None):
        L = np.array(line, float); n = len(L); d = np.roll(L, -1, 0) - L
        if (L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1]).sum() < 0: L = L[::-1]; d = np.roll(L, -1, 0) - L
        o = U(np.c_[d[:, 1], -d[:, 0]]); m = o + np.roll(o, 1, 0); m = m / np.maximum((m * o).sum(1, keepdims=True), .35); I = L - m * bevel; mu = U(m); z = thick / 2; V, N, T = [], [], []; cap = ears(I)
        for sg in (1, -1) if back else (1,):
            q = len(V); V += [(*p, 0) for p in L] + [(*p, z * sg) for p in I]; N += [(*(p * .96), .28 * sg) for p in mu] + [(*(p * .32), .95 * sg) for p in mu]
            for i in range(n): j = (i + 1) % n; f = [(q + i, q + j, q + n + i), (q + j, q + n + j, q + n + i)]; T += f if sg > 0 else [x[::-1] for x in f]
            T += [tuple(q + n + x for x in (t if sg > 0 else t[::-1])) for t in cap]
        return s.add(mat, V, N, T, R, at, k)
    def slab(s, mat, line, thick, R=None, at=(0, 0, 0)):   # the same with a sharp edge, for parts of light (nobody sees a bevel there)
        L = np.array(line, float); n = len(L)
        if (L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1]).sum() < 0: L = L[::-1]
        d = np.roll(L, -1, 0) - L; o = U(np.c_[d[:, 1], -d[:, 0]]); mu = U(o + np.roll(o, 1, 0)); z = thick / 2; T = []
        for i in range(n): j = (i + 1) % n; T += [(i, j, n + i), (j, n + j, n + i)]
        s.add(mat, np.r_[np.c_[L, np.full(n, -z)], np.c_[L, np.full(n, z)]], np.tile(np.c_[mu, np.zeros(n)], (2, 1)), T, R, at); s.flat(mat, L, R, np.asarray(at, float) + (R if R is not None else np.eye(3)) @ [0, 0, z]); K = ry(180); return s.flat(mat, L * [-1, 1], K if R is None else R @ K, np.asarray(at, float) - (R if R is not None else np.eye(3)) @ [0, 0, z])
    def flat(s, mat, line, R=None, at=(0, 0, 0), k=1):   # a sign: one side only, looks to +z
        L = np.array(line, float)
        if (L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1]).sum() < 0: L = L[::-1]
        return s.add(mat, np.c_[L, np.zeros(len(L))], [(0, 0, 1)] * len(L), ears(L), R, at, k)
def two(M, m1, m2, pts, k, rad, sec, ends, up=(0, 0, 1.)):   # one tube in two materials, the colour changes at point k
    P = np.array(pts, float); t = U(U(P[k] - P[k - 1]) + U(P[k + 1] - P[k])); rad = np.broadcast_to(np.asarray(rad, float), len(P)); M.tube(m1, P[:k + 1], rad[:k + 1], sec, (ends[0], None), up=up, tan=(None, t)); M.tube(m2, P[k:], rad[k:], sec, (None, ends[1]), up=up, tan=(t, None)); return M
def ears(P):
    P = np.asarray(P, float); ix = list(range(len(P))); T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(ix) > 3:
        best = None
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; A = cr(P[a], P[b], P[c])
            if A <= 1e-12: continue
            if any(cr(P[a], P[b], P[q]) >= -1e-12 and cr(P[b], P[c], P[q]) >= -1e-12 and cr(P[c], P[a], P[q]) >= -1e-12 for q in ix if q not in (a, b, c)): continue
            e = max(np.linalg.norm(P[a] - P[b]), np.linalg.norm(P[b] - P[c]), np.linalg.norm(P[c] - P[a])); score = A / e ** 2
            if best is None or score > best[0]: best = (score, k)
        if best is None: break
        k = best[1]; T.append((ix[k - 1], ix[k], ix[(k + 1) % len(ix)])); ix.pop(k)
    T.append(tuple(ix[:3])); return T
def soft(P, r, n=2):   # an outline with round corners
    P = np.array(P, float); o = []; m = len(P); r = np.broadcast_to(r, m)
    for i in range(m):
        a, b, c = P[i - 1], P[i], P[(i + 1) % m]; u, v = U(a - b), U(c - b); q = min(r[i], np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49)
        if q < 1e-6: o.append(b); continue
        for t in np.linspace(0, 1, n + 1): o.append((1 - t) ** 2 * (b + u * q) + 2 * t * (1 - t) * b + t * t * (b + v * q))
    return np.array(o)
circle = lambda r, n, c=(0, 0), a0=0.: np.array([(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False) + np.radians(a0)])
def turn2(P, a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.asarray(P) @ np.array([[c, s], [-s, c]])

LOOK = {'shell': ([.93, .92, .96], 0, .28), 'colour': ([.30, .10, .82], 0, .3), 'dark': ([.03, .03, .07], 0, .35), 'metal': ([.72, .75, .82], 1, .32), 'glow': ([.25, .95, 1.], 0, .5)}
def glb(path, tree, extras=None):   # tree: list of dict(name, mesh, at, extras, kids)
    J = {'asset': {'version': '2.0', 'generator': 'gad_lib.py'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'buffers': [{}], 'materials': [{'name': m, 'pbrMetallicRoughness': {'baseColorFactor': [*c, 1], 'metallicFactor': me, 'roughnessFactor': ro}, **({'emissiveFactor': c} if m == 'glow' else {})} for m, (c, me, ro) in LOOK.items()]}; B = bytearray()
    if extras: J['scenes'][0]['extras'] = extras
    def acc(a, typ, ct, target, mm=False):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': a.nbytes, 'target': target}); B.extend(a.tobytes()); J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': ct, 'count': len(a), 'type': typ, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if mm else {})}); return len(J['accessors']) - 1
    def node(t):
        n = {'name': t['name']}; i = len(J['nodes']); J['nodes'].append(n)
        if t.get('at') is not None and np.any(np.asarray(t['at'])): n['translation'] = [float(x) for x in t['at']]
        if t.get('q') is not None: n['rotation'] = [float(x) for x in t['q']]
        if t.get('extras'): n['extras'] = t['extras']
        if t.get('mesh') is not None:
            pr = []
            for m, V, N, T in t['mesh'].parts(): ix = T.astype('<u2').reshape(-1); pr.append({'attributes': {'POSITION': acc(V.astype('<f4'), 'VEC3', 5126, 34962, True), 'NORMAL': acc(N.astype('<f4'), 'VEC3', 5126, 34962)}, 'indices': acc(ix, 'SCALAR', 5123, 34963), 'material': MATS.index(m)})
            J['meshes'].append({'name': 'geo_' + t['name'], 'primitives': pr}); n['mesh'] = len(J['meshes']) - 1
        kids = [node(k) for k in t.get('kids', [])]
        if kids: n['children'] = kids
        return i
    J['scenes'][0]['nodes'] = [node(t) for t in tree]
    while len(B) % 4: B.append(0)
    J['buffers'][0]['byteLength'] = len(B); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
def look(d):   # a turn whose z is d, y as far up as possible
    d = U(d); x = U(np.cross([0, 1, 0], d)) if abs(d[1]) < .99 else np.array([1., 0, 0]); return np.stack([x, np.cross(d, x), d], 1)
def quat(m):
    t = np.trace(m); w = np.sqrt(max(0, 1 + t)) / 2
    if w > 1e-3: return np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], 4 * w * w]) / (4 * w)
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return q
