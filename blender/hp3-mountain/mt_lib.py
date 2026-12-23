"""Tools for the game pieces of the mountain (parts 1 and 2 of HALFPIPE EXTREME): the course as arrays, rock from wedges, snow that lies on its ledges,
clean normals, vertex colours, and a plain GLB writer. Everything in the game's axes, in the frame of one entry of COURSE.json's `sets`:
x = to his left, y = up, z = the way he rides, metres, the origin where W.swap() puts the piece."""
import json
import math
import os
import struct
import sys
import numpy as np
from vol import Grid, decimate, noise, sst, smax, hexl

ROCK, ROCK_D, ROCK_W, ROCK_L = (hexl(h) for h in ("#6B6780", "#363248", "#80747A", "#C9BEC0"))
SNOW, SNOW_A = hexl("#F1F5FD"), hexl("#C3CFEA")
ICE, ICE_L, ICE_D, DEEP = (hexl(h) for h in ("#8FCBEA", "#D5EEFA", "#3F86BE", "#16305F"))


class Place:
    """the frame of one set piece, and the ground round it"""

    def __init__(self, C, id=None, s=None, d=0.0):
        S = C.set(id) if id else dict(s=s, d=d)
        self.C, self.s, self.d = C, S["s"], S["d"]
        self.h = C.heading(self.s) + ((math.pi / 2 if self.d >= 0 else -math.pi / 2) if S.get("face") else 0)
        self.p = C.pos(self.s, self.d)
        self.y = C.ground(self.s, self.d) if self.d else C.y(self.s)

    def loc(self, s, d, y):
        """a place on the course -> this frame"""
        x, z = self.C.pos(s, d)
        x, z, c, n = x - self.p[0], z - self.p[1], math.cos(self.h), math.sin(self.h)
        return np.array((x * c - z * n, y - self.y, x * n + z * c), np.float32)

    def patch(self, s0, s1, d0, d1, ds=0.5, dd=0.5, fn=None):
        """the ground (or fn(s, d)) as a function of x, z of this frame; the way must run straight here"""
        fn, ss, dd_ = fn or self.C.ground, np.arange(s0, s1 + ds, ds), np.arange(d0, d1 + dd, dd)
        H = np.array([[fn(float(s), float(d) or 1e-3) - self.y for d in dd_] for s in ss], np.float32)

        def f(x, z):
            a, b = np.clip((z + self.s - s0) / ds, 0, len(ss) - 1.001), np.clip((self.d - x - d0) / dd, 0, len(dd_) - 1.001)
            a, b = np.broadcast_arrays(np.asarray(a, np.float32), np.asarray(b, np.float32))
            i, j = a.astype(int), b.astype(int)
            u, v = a - i, b - j
            return (H[i, j] * (1 - v) + H[i, j + 1] * v) * (1 - u) + (H[i + 1, j] * (1 - v) + H[i + 1, j + 1] * v) * u
        return f


# ------------------------------------------------------------------ rock
def wedges(X, Y, Z, parts, seed, vox, bed=1.8, lean=(0, 0), rough=1.0):
    """broad wedges that lean on each other. parts: dict(x, z, r, top, kind 0 = a point 1 = a step that carries snow, cx, cz = the middle it leans to, foot = where it stands)"""
    X, Z = X - lean[0] * Y, Z - lean[1] * Y
    w = 0.10 * rough
    X, Z = X + w * noise(X / 1.7, Y / 2.6, Z / 1.7, seed), Z + w * noise(X / 1.7, Y / 2.6, Z / 1.7, seed + 5)
    D, rs = None, np.random.RandomState(seed)
    t = Y / bed + 0.16 * noise(X / 4, Z / 4, seed=seed + 2)
    t = np.abs(t - np.floor(t) - 0.5)
    groove = 0.09 * rough * sst(0.13, 0.0, t)
    for p in parts:
        x, z, r, top, kind = p["x"], p["z"], p["r"], p["top"], p.get("kind", 0)
        mx, mz, dy, d, a0 = p.get("cx", x), p.get("cz", z), top - Y, None, rs.uniform(0, 6.28)
        n = int(rs.choice((4, 5, 5)))
        for i in range(n):
            a = a0 + 2 * math.pi * i / n + rs.uniform(-0.32, 0.32)
            out = math.cos(a) * (x - mx) + math.sin(a) * (z - mz)
            b = math.tan(math.radians(rs.uniform(3, 10) + (6 if out > 0 else 0)))
            q = ((X - x) * math.cos(a) + (Z - z) * math.sin(a) - r * rs.uniform(0.74, 1.12) - b * dy) / math.hypot(1, b)
            d = q if d is None else np.maximum(d, q)
        for i in range(2 if kind == 0 else 1):
            a, k = rs.uniform(0, 6.28), rs.uniform(1.2, 2.3) if kind == 0 else rs.uniform(0.10, 0.38)
            q = (Y - top + k * ((X - x) * math.cos(a) + (Z - z) * math.sin(a)) + 0.25 * r * k * (kind == 0)) / math.hypot(1, k)
            d = np.maximum(d, q)
        D = d if D is None else np.minimum(D, d)
    return D + groove


