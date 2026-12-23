"""Tools for the fjord's ice and gates (Blender C, 23 Dec 2026). Runs in Blender's Python (numpy + mathutils for the rays).
Axes as in the game: metres, x = LEFT as he sees it, y up, z ahead, water at y 0. The GLB is written directly.
Main idea: a block of ice is a convex body (planes), cut by more planes, every edge planed off and shaded round. So nothing can be dented, open or inside out."""
import json
import math
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UP = np.array((0.0, 1.0, 0.0))


# ------------------------------------------------------------------ colours (sRGB hex -> linear)
def hexl(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def ramp(stops, t):
    """stops = [(t, colour), ...]"""
    if t <= stops[0][0]:
        return stops[0][1]
    for (a, x), (b, y) in zip(stops, stops[1:]):
        if t <= b:
            return mix(x, y, (t - a) / (b - a))
    return stops[-1][1]


unit = lambda v: np.asarray(v, float) / max(1e-12, np.linalg.norm(v))


# ------------------------------------------------------------------ the course (the same numbers as pd2course.js)
def _keys(K):
    def f(s):
        if s <= K[0][0]:
            return K[0][1]
        for (a, x), (b, y) in zip(K, K[1:]):
            if s <= b:
                return x + (y - x) * sst(0, 1, (s - a) / (b - a))
        return K[-1][1]
    return f


heading = _keys([(-80, 0), (44, 0), (104, 0.25), (146, 0.08), (206, -0.27), (258, -0.3), (312, 0.06), (346, 0.2), (402, 0), (700, 0)])
shoreR = _keys([(-80, 26), (0, 22), (60, 20), (112, 18.5), (150, 15), (180, 12.8), (212, 18.5), (246, 23), (304, 22), (336, 13), (368, 13), (404, 17), (450, 20), (520, 26)])
_S0, _H, _N = -120.0, 0.5, 1641
_P = np.zeros((_N, 2))
_x, _z = 0.0, _S0
for _i in range(_N):
    _P[_i] = (_x, _z)
    _a = heading(_S0 + (_i + 0.5) * _H)
    _x += math.sin(_a) * _H
    _z += math.cos(_a) * _H
_P -= _P[round((0 - _S0) / _H)].copy()


def at(s, d=0.0):
    """-> (x, z, a): the place s metres along, d metres to the left; a = the way the course points"""
    f = min(max((s - _S0) / _H, 0), _N - 1.001)
    i = int(f)
    t, a = f - i, heading(s)
    p = _P[i] + (_P[i + 1] - _P[i]) * t
    return p[0] + d * math.cos(a), p[1] - d * math.sin(a), a


def frame(s, d, yaw=0.0):
    """matrix 3x3 + place + the turn round y: local z = towards the left bank (seen from the right shore: out over the water), y up, x = BACK along the course (to the right for whoever looks at the shore)"""
    x, z, a = at(s, d)
    t = a + math.pi / 2 + yaw
    return rot(UP, t), np.array((x, 0, z)), t


# ------------------------------------------------------------------ convex bodies
class Body:
    """F = [(polygon points n x 3, plane normal, tag)]"""

    def __init__(self, F):
        self.F = F

    @staticmethod
    def box(lo, hi, tag="s"):
        (a, b, c), (d, e, f) = lo, hi
        q = lambda *p: np.array(p, float)
        return Body([(q((d, b, c), (d, e, c), (d, e, f), (d, b, f)), np.array((1., 0, 0)), tag), (q((a, b, f), (a, e, f), (a, e, c), (a, b, c)), np.array((-1., 0, 0)), tag),
                     (q((a, e, f), (d, e, f), (d, e, c), (a, e, c)), np.array((0, 1., 0)), "t"), (q((a, b, c), (d, b, c), (d, b, f), (a, b, f)), np.array((0, -1., 0)), "b"),
                     (q((a, b, f), (d, b, f), (d, e, f), (a, e, f)), np.array((0, 0, 1.)), tag), (q((d, b, c), (a, b, c), (a, e, c), (d, e, c)), np.array((0, 0, -1.)), tag)])

    def cut(self, n, d, tag="s"):
        """keeps what lies at n.x <= d"""
        n = unit(n)
        out, seam = [], []
        for P, m, t in self.F:
            h = P @ n - d
            if (h <= 1e-7).all():
                out.append((P, m, t))
                seam += [P[i] for i in range(len(P)) if abs(h[i]) <= 1e-7]
                continue
            if (h >= -1e-7).all():
                seam += [P[i] for i in range(len(P)) if abs(h[i]) <= 1e-7]
                continue
            Q = []
            for i in range(len(P)):
                a, b, ha, hb = P[i], P[(i + 1) % len(P)], h[i], h[(i + 1) % len(P)]
                if ha <= 1e-7:
                    Q.append(a)
                    if abs(ha) <= 1e-7:
                        seam.append(a)
                if (ha < -1e-7 and hb > 1e-7) or (ha > 1e-7 and hb < -1e-7):
                    c = a + (b - a) * (ha / (ha - hb))
                    Q.append(c)
                    seam.append(c)
            if len(Q) >= 3:
                out.append((np.array(Q), m, t))
        if any(m @ n > .9999 and np.abs(P @ n - d).max() < 1e-5 for P, m, _ in out):   # (there is a face in this plane already)
            seam = []
        if len(seam) >= 3:
            S = []
            for p in seam:
                if not any(np.linalg.norm(p - q) < 1e-5 for q in S):
                    S.append(p)
            if len(S) >= 3:
                S = np.array(S)
                c, u = S.mean(axis=0), unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
                w = np.cross(n, u)
                S = S[np.argsort(np.arctan2((S - c) @ w, (S - c) @ u))]
                out.append((S, n, tag))
        return Body([(P, m, t) for P, m, t in out if area(P) > 1e-6])

    def split(self, n, d, gap=0.04, tag="c"):
        n = unit(n)
        return self.cut(n, d - gap / 2, tag), self.cut(-n, -(d + gap / 2), tag)

    def pts(self):
        return np.concatenate([P for P, _, _ in self.F]) if self.F else np.zeros((0, 3))

    def move(self, t=(0, 0, 0), R=None, s=1.0):
        R = np.eye(3) if R is None else R
        return Body([(P * s @ R.T + np.asarray(t, float), R @ m, g) for P, m, g in self.F])

    def about(self, c, R):
        c = np.asarray(c, float)
        return Body([((P - c) @ R.T + c, R @ m, g) for P, m, g in self.F])

    def edges(self):
        E = {}
        key = lambda p: tuple(np.round(p, 4))
        for f, (P, _, _) in enumerate(self.F):
            for i in range(len(P)):
                a, b = key(P[i]), key(P[(i + 1) % len(P)])
                if a != b:
                    E.setdefault((min(a, b), max(a, b)), []).append((f, P[i]))
        return [(v[0][0], v[1][0], v[0][1], np.linalg.norm(np.array(k[0]) - np.array(k[1]))) for k, v in E.items() if len(v) == 2]

    def soft(self, w, skip=lambda n1, n2, t1, t2: False, least=0.12):
        """every edge planed off, w metres on both faces; -> [(points, corner normals, face normal, tag, is it an edge?)]"""
        main = self.F
        B, info = Body(list(main)), {}
        for a, b, p, L in self.edges():
            na, nb = main[a][1], main[b][1]
            if na @ nb > .985 or L < least or skip(na, nb, main[a][2], main[b][2]):
                continue
            m = unit(na + nb)
            half = math.acos(max(-1, min(1, na @ nb))) / 2
            C = B.cut(m, m @ p - w * math.sin(half), "e%d" % len(info))
            if len(C.F) > 3:
                info["e%d" % len(info)] = (a, b)
                B = C
        planes = [(n, n @ P[0], t) for P, n, t in B.F]
        mains = [(k, n, n @ P[0]) for k, (P, n, t) in enumerate(main)]
        out = []
        for P, n, t in B.F:
            if t not in info:
                out.append((P, np.tile(n, (len(P), 1)), n, t, False))
                continue
            a, b = info[t]
            N = []
            for p in P:
                on = [m for k, m, d in mains if abs(m @ p - d) < 1e-4]
                on2 = [m for m in on if m @ n > .2]
                if len(on2) == 1:
                    N.append(on2[0])
                elif len(on2) > 1:
                    N.append(unit(sum(on2)))
                else:
                    N.append(unit(sum(m for m, d, _ in planes if abs(m @ p - d) < 1e-4)))
            ta, tb = main[a][2], main[b][2]
            out.append((P, np.array(N), n, "t" if "t" in (ta, tb) else "c" if "c" in (ta, tb) else "s", True))
        return out

    def plain(self):
        return [(P, np.tile(n, (len(P), 1)), n, t, False) for P, n, t in self.F]


def area(P):
    return 0.5 * np.linalg.norm(sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)))


