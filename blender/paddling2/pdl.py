"""Tools for the models of PADDLING, the new one (Blender D). A mesh = [P, N, K, I]: points, normals, colours (linear), triangles.
Axes as in the game: x = to his LEFT, y up, z ahead; water at y 0. The GLB is written directly (glTF has the same axes)."""
import json
import math
import os
import struct
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

UP = np.array((0, 1.0, 0))


def hexl(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def lerp(a, b, t):
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t


def sst(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mesh(P, N, K, I):
    P = np.asarray(P, float).reshape(-1, 3)
    K = np.asarray(K, float)
    return [P, np.broadcast_to(np.asarray(N, float), P.shape).copy(), np.broadcast_to(K, P.shape).copy(), np.asarray(I, int).reshape(-1, 3)]


def tidy(m, area=1e-7):
    """no unused points, no empty faces"""
    P, N, K, I = m
    if not len(I):
        return m
    a = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1)
    I = I[a > area]
    u, i = np.unique(I, return_inverse=True)
    return [P[u], N[u], np.clip(K[u], 0, 1), i.reshape(-1, 3)]


def join(L):
    L = [m for m in L if m is not None and len(m[3])]
    if not L:
        return None
    o = np.cumsum([0] + [len(m[0]) for m in L])
    return [np.concatenate([m[k] for m in L]) for k in range(3)] + [np.concatenate([m[3] + a for m, a in zip(L, o)])]


def face(m, out=None):
    """every triangle looks the way its normals look (out: a direction, or function(points) -> directions)"""
    P, N, K, I = m
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    w = N[I].sum(1) if out is None else out(P[I].mean(1)) if callable(out) else np.broadcast_to(np.asarray(out, float), f.shape)
    return tidy([P, N, K, np.where((np.einsum("ij,ij->i", f, w) < 0)[:, None], I[:, ::-1], I)])


def mirror(m):
    P, N, K, I = m
    s = np.array((-1.0, 1, 1))
    return [P * s, N * s, K.copy(), I[:, ::-1].copy()]


def both(m):
    return join([m, mirror(m)])


def move(m, t=(0, 0, 0), R=None, s=1.0):
    P, N, K, I = m
    if R is not None:
        R = np.asarray(R, float)
        P, N = P @ R.T, N @ R.T
    return [P * s + np.asarray(t, float), N, K, I]


def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)


def grid(P, K, out, close=False, N=None, flat=False):
    """a net of points (n, m, 3) with soft normals. close: the last column meets the first"""
    P, K = np.asarray(P, float), np.broadcast_to(np.asarray(K, float), np.shape(P))
    n, m = P.shape[:2]
    if N is None:
        du, dv = np.empty_like(P), np.empty_like(P)
        du[1:-1], du[0], du[-1] = P[2:] - P[:-2], P[1] - P[0], P[-1] - P[-2]
        dv[:, 1:-1], dv[:, 0], dv[:, -1] = P[:, 2:] - P[:, :-2], P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
        if close:
            dv[:, 0] = dv[:, -1] = P[:, 1] - P[:, -2]
        N = np.cross(du, dv)
        for i in range(n):                                                          # (a row that is one point takes the normals of its neighbour)
            if np.linalg.norm(N[i], axis=1).max() < 1e-9:
                N[i] = np.cross(du[i], dv[1 if i == 0 else i - 1])
        N = unit(N)
        o = out(P) if callable(out) else np.asarray(out, float)
        N = N * np.where((N * o).sum(2) < 0, -1, 1)[..., None]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    I = np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
    r = face([P.reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), K.reshape(-1, 3).copy(), I])
    return facet(r) if flat else r


def facet(m):
    """hard edges everywhere"""
    P, N, K, I = m
    n = unit(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]))
    return [P[I].reshape(-1, 3), np.repeat(n, 3, 0), K[I].reshape(-1, 3), np.arange(len(I) * 3).reshape(-1, 3)]


def frame(T, ref=UP):
    """for the directions T: (side, over) across it, without twist jumps"""
    T = unit(T)
    A = np.cross(T, np.broadcast_to(np.asarray(ref, float), T.shape))
    A = unit(A)
    return A, np.cross(A, T)