def normals(P, T, limit=42):
    """corner normals weighted by the size of the faces; faces that meet at more than `limit` degrees keep a sharp edge -> P, N, I, first vertex of each"""
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    un = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    at = [[] for _ in range(len(P))]
    for i, t in enumerate(T):
        for v in t:
            at[v].append(i)
    c, V, N, I, seen = math.cos(math.radians(limit)), [], [], np.empty_like(T), {}
    for i, t in enumerate(T):
        for k, v in enumerate(t):
            f = np.array(at[v])
            n = fn[f][un[f] @ un[i] > c].sum(0)
            n = n / (np.linalg.norm(n) + 1e-12)
            key = (int(v), *np.round(n, 2))
            if key not in seen:
                seen[key] = len(V)
                V.append(v), N.append(n)
            I[i, k] = seen[key]
    V = np.array(V)
    return P[V], np.array(N, np.float32), I, V


def clean(P, T, area=0.0):
    """no doubled points, no empty faces, no loose crumbs smaller than `area` square metres"""
    key = np.unique(np.round(P * 2000).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    P, T = P[key[1]], key[2].ravel()[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    T = T[np.unique(np.sort(T, 1), axis=0, return_index=True)[1]]
    a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2
    T, a = T[a > 1e-5], a[a > 1e-5]
    if area:
        lab = np.arange(len(P))
        while True:
            m, new = lab[T].min(1), lab.copy()
            for k in range(3):
                np.minimum.at(new, T[:, k], m)
            if (new == lab).all():
                break
            lab = new
        T = T[np.bincount(lab[T[:, 0]], a, len(P))[lab[T[:, 0]]] > area]
    u, i = np.unique(T, return_inverse=True)
    return P[u], i.reshape(-1, 3)


def surface(g, target, drop=None, area=0.0):
    """volume -> points and faces that look outwards"""
    P, _, I = g.mesh(target, drop)
    return clean(P, I.reshape(-1, 3), area) if len(I) else (P, I.reshape(-1, 3))


def ao(P, N, solids, reach):
    o = np.zeros(len(P), np.float32)
    for r, w in zip(reach, (0.34, 0.36, 0.30)):
        q, d = P + N * r, np.full(len(P), 1e9, np.float32)
        for f in solids:
            d = np.minimum(d, f(q))
        o += w * np.clip(1 - d / r, 0, 1)
    return np.clip(1 - o, 0, 1)


def lerp(a, b, t):
    return a + (b - a) * np.clip(np.asarray(t, np.float32), 0, 1)[:, None]


def rock_paint(P, N, A, seed=1, warm=0.5):
    """dark stone in level beds, lighter on worn tops, dark only in the cracks: no evening light in it"""
    bed = 0.5 + 0.5 * noise(P[:, 0] / 6, P[:, 1] / 1.3, P[:, 2] / 6, 6 + seed)
    c = lerp(lerp(np.broadcast_to(ROCK, P.shape), ROCK_W, warm * bed), ROCK_L, 0.40 * sst(0.30, 0.9, N[:, 1]))
    c = lerp(np.broadcast_to(ROCK_D, P.shape), c, 0.12 + 0.88 * A ** 1.1)
    return c * (1 + 0.12 * noise(P[:, 0] / 2.1, P[:, 1] / 0.9, P[:, 2] / 2.1, 4 + seed))[:, None]


def snow_paint(P, N, A):
    return lerp(np.broadcast_to(SNOW_A, P.shape), SNOW, np.clip(A, 0, 1) ** 0.8)


def ledges(g, vox, thick, steep=0.60):
    """the snow on a rock: the same volume pushed up and thinned, so only flat places carry it"""
    k = max(1, int(round(thick / vox)))
    S = Grid(g.lo, g.lo + (g.n - 1) * vox, vox)
    S.n, S.D = g.n.copy(), np.full_like(g.D, 9.0)
    S.D[:, k:, :] = g.D[:, :-k, :] + steep * k * vox
    return S.blur(1)


def rock_piece(g, tris, snow_tris, ground=None, bury=0.7, thick=0.5, steep=0.60, seed=1, solids=(), snow_area=1.2, warm=0.5, limit=42, cut=None, snow_ok=None):
    """volume -> one mesh: stone with the snow on its ledges. ground(x, z): what lies under it is left out"""
    under = (lambda P: P[:, 1] < ground(P[:, 0], P[:, 2]) - bury) if ground else (lambda P: np.zeros(len(P), bool))
    off = (lambda P: under(P) | cut(P)) if cut else under
    P, T = surface(g, tris, off, 0.6)
    P, N, I, _ = normals(P, T, limit)
    near = [g.at, *solids] + ([lambda P: P[:, 1] - ground(P[:, 0], P[:, 2])] if ground else [])
    parts = [(P, N, rock_paint(P, N, ao(P, N, near, (0.35, 1.0, 2.6)), seed, warm), I)]
    if snow_tris:
        S = ledges(g, g.v, thick, steep)
        P, T = surface(S, snow_tris, lambda P: (g.at(P) < -0.06) | off(P) | (snow_ok(P) == 0 if snow_ok else False), snow_area)
        if len(T):
            P, N, I, _ = normals(P, T, 75)
            parts.append((P, N, snow_paint(P, N, ao(P, N, near, (0.3, 0.9, 2.0))), I))
    return join(parts)


def join(parts):
    k, out = 0, [[], [], [], []]
    for P, N, C, I in parts:
        for L, a in zip(out, (P, N, C, np.asarray(I).reshape(-1, 3) + k)):
            L.append(a)
        k += len(P)
    return [np.concatenate(L) for L in out]


def move(m, R=None, t=(0, 0, 0)):
    P, N, C, I = m
    R = np.eye(3) if R is None else np.asarray(R)
    return [(P @ R.T + np.asarray(t)).astype(np.float32), (N @ R.T).astype(np.float32), C, I]


# ------------------------------------------------------------------ GLB: nodes = [dict(name, mesh=(P, N, C, I) or [(material, mesh), ..], at, children)]
def write_glb(path, nodes, mats):
    """mats: {name: dict(double=False, base=[..])}. Colours are linear, as glTF wants them; the game's material multiplies with them"""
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
        P, N, C, I = m
        N = np.asarray(N, np.float32)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        C4 = (np.clip(C, 0, 1) if np.shape(C)[1] == 4 else np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1)).astype(np.float32)
        return dict(attributes=dict(POSITION=put(np.asarray(P, np.float32), 34962, "VEC3", 5126, True), NORMAL=put(N.astype(np.float32), 34962, "VEC3", 5126), COLOR_0=put(C4, 34962, "VEC4", 5126)),
                    indices=put(np.asarray(I, np.uint32).reshape(-1), 34963, "SCALAR", 5125), material=mi[mat])

    def node(n):
        q = dict(name=n["name"])
        if n.get("at") is not None:
            q["translation"] = [float(v) for v in n["at"]]
        if n.get("mesh") is not None:
            ms = n["mesh"] if isinstance(n["mesh"], list) and isinstance(n["mesh"][0], tuple) else [(next(iter(mats)), n["mesh"])]
            meshes.append(dict(name=n["name"], primitives=[prim(a, b) for a, b in ms]))
            q["mesh"] = len(meshes) - 1
        i = len(jn)
        jn.append(q)
        if n.get("children"):
            q["children"] = [node(c) for c in n["children"]]
        return i
    roots = [node(n) for n in nodes]
    J = dict(asset=dict(version="2.0", generator="hp3-mountain (Blender, mt_lib.py)"), scene=0, scenes=[dict(nodes=roots)], nodes=jn, meshes=meshes, accessors=acc, bufferViews=views,
             materials=[dict(name=n, doubleSided=bool(m.get("double")), pbrMetallicRoughness=dict(baseColorFactor=m.get("base", [1, 1, 1, 1]), metallicFactor=0.0, roughnessFactor=0.9)) for n, m in mats.items()],
             buffers=[dict(byteLength=len(buf))])
    js = json.dumps(J, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    while len(buf) % 4:
        buf.append(0)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
    tri = {}

    def count(n):
        t = 0
        if n.get("mesh") is not None:
            ms = [b for _, b in n["mesh"]] if isinstance(n["mesh"], list) and isinstance(n["mesh"][0], tuple) else [n["mesh"]]
            t = sum(len(b[3]) for b in ms)
        t += sum(count(c) for c in n.get("children", []))
        tri[n["name"]] = t
        return t
    for n in nodes:
        count(n)
    print("GLB", os.path.basename(path), os.path.getsize(path), "bytes", tri, flush=True)
    return tri