def rot(ax, a):
    x, y, z = unit(ax)
    c, s = math.cos(a), math.sin(a)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) * c + s * K + (1 - c) * np.outer((x, y, z), (x, y, z))


# ------------------------------------------------------------------ a mesh being collected: triangles with their own corners, by material
class Mesh:
    def __init__(self):
        self.T = []                                                    # (P 3x3, N 3x3, C 3x3, material)

    def poly(self, P, N, C, mat):
        P, N, C = np.asarray(P, float), np.asarray(N, float), np.asarray(C, float)
        N = np.tile(N, (len(P), 1)) if N.ndim == 1 else N
        C = np.tile(C, (len(P), 1)) if C.ndim == 1 else C
        if len(P) == 3:
            fans = [(0, 1, 2)]
        elif len(P) == 4:                                              # (the shorter diagonal)
            fans = [(0, 1, 2), (0, 2, 3)] if np.linalg.norm(P[0] - P[2]) <= np.linalg.norm(P[1] - P[3]) else [(0, 1, 3), (1, 2, 3)]
        else:                                                          # (a zigzag, no long thin fans)
            fans, i, j, left = [], 0, len(P) - 1, True
            while j - i > 1:
                fans.append((i, i + 1, j) if left else (i, j - 1, j))
                if left:
                    i += 1
                else:
                    j -= 1
                left = not left
        for f in fans:
            f = list(f)
            A = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
            if np.linalg.norm(A) < 2e-6:
                continue
            self.T.append((P[f], N[f], C[f], mat))

    def grid(self, P, C, mat, flat=False, close=False, flip=False):
        """P, C = [rows][columns]; smooth normals unless flat"""
        P, C = np.asarray(P, float), np.asarray(C, float)
        r, c = P.shape[:2]
        cc = c if close else c - 1
        q = []
        for i in range(r - 1):
            for j in range(cc):
                a, b, d, e = (i, j), (i, (j + 1) % c), (i + 1, (j + 1) % c), (i + 1, j)
                q.append((a, e, d, b) if flip else (a, b, d, e))
        NN = np.zeros(P.shape)
        if not flat:
            for a, b, d, e in q:
                n = np.cross(P[d] - P[a], P[e] - P[b])
                for k in (a, b, d, e):
                    NN[k] += n
        for Q in q:
            p = np.array([P[k] for k in Q])
            n = np.cross(p[2] - p[0], p[3] - p[1])
            n = unit(n) if np.linalg.norm(n) > 1e-12 else UP
            self.poly(p, np.tile(n, (4, 1)) if flat else np.array([unit(NN[k]) if np.linalg.norm(NN[k]) > 1e-12 else n for k in Q]), np.array([C[k] for k in Q]), mat)

    def add(self, M, t=(0, 0, 0), R=None, s=1.0, flipx=False):
        R = np.eye(3) if R is None else R
        t = np.asarray(t, float)
        for P, N, C, m in M.T:
            if flipx:
                P, N, C = P[::-1] * (-1, 1, 1), N[::-1] * (-1, 1, 1), C[::-1]
            self.T.append((P * s @ R.T + t, N @ R.T, C, m))
        return self

    def count(self):
        return len(self.T)

    def bake(self):
        """-> {material: dict(P, N, C, I)}, equal corners joined"""
        out = {}
        for P, N, C, m in self.T:
            o = out.setdefault(m, dict(P=[], N=[], C=[], I=[], k={}))
            for i in range(3):
                k = (tuple(np.round(P[i], 4)), tuple(np.round(N[i], 2)), tuple(np.round(C[i], 3)))
                if k not in o["k"]:
                    o["k"][k] = len(o["P"])
                    o["P"].append(P[i]), o["N"].append(N[i]), o["C"].append(C[i])
                o["I"].append(o["k"][k])
        return {m: dict(P=np.array(o["P"], np.float32), N=np.array(o["N"], np.float32), C=np.clip(np.array(o["C"]), 0, 1), I=np.array(o["I"], np.uint32)) for m, o in out.items()}