def sweep(Q, sec, K, ref=UP, out=None, caps=(None, None), flat=False):
    """a cross section along the way Q. sec: (n, k, 2) = (side, over) for each place, closed ring; K: colour, (n, 3) or (n, k, 3); caps: colours of the ends or None"""
    Q = np.asarray(Q, float)
    n = len(Q)
    A, B = frame(np.gradient(Q, axis=0), ref)
    sec = np.broadcast_to(np.asarray(sec, float), (n, *np.shape(sec)[-2:]))
    k = sec.shape[1]
    P = Q[:, None] + A[:, None] * sec[..., :1] + B[:, None] * sec[..., 1:]
    K = np.asarray(K, float)
    K = np.broadcast_to(K if K.ndim == 3 else K[:, None] if K.ndim == 2 else K, (n, k, 3))
    PP, KK = np.concatenate([P, P[:, :1]], 1), np.concatenate([K, K[:, :1]], 1)
    c = P.mean(1, keepdims=True)
    L = [grid(PP, KK, lambda X: X - c, close=True, flat=flat)]
    for e, col in zip((0, n - 1), caps):
        if col is not None:
            t = unit(Q[e] - Q[1 if e == 0 else n - 2])
            L.append(face(mesh(P[e], t, col, [(0, i, i + 1) for i in range(1, k - 1)])))
    return join(L)


def ring(k, rx, ry=None, turn=0.5, p=2.0):
    """k points on an oval (superellipse p)"""
    a = (np.arange(k) + turn) / k * 2 * math.pi
    c, s = np.cos(a), np.sin(a)
    q = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p)
    return np.stack([c * q * rx, s * q * (rx if ry is None else ry)], 1)


def tube(Q, r, col, sides=6, caps=(None, None), flat=False):
    r = np.broadcast_to(np.asarray(r, float), len(Q))
    return sweep(Q, np.array([ring(sides, a) for a in r]), col, caps=caps, flat=flat)