# ------------------------------------------------------------------ light in the corners, and what nobody can see
def tree(Ms):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for M in Ms:
        for P, _, _, _ in M.T:
            F.append((len(V), len(V) + 1, len(V) + 2))
            V += [Vector(p) for p in P]
    return BVHTree.FromPolygons(V, F)


def _dirs(n):
    out = []
    for i in range(n):
        z = math.sqrt((i + .5) / n)
        r, a = math.sqrt(1 - z * z), i * 2.399963
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


def dark(M, bvh, reach, rays=26, lift=0.03):
    """for every corner 0..1 how closed in it is -> list of 3 per triangle"""
    from mathutils import Vector
    D, seen, out = _dirs(rays), {}, []
    for P, N, C, m in M.T:
        c0, row = P.mean(axis=0), []
        for i in range(3):
            k = (tuple(np.round(P[i], 3)), tuple(np.round(N[i], 1)))
            if k not in seen:
                n = unit(N[i])
                u = unit(np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
                w = np.cross(n, u)
                p, hit = Vector(P[i] + (c0 - P[i]) * .06 + n * lift), 0.0
                for x, y, z in D:
                    d = bvh.ray_cast(p, Vector(u * x + w * y + n * z), reach)
                    if d[0] is not None:
                        hit += 1 - .7 * d[3] / reach
                seen[k] = min(1.0, max(0.0, hit / len(D) - .08) * 1.2)
            row.append(seen[k])
        out.append(row)
    return out


def seen_from(M, bvh, eyes, water=-0.05):
    """keeps the triangles that at least one of the places `eyes` can see (corners, edges, middle)"""
    from mathutils import Vector
    keep = []
    W = [(1 / 3, 1 / 3, 1 / 3), (.86, .07, .07), (.07, .86, .07), (.07, .07, .86), (.48, .48, .04), (.04, .48, .48), (.48, .04, .48)]
    for t in M.T:
        P = t[0]
        n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
        if P[:, 1].max() < water:
            continue
        ok = False
        Q = [np.asarray(w) @ P for w in W]
        for e in eyes:
            if (e - P[0]) @ n < 0.01:
                continue
            for q in Q:
                if q[1] < water:
                    continue
                d = e - q
                L = np.linalg.norm(d)
                h = bvh.ray_cast(Vector(q + n * .02), Vector(d / L), L)
                if h[0] is None:
                    ok = True
                    break
            if ok:
                break
        if ok:
            keep.append(t)
    lost = len(M.T) - len(keep)
    M.T = keep
    return lost


# ------------------------------------------------------------------ the GLB file
class GLB:
    def __init__(self):
        self.bin, self.mats = bytearray(), {}
        self.j = dict(asset=dict(version="2.0", generator="fj_lib.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[])

    def acc(self, a, kind, target=None, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        ct = {"float32": 5126, "uint16": 5123, "uint32": 5125}[a.dtype.name]
        while len(self.bin) % 4:
            self.bin.append(0)
        v = dict(buffer=0, byteOffset=len(self.bin), byteLength=a.nbytes)
        if target:
            v["target"] = target
        self.bin += a.tobytes()
        self.j["bufferViews"].append(v)
        d = dict(bufferView=len(self.j["bufferViews"]) - 1, componentType=ct, count=a.shape[0], type=kind)
        if norm:
            d["normalized"] = True
        if mm:
            d["min"], d["max"] = a.min(axis=0).tolist(), a.max(axis=0).tolist()
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def material(self, name):
        if name not in self.mats:
            self.mats[name] = len(self.j["materials"])
            self.j["materials"].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0.9 if "Metal" in name else 0.0, roughnessFactor=0.3 if "Shiny" in name else 0.7)))
        return self.mats[name]

    def add(self, name, M, t=None, q=None, parent=None, extras=None):
        ps = []
        for m, O in M.bake().items():
            C = np.concatenate([np.round(O["C"] * 65535), np.full((len(O["C"]), 1), 65535)], axis=1).astype(np.uint16)
            at_ = dict(POSITION=self.acc(O["P"], "VEC3", 34962, mm=True), NORMAL=self.acc(O["N"], "VEC3", 34962), COLOR_0=self.acc(C, "VEC4", 34962, norm=True))
            ps.append(dict(attributes=at_, indices=self.acc(O["I"].astype(np.uint16), "SCALAR", 34963), material=self.material(m)))
        self.j["meshes"].append(dict(name=name, primitives=ps))
        n = dict(name=name, mesh=len(self.j["meshes"]) - 1)
        if t is not None:
            n["translation"] = [float(v) for v in t]
        if q is not None:
            n["rotation"] = [float(v) for v in q]
        if extras:
            n["extras"] = extras
        self.j["nodes"].append(n)
        k = len(self.j["nodes"]) - 1
        if parent is None:
            self.j["scenes"][0]["nodes"].append(k)
        else:
            self.j["nodes"][parent].setdefault("children", []).append(k)
        return k

    def empty(self, name, t=None, q=None):
        n = dict(name=name)
        if t is not None:
            n["translation"] = [float(v) for v in t]
        if q is not None:
            n["rotation"] = [float(v) for v in q]
        self.j["nodes"].append(n)
        self.j["scenes"][0]["nodes"].append(len(self.j["nodes"]) - 1)
        return len(self.j["nodes"]) - 1

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.j["buffers"] = [dict(byteLength=len(self.bin))]
        t = json.dumps(self.j, separators=(",", ":")).encode()
        t += b" " * (-len(t) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(t) + 8 + len(self.bin)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(self.bin), b"BIN\0") + self.bin)