def slab(c, size, col, bev=0.0, drop=(), light=None, R=None):
    """a box with softened upper edges: c = middle of its top, size = whole lengths. drop: sides that nobody sees, of 'xXzZb' (b = below)"""
    x, y, z = size[0] / 2, size[1], size[2] / 2
    lt, L = np.asarray(col if light is None else light, float), []
    b = bev
    T = [(-x + b, 0, -z + b), (x - b, 0, -z + b), (x - b, 0, z - b), (-x + b, 0, z - b)]
    L.append(mesh(T, UP, lt, [(0, 1, 2), (0, 2, 3)]))
    for key, i, j, n in (("z", 0, 1, (0, 0, -1)), ("X", 1, 2, (1, 0, 0)), ("Z", 2, 3, (0, 0, 1)), ("x", 3, 0, (-1, 0, 0))):
        if key in drop:
            continue
        n = np.array(n, float)
        S = [np.array((sx * x, -b, sz * z)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if b:
            L.append(mesh([T[i], T[j], S[j], S[i]], [UP, UP, n, n], [lt, lt, col, col], [(0, 1, 2), (0, 2, 3)]))
        L.append(mesh([S[i], S[j], S[j] + (0, b - y, 0), S[i] + (0, b - y, 0)], n, [col, col, np.asarray(col) * 0.6, np.asarray(col) * 0.6], [(0, 1, 2), (0, 2, 3)]))
    if "b" not in drop:
        L.append(mesh([(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)], -UP, np.asarray(col) * 0.45, [(0, 1, 2), (0, 2, 3)]))
    return move(join([face(m) for m in L]), c, R)


def cone(base, tip, r, col, sides=4, blunt=0.0, tipcol=None, mid=None):
    """a tooth: round at the root, blunt tip"""
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    t = unit(tip - base)
    A, B = frame(t[None], UP if abs(t[1]) < 0.9 else (0, 0, 1.0))
    a = (np.arange(sides) + 0.5) / sides * 2 * math.pi
    d = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B
    tc = col if tipcol is None else tipcol
    if mid is None:
        P = np.concatenate([base + d * r, [tip]])
        return face(mesh(P, unit(np.concatenate([d + t * r / np.linalg.norm(tip - base), [t]])), np.concatenate([np.repeat(np.asarray(col)[None], sides, 0), [tc]]), [(i, (i + 1) % sides, sides) for i in range(sides)]))
    M = base + (tip - base) * mid
    P = np.concatenate([base + d * r, M + d * r * (1 - mid * 0.55), [tip]])
    N = np.concatenate([d, unit(d + t * 0.7), [t]])
    I = [f for i in range(sides) for j in [(i + 1) % sides] for f in ((i, j, sides + j), (i, sides + j, sides + i), (sides + i, sides + j, 2 * sides))]
    return face(mesh(P, N, np.concatenate([np.repeat(np.asarray(col)[None], 2 * sides, 0), [tc]]), I))


def tuft(b, d, L, w, th, root, tip, bend=(0, 0, 0), side=None, st=(0, 0.35, 0.7), prof=(0.75, 1.0, 0.68), mid=None):
    """one flame of a mane: a curved leaf, thick in the middle, pointed. side: the direction of its width"""
    b, d, bend = np.asarray(b, float), unit(d), np.asarray(bend, float)
    Q = np.array([b + d * L * t + bend * L * t * t for t in (*st, 1.0)])
    T = unit(np.gradient(Q, axis=0))
    s = np.cross(d, UP) if side is None else np.asarray(side, float)
    A = unit(s - T * (T @ s)[:, None])
    B = np.cross(A, T)
    P, N, K, n = [], [], [], len(st)
    for i in range(n):
        for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            P.append(Q[i] + A[i] * w * prof[i] * u + B[i] * th * prof[i] * v)
            N.append(unit(A[i] * u * th * 1.6 + B[i] * v * w) if v else unit(A[i] * u))
            K.append(lerp(root, tip, (i / n) ** 0.8) * (0.72 if u else 1.0))
    P.append(Q[-1])
    N.append(T[-1])
    K.append(tip)
    I = [f for i in range(n - 1) for j in range(4) for f in ((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4), (i * 4 + j, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))] + [((n - 1) * 4 + j, (n - 1) * 4 + (j + 1) % 4, n * 4) for j in range(4)]
    return face(mesh(P, N, K, I), out=lambda X: _outw(X, Q))


def _outw(X, Q):
    """away from the line Q"""
    best, r = np.full(len(X), 1e9), np.zeros_like(X)
    for a, b in zip(Q, Q[1:]):
        t = np.clip(((X - a) @ (b - a)) / max(1e-12, (b - a) @ (b - a)), 0, 1)
        q = X - (a + (b - a) * t[:, None])
        e = np.linalg.norm(q, axis=1)
        k = e < best
        best[k], r[k] = e[k], q[k]
    return r


def eye(c, d, r, rings, seg=8, up=UP, oval=1.0):
    """an eyeball that looks along d. rings: [(angle in degrees where it ends, colour, colour at its end)]. Every ring has its own sharp colour"""
    c, d = np.asarray(c, float), unit(d)
    A = unit(np.cross(up, d))
    B = np.cross(d, A)
    a = np.arange(seg) / seg * 2 * math.pi
    R = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B * oval
    L, t0 = [], 0.0
    for deg, k0, k1 in rings:
        t1 = math.radians(deg)
        n1 = R * math.sin(t1) + d * math.cos(t1)
        if t0 == 0:
            N = np.concatenate([[d], n1])
            I = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
            K = np.concatenate([[k0], np.repeat(np.asarray(k1)[None], seg, 0)])
        else:
            n0 = R * math.sin(t0) + d * math.cos(t0)
            N = np.concatenate([n0, n1])
            K = np.concatenate([np.repeat(np.asarray(k0)[None], seg, 0), np.repeat(np.asarray(k1)[None], seg, 0)])
            I = [f for i in range(seg) for j in [(i + 1) % seg] for f in ((i, j, seg + j), (i, seg + j, seg + i))]
        L.append(face(mesh(c + N * r, unit(N), K, I)))
        t0 = t1
    return join(L)


# ---- colours with clean borders on a mesh that knows nothing of them
def split(m, phi, eps=0.12):
    """cuts every triangle along phi = 0 -> (mesh where phi < 0, mesh where phi > 0)"""
    P, N, K, I = m
    f = np.asarray(phi(P), float)
    out = ([], [])

    def lin(a, b):
        t = f[a] / (f[a] - f[b])
        return (lerp(P[a], P[b], t), unit(lerp(N[a], N[b], t)), lerp(K[a], K[b], t))
    f, P, near = f.copy(), P.copy(), {}
    e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])                   # (a corner very near to the border moves onto it: no slivers, no notches)
    for a, b in e[f[e[:, 0]] * f[e[:, 1]] < 0]:
        for i, j in ((a, b), (b, a)):
            t = f[i] / (f[i] - f[j])
            if t < eps and t < near.get(i, (1,))[0]:
                near[i] = (t, j)
    P0 = P.copy()
    for i, (t, j) in near.items():
        P[i], f[i] = lerp(P0[i], P0[j], t), 0.0
    for T in I:
        s = [np.sign(f[i]) for i in T]
        if min(s) >= 0 or max(s) <= 0:
            out[0 if sum(s) < 0 else 1].append([(P[i], N[i], K[i]) for i in T])
            continue
        A, B = [], []
        for k in range(3):
            i, j = T[k], T[(k + 1) % 3]
            v = (P[i], N[i], K[i])
            if f[i] <= 0:
                A.append(v)
            if f[i] >= 0:
                B.append(v)
            if f[i] * f[j] < 0:
                q = lin(i, j)
                A.append(q)
                B.append(q)
        for poly, o in ((A, out[0]), (B, out[1])):
            for k in range(1, len(poly) - 1):
                o.append([poly[0], poly[k], poly[k + 1]])
    return tuple(weld(o) for o in out)