# ------------------------------------------------------------------ small repairs and finds
def islands(M, eps=.004):
    """groups of triangles that hang together -> list of lists of numbers"""
    key, up = {}, {}

    def root(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    ids = []
    for P, _, _, _ in M.T:
        t = []
        for p in P:
            k = tuple(np.round(p / eps).astype(int))
            v = key.setdefault(k, len(key))
            up.setdefault(v, v)
            t.append(v)
        for v in t[1:]:
            up[root(v)] = root(t[0])
        ids.append(t[0])
    out = {}
    for i, v in enumerate(ids):
        out.setdefault(root(v), []).append(i)
    return list(out.values())


def sizes(M):
    """{number of the triangle's own object: how many triangles hang together with it}"""
    return {id(M.T[i][0]): len(g) for g in islands(M) for i in g}


def drop_crumbs(M, least, was):
    """takes away what is left of hidden things: a few lone triangles, high up, of what was something bigger (was = sizes() before)"""
    gone = {i for g in islands(M) if len(g) < least and was[id(M.T[g[0]][0])] > 2 * len(g) and min(M.T[i][0][:, 1].min() for i in g) > 4 for i in g}
    M.T = [t for i, t in enumerate(M.T) if i not in gone]
    return len(gone)


def winding(M, eps=.004):
    """edges used twice in the same direction"""
    E, bad = {}, []
    k = lambda p: tuple(np.round(p / eps).astype(int))
    for i, (P, _, _, m) in enumerate(M.T):
        for a in range(3):
            e = (k(P[a]), k(P[(a + 1) % 3]))
            if e[0] != e[1]:
                if e in E:
                    bad.append((P[a].round(2).tolist(), P[(a + 1) % 3].round(2).tolist(), m, M.T[E[e]][3]))
                E[e] = i
    return bad