def weld(T):
    """loose triangles -> a mesh"""
    if not T:
        return [np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)]
    A = np.array([[np.concatenate(v) for v in t] for t in T]).reshape(-1, 9)
    u, i = np.unique(np.round(A, 6), axis=0, return_inverse=True)
    return tidy([u[:, :3], u[:, 3:6], u[:, 6:], i.reshape(-1, 3)])


def tint(m, col):
    """col: a colour, or function(P, N) -> colours"""
    m[2] = np.clip(np.broadcast_to(col(m[0], m[1]) if callable(col) else np.asarray(col, float), m[0].shape), 0, 1).copy()
    return m


def ntri(m):
    return 0 if m is None else len(m[3]) if isinstance(m, list) and len(m) == 4 and not isinstance(m[0], tuple) else sum(len(q[3]) for _, q in m)


# ---- glTF
def write_glb(path, nodes, mats):
    """nodes: dict(name, at, mesh = [(material, mesh) ..], children). mats: {name: dict(double=False)}"""
    buf, views, acc, meshes, jn, mi = bytearray(), [], [], [], [], {n: i for i, n in enumerate(mats)}

    def put(a, target, typ, comp, mm=False):
        while len(buf) % 4:
            buf.append(0)
        b = a.tobytes()
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=target))
        buf.extend(b)
        q = dict(bufferView=len(views) - 1, componentType=comp, count=len(a) if typ != "SCALAR" else a.size, type=typ)
        if mm:
            q.update(min=[float(v) for v in a.min(0)], max=[float(v) for v in a.max(0)])
        acc.append(q)
        return len(acc) - 1

    def prim(mat, m):
        P, N, K, I = tidy(m)
        assert np.isfinite(P).all() and np.isfinite(N).all() and np.isfinite(K).all(), "NaN"
        K4 = np.concatenate([np.clip(K, 0, 1), np.ones((len(K), 1))], 1).astype(np.float32)
        return dict(attributes=dict(POSITION=put(P.astype(np.float32), 34962, "VEC3", 5126, True), NORMAL=put(unit(N).astype(np.float32), 34962, "VEC3", 5126), COLOR_0=put(K4, 34962, "VEC4", 5126)), indices=put(I.astype(np.uint32).reshape(-1), 34963, "SCALAR", 5125), material=mi[mat])

    def node(n):
        q = dict(name=n["name"])
        if n.get("at") is not None:
            q["translation"] = [float(v) for v in n["at"]]
        ms = [(a, b) for a, b in n.get("mesh") or [] if b is not None and len(b[3])]
        if ms:
            meshes.append(dict(name=n["name"], primitives=[prim(a, b) for a, b in ms]))
            q["mesh"] = len(meshes) - 1
        i = len(jn)
        jn.append(q)
        if n.get("children"):
            q["children"] = [node(c) for c in n["children"]]
        return i
    roots = [node(n) for n in nodes]
    J = dict(asset=dict(version="2.0", generator="paddling2 (Blender D)"), scene=0, scenes=[dict(nodes=roots)], nodes=jn, meshes=meshes, accessors=acc, bufferViews=views,
             materials=[dict(name=n, doubleSided=bool(m.get("double")), pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0.0, roughnessFactor=0.7)) for n, m in mats.items()], buffers=[dict(byteLength=len(buf))])
    js = json.dumps(J, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    while len(buf) % 4:
        buf.append(0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + buf)

    def tris(n):
        return sum(len(b[3]) for _, b in n.get("mesh") or [] if b is not None) + sum(tris(c) for c in n.get("children", []))
    T = {n["name"]: tris(n) for n in nodes}
    print("GLB", os.path.basename(path), os.path.getsize(path) // 1024, "KB", T, flush=True)
    return T
