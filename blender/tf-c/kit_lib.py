"""TINY TEAM 2, platform kit: a small modelling library (numpy only, no Blender needed to build).
Axes as in the game: y up, metres. Players come from -z and look to +z, so +x is on their LEFT.
Part  = points + faces (any number of corners), each face with one of the five materials. Normals: every corner takes the
        area weighted mean of the faces round its point that have the same material and turn away by less than `soft` degrees
        (= "weighted normals": big faces stay flat, bevels shine).
glow  = always with UV: u = metres along the line of light, v = 0..1 across it.
AO    = a grey in COLOR_0 (1 = open, less = in a corner or below), multiply it with the colour.
"""
import json, math, struct
import numpy as np

MATS = ["shell", "colour", "dark", "metal", "glow", "ground", "use", "way", "glass", "door-1", "door-2", "door-3"]          # their names in the file: FILE. glow = light without a meaning, use = turquoise "you can use it", way = yellow "here is the way" · ground = where they walk (matt) · door-n = colour, but each door can be tinted alone
FILE = {"shell": "F_Shell", "colour": "F_Colour", "dark": "F_Dark", "metal": "F_Metal", "glow": "F_Glow", "ground": "F_Matt", "use": "F_Use", "way": "F_Way", "glass": "F_Glass", "door-1": "F_Colour-1", "door-2": "F_Colour-2", "door-3": "F_Colour-3"}      # as future.js (fit) reads them
LIT = ("glow", "use", "way")
LOOK = {"shell": ((0.93, 0.92, 0.89), 0.28, 0.0), "colour": ((0.86, 0.13, 0.09), 0.28, 0.0), "dark": ((0.05, 0.06, 0.09), 0.22, 0.0), "metal": ((0.72, 0.74, 0.78), 0.34, 1.0), "glow": ((1.0, 0.90, 0.68), 0.6, 0.0), "use": ((0.01, 0.87, 0.72), 0.6, 0.0), "way": ((1.0, 0.54, 0.014), 0.6, 0.0), "glass": ((0.55, 0.85, 0.95), 0.06, 0.0), "ground": ((0.48, 0.51, 0.62), 0.85, 0.0), "door-1": ((0.87, 0.08, 0.04), 0.28, 0.0), "door-2": ((1.0, 0.54, 0.03), 0.28, 0.0), "door-3": ((0.05, 0.2, 1.0), 0.28, 0.0)}
rad = math.radians


def rot(ax, deg):
    c, s = math.cos(rad(deg)), math.sin(rad(deg))
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)


class Part:
    def __init__(s, soft=50, crisp=False):
        s.V, s.A, s.O, s.Q, s.F, s.soft, s.crisp = [], [], [], [], [], soft, crisp   # places, greys, places when open / squeezed (morphs), faces (points, material, uv); crisp = valleys stay sharp

    def add(s, P, ao=1.0, to=None, to2=None):
        P = np.asarray(P, float).reshape(-1, 3); a = len(s.V); s.V += list(P); s.O += list(P if to is None else np.asarray(to, float).reshape(-1, 3)); s.Q += list(P if to2 is None else np.asarray(to2, float).reshape(-1, 3))
        s.A += list(np.broadcast_to(np.asarray(ao, float), len(P))); return np.arange(a, a + len(P))

    def face(s, I, mat, uv=None):
        s.F.append((list(I), mat, None if uv is None else [tuple(q) for q in uv]))

    def strip(s, a, b, mat, closed=True, u0=0.0, uv=None):
        """quads between two rows of points; glow gets its metres"""
        n = len(a); V = s.V; m = [(V[a[i]] + V[b[i]]) / 2 for i in range(n)]; u = [u0]
        for i in range(n if closed else n - 1): u.append(u[-1] + float(np.linalg.norm(m[(i + 1) % n] - m[i])))
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; I, T = [a[i], a[j], b[j], b[i]], [(u[i], 0), (u[i + 1], 0), (u[i + 1], 1), (u[i], 1)]
            P = [V[k] for k in I]; keep = [k for k in range(4) if np.linalg.norm(P[k] - P[k - 1]) > 1e-6]
            if len(keep) > 2: s.face([I[k] for k in keep], mat, [T[k] for k in keep] if mat == "glow" or uv else None)
        return u[-1]

    def cap(s, a, mat, flip=False, uv=None):
        a = list(a)[::-1] if flip else list(a); s.face(a, mat, uv([s.V[i] for i in a]) if uv else ([(0, 0.5)] * len(a) if mat == "glow" else None)); return s

    def loft(s, rings, mats, ao=1.0, ends=(None, None), closed=True, to=None):
        ao = ao if isinstance(ao, (list, tuple)) else [ao] * len(rings); R = [s.add(r, a, None if to is None else to[i]) for i, (r, a) in enumerate(zip(rings, ao))]
        mats = mats if isinstance(mats, (list, tuple)) else [mats] * (len(rings) - 1)
        for i, m in enumerate(mats):
            if m: s.strip(R[i], R[i + 1], m, closed)
        if ends[0]: s.cap(R[0], ends[0], True)
        if ends[1]: s.cap(R[-1], ends[1])
        return s

    def flip(s):
        s.F = [(I[::-1], m, None if t is None else t[::-1]) for I, m, t in s.F]; return s

    def volume(s):
        V = np.array(s.V); c = V.mean(0); v = 0.0
        for I, _, _ in s.F:
            P = V[I] - c
            for k in range(1, len(I) - 1): v += float(np.dot(P[0], np.cross(P[k], P[k + 1])))
        return v / 6

    def out(s): return s.flip() if s.volume() < 0 else s

    def tf(s, M=None, t=(0, 0, 0), k=1.0):
        M = np.eye(3) if M is None else np.asarray(M, float); k = np.broadcast_to(np.asarray(k, float), 3); M = M * k; t = np.asarray(t, float)
        s.V = [M @ p + t for p in s.V]; s.O = [M @ p + t for p in s.O]; s.Q = [M @ p + t for p in s.Q]
        return s.flip() if np.linalg.det(M) < 0 else s

    def warp(s, f): s.V = [np.asarray(f(p), float) for p in s.V]; s.O = [np.asarray(f(p), float) for p in s.O]; s.Q = [np.asarray(f(p), float) for p in s.Q]; return s
    def paint(s, f): s.A = [a * f(p) for a, p in zip(s.A, s.V)]; return s

    def copy(s):
        q = Part(s.soft, s.crisp); q.V, q.A, q.O, q.Q, q.F = [p.copy() for p in s.V], list(s.A), [p.copy() for p in s.O], [p.copy() for p in s.Q], list(s.F); return q


# ---------- outlines and simple bodies
def rrect(w, d, R, k, inset=0.0):
    """rounded rectangle in a plane, points (a, b) once round; R = one radius or four (++, -+, --, +-), k = pieces per corner. The same number of points for every inset"""
    if inset: full = rrect(w, d, R, k, None); keep = [i for i in range(len(full)) if math.dist(full[i], full[i - 1]) > 1e-5]
    raw = inset is None; inset = inset or 0.0
    R = [R] * 4 if np.isscalar(R) else R; k = [k] * 4 if np.isscalar(k) else k; P = []; hw, hd = w / 2, d / 2
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        r0 = max(R[i], 1e-4); r = max(r0 - inset, 0.012); cx, cy = sx * (hw - max(r0, inset + 0.012)), sy * (hd - max(r0, inset + 0.012))
        for j in range(k[i] + 1):
            a = rad(90 * i + 90 * j / k[i]); P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    if raw: return np.array(P)
    if not inset: keep = [i for i in range(len(P)) if math.dist(P[i], P[i - 1]) > 1e-5]
    return np.array([P[i] for i in keep])


def flat(P, y): P = np.asarray(P); return np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1)        # outline lies on the floor (x, z)
def front(P, z): P = np.asarray(P); return np.stack([P[:, 0], P[:, 1], np.full(len(P), z)], 1)       # outline stands up (x, y)


def lathe(prof, n, mats, ao=1.0, soft=50, start=0.0, arc=360.0):
    """profile [(r, y)] turned round y; r = 0 closes it"""
    s = Part(soft); mats = mats if isinstance(mats, (list, tuple)) else [mats] * (len(prof) - 1); ao = ao if isinstance(ao, (list, tuple)) else [ao] * len(prof); full = arc >= 359.9
    A = [rad(start + arc * i / n) for i in range(n if full else n + 1)]; R = []
    for (r, y), a in zip(prof, ao): R.append(s.add([(0, y, 0)], a) if r < 1e-6 else s.add([(r * math.cos(t), y, r * math.sin(t)) for t in A], a))
    for i, m in enumerate(mats):
        a, b = R[i], R[i + 1]
        if m is None: continue
        if len(a) > 1 and len(b) > 1: s.strip(a, b, m, full)
        else:
            c, q = (a, b) if len(a) == 1 else (b, a); L = len(q)
            for j in range(L if full else L - 1): s.face([q[j], q[(j + 1) % L], c[0]] if c is b else [q[(j + 1) % L], q[j], c[0]], m, [(0, 0.5)] * 3 if m == "glow" else None)
    return s.out()


def rbox(w, h, d, b, mat, ao=1.0, soft=50):
    """box with a bevel on all edges (44 triangles), middle in 0"""
    s = Part(soft); hw, hh, hd = w / 2, h / 2, d / 2; I = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): I[(sx, sy, sz)] = [int(s.add([p], ao)[0]) for p in ((sx * hw, sy * (hh - b), sz * (hd - b)), (sx * (hw - b), sy * hh, sz * (hd - b)), (sx * (hw - b), sy * (hh - b), sz * hd))]
    def f(L): s.face(L, mat, [(0, 0.5)] * len(L) if mat == "glow" else None)
    Q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for e in (-1, 1): f([I[(e, a, c)][0] for a, c in Q][::e]); f([I[(a, e, c)][1] for a, c in Q][::-e]); f([I[(a, c, e)][2] for a, c in Q][::e])
    for a in (-1, 1):
        for c in (-1, 1):
            f([I[(-1, a, c)][1], I[(1, a, c)][1], I[(1, a, c)][2], I[(-1, a, c)][2]][::a * c]); f([I[(a, -1, c)][0], I[(a, 1, c)][0], I[(a, 1, c)][2], I[(a, -1, c)][2]][::-a * c]); f([I[(a, c, -1)][0], I[(a, c, 1)][0], I[(a, c, 1)][1], I[(a, c, -1)][1]][::a * c])
            for e in (-1, 1): f(I[(a, c, e)][::a * c * e])
    return s.outward()


def _heal(s):
    """makes all faces of each connected body look outward (neighbours agree, volume > 0)"""
    F, E = s.F, {}; key = [tuple(np.round(p, 5)) for p in s.V]
    ED = lambda I: list(zip([key[i] for i in I], [key[i] for i in I[1:] + I[:1]]))
    for n, (I, m, t) in enumerate(F):
        for x, y in ED(I): E.setdefault(frozenset((x, y)), []).append(n)
    left = set(range(len(F)))
    while left:
        a = left.pop(); body, todo = [a], [a]
        while todo:
            n = todo.pop()
            for x, y in ED(F[n][0]):
                for o in E[frozenset((x, y))]:
                    if o not in left: continue
                    J, m, t = F[o]
                    if (x, y) in ED(J): F[o] = (J[::-1], m, None if t is None else t[::-1])
                    left.discard(o); body.append(o); todo.append(o)
        P = np.array([s.V[i] for n in body for i in F[n][0]]); c = P.mean(0); v = 0.0
        for n in body:
            Q = np.array([s.V[i] for i in F[n][0]]) - c
            for k in range(1, len(Q) - 1): v += float(np.dot(Q[0], np.cross(Q[k], Q[k + 1])))
        if v < 0:
            for n in body: I, m, t = F[n]; F[n] = (I[::-1], m, None if t is None else t[::-1])
    return s
Part.heal = _heal


def sweep(prof, mats, frames, ends=("dark", "dark"), ao=None, soft=50):
    """closed cut [(x, y)] led along places: frames = functions (x, y) -> point. mats[i] = material from point i to i + 1. glow: u = metres along the way"""
    s = Part(soft); n = len(prof); R = [s.add([f(x, y) for x, y in prof], 1 if ao is None else ao) for f in frames]; U = np.zeros(n)
    for a, b in zip(R, R[1:]):
        W = U + [float(np.linalg.norm(s.V[b[i]] - s.V[a[i]])) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n; u0, u1 = (U[i] + U[j]) / 2, (W[i] + W[j]) / 2
            if mats[i]: s.face([a[i], a[j], b[j], b[i]], mats[i], [(u0, 0), (u0, 1), (u1, 1), (u1, 0)] if mats[i] == "glow" else None)
        U = W
    if ends[0]: s.cap(R[0], ends[0], True)
    if ends[1]: s.cap(R[-1], ends[1])
    return s.heal()


def _outward(s):
    """each face looks away from the middle (for bodies without hollows)"""
    c = np.array(s.V).mean(0); F = []
    for I, m, t in s.F:
        P = np.array([s.V[i] for i in I]); n = newell(P); F.append((I, m, t) if np.dot(n, P.mean(0) - c) > 0 else (I[::-1], m, None if t is None else t[::-1]))
    s.F = F; return s


def newell(P): Q = np.roll(P, -1, 0); return np.array([np.sum((P[:, 1] - Q[:, 1]) * (P[:, 2] + Q[:, 2])), np.sum((P[:, 2] - Q[:, 2]) * (P[:, 0] + Q[:, 0])), np.sum((P[:, 0] - Q[:, 0]) * (P[:, 1] + Q[:, 1]))]) / 2
Part.outward = _outward


def tube(path, r, n, mat, ends=(None, None), closed=False, up=(0, 1, 0), ao=1.0, soft=60, turn=0.0, dirs=(None, None)):
    """round bar along a line of points (each cut stands across the line; dirs = which way it runs at its two ends)"""
    P = np.array(path, float); m = len(P); r = r if isinstance(r, (list, tuple, np.ndarray)) else [r] * m; s = Part(soft); R = []; N = None
    for i in range(m):
        t = (P[(i + 1) % m] - P[i - 1]) if closed else P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; t = np.asarray(dirs[0], float) if i == 0 and dirs[0] else np.asarray(dirs[1], float) if i == m - 1 and dirs[1] else t; t = t / np.linalg.norm(t)
        N = np.asarray(up, float) if N is None else N; N = N - t * np.dot(N, t); N = N / np.linalg.norm(N) if np.linalg.norm(N) > 1e-6 else np.cross(t, [1.0, 0.1, 0]); N = N / np.linalg.norm(N); B = np.cross(t, N)
        R.append(s.add([P[i] + r[i] * (math.cos(a) * N + math.sin(a) * B) for a in [rad(turn + 360 * j / n) for j in range(n)]], ao))
    for i in range(m if closed else m - 1): s.strip(R[i], R[(i + 1) % m], mat)
    if ends[0]: s.cap(R[0], ends[0], True)
    if ends[1]: s.cap(R[-1], ends[1])
    return s.out()


# ---------- triangles, normals, GLB
def tris(P, I):
    """a flat face with any number of corners -> triangles (index triples into I)"""
    n = len(I)
    if n == 3: return [(0, 1, 2)]
    if n == 4:
        a = np.linalg.norm(P[0] - P[2]); b = np.linalg.norm(P[1] - P[3]); return [(0, 1, 2), (0, 2, 3)] if a <= b + 1e-9 else [(0, 1, 3), (1, 2, 3)]
    N = newell(P); N = N / (np.linalg.norm(N) + 1e-12); x = P[1] - P[0]; x = x - N * np.dot(x, N); x = x / (np.linalg.norm(x) + 1e-12); y = np.cross(N, x); Q = np.stack([P @ x, P @ y], 1)
    area = lambda a, b, c: (Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0])
    L = list(range(n)); T = []
    while len(L) > 3:                                                                  # cut off the ear with the best shape
        best, at = -1, None; m = len(L)
        for i in range(m):
            a, b, c = L[i - 1], L[i], L[(i + 1) % m]; w = area(a, b, c)
            if w <= 1e-10: continue
            if any(q not in (a, b, c) and area(a, b, q) > -1e-10 and area(b, c, q) > -1e-10 and area(c, a, q) > -1e-10 for q in L): continue
            e = max(np.sum((Q[a] - Q[b]) ** 2), np.sum((Q[b] - Q[c]) ** 2), np.sum((Q[c] - Q[a]) ** 2)); g = w / e
            if g > best: best, at = g, i
        if at is None: at = int(np.argmax([area(L[i - 1], L[i], L[(i + 1) % m]) for i in range(m)]))
        T.append((L[at - 1], L[at], L[(at + 1) % len(L)])); L.pop(at)
    return T + [tuple(L)]


def normals(s, V):
    V = np.array(V); lim = math.cos(rad(s.soft)); FN = []; at = {}
    for f, (I, m, _) in enumerate(s.F):
        n = newell(V[I]); a = np.linalg.norm(n); FN.append((n / (a + 1e-12), a))
        for i in I: at.setdefault(i, []).append(f)
    out = []; mid = [V[I].mean(0) for I, _, _ in s.F]
    for f, (I, m, _) in enumerate(s.F):
        n, C = FN[f][0], []
        for i in I:
            q = sum((FN[g][0] * FN[g][1] for g in at[i] if s.F[g][1] == m and np.dot(FN[g][0], n) > lim and not (s.crisp and np.dot(FN[g][0], n) < 0.9 and np.dot(mid[g] - V[i], n) > 1e-4)), np.zeros(3)); l = np.linalg.norm(q); C.append(q / l if l > 1e-12 else n)
        out.append(C)
    return out


class Node:
    def __init__(s, name, parts=(), at=(0, 0, 0), kids=(), info=None):
        s.name, s.parts, s.at, s.kids, s.info = name, [p for p in parts if p is not None], at, list(kids), info or {}

    def soup(s):
        """triangles by material: (places, normals, greys, uv, open places, open normals)"""
        G = {}; morph = any(max(np.abs(np.array(p.V) - np.array(p.O)).max(), np.abs(np.array(p.V) - np.array(p.Q)).max()) > 1e-6 for p in s.parts)
        for p in s.parts:
            V, O, N = np.array(p.V), np.array(p.O), normals(p, p.V); NO = normals(p, p.O) if morph else N; Q = np.array(p.Q); NQ = normals(p, p.Q) if morph else N
            for f, (I, m, t) in enumerate(p.F):
                for T in tris(V[I], I):
                    if np.linalg.norm(np.cross(V[I[T[1]]] - V[I[T[0]]], V[I[T[2]]] - V[I[T[0]]])) < 1e-9: continue
                    for k in T: G.setdefault(m, []).append((*V[I[k]], *N[f][k], p.A[I[k]], *(t[k] if t else (0, 0)), *O[I[k]], *NO[f][k], *Q[I[k]], *NQ[f][k]))
        return {m: np.array(q) for m, q in G.items()}, morph

    def count(s): return sum(len(tris(np.array([p.V[i] for i in I]), I)) for p in s.parts for I, _, _ in p.F) + sum(k.count() for k in s.kids)
    def all(s): return [s] + [q for k in s.kids for q in k.all()]


def write_glb(path, nodes, scene_info=None):
    J = {"asset": {"version": "2.0", "generator": "TINY TEAM kit_lib"}, "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": [], "materials": []}; B = bytearray()
    for m in MATS:
        c, r, k = LOOK[m]; J["materials"].append({"name": FILE[m], "pbrMetallicRoughness": {"baseColorFactor": [*c, 0.35 if m == "glass" else 1], "roughnessFactor": r, "metallicFactor": k}, **({"emissiveFactor": list(c)} if m in LIT else {}), **({"alphaMode": "BLEND"} if m == "glass" else {})})
    def acc(A, ct, typ, target, norm=False, mm=False):
        while len(B) % 4: B.append(0)
        d = A.tobytes(); J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": len(d), **({"target": target} if target else {})}); B.extend(d); a = {"bufferView": len(J["bufferViews"]) - 1, "componentType": ct, "count": len(A), "type": typ}
        if norm: a["normalized"] = True
        if mm: a["min"], a["max"] = [float(x) for x in A.min(0)], [float(x) for x in A.max(0)]
        J["accessors"].append(a); return len(J["accessors"]) - 1
    def put(n):
        q = {"name": n.name}; i = len(J["nodes"]); J["nodes"].append(q)
        if any(n.at): q["translation"] = [float(x) for x in n.at]
        if n.info: q["extras"] = n.info
        G, morph = n.soup()
        if G:
            P = []
            for m in MATS:
                if m not in G: continue
                A = G[m]; key = np.round(A, 5); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); order = np.argsort(np.argsort(first)); U = A[np.sort(first)]; I = order[inv].astype(np.uint16 if len(U) < 65535 else np.uint32)
                at = {"POSITION": acc(U[:, :3].astype(np.float32), 5126, "VEC3", 34962, mm=True), "NORMAL": acc(U[:, 3:6].astype(np.float32), 5126, "VEC3", 34962)}
                g = np.clip(np.round(U[:, 6] * 255), 0, 255).astype(np.uint8); at["COLOR_0"] = acc(np.stack([g, g, g, np.full(len(g), 255, np.uint8)], 1), 5121, "VEC4", 34962, True)
                if m == "glow" or np.abs(U[:, 7:9]).max() > 0: at["TEXCOORD_0"] = acc(U[:, 7:9].astype(np.float32), 5126, "VEC2", 34962)
                p = {"attributes": at, "indices": acc(I, 5123 if I.dtype == np.uint16 else 5125, "SCALAR", 34963), "material": MATS.index(m)}
                if morph: p["targets"] = [{"POSITION": acc((U[:, k:k + 3] - U[:, :3]).astype(np.float32), 5126, "VEC3", None, mm=True), "NORMAL": acc((U[:, k + 3:k + 6] - U[:, 3:6]).astype(np.float32), 5126, "VEC3", None)} for k in (9, 15)]
                P.append(p)
            M = {"name": n.name, "primitives": P}
            if morph: M["weights"] = [0, 0]; M["extras"] = {"targetNames": ["open", "squeeze"]}
            q["mesh"] = len(J["meshes"]); J["meshes"].append(M)
        if n.kids: q["children"] = [put(k) for k in n.kids]
        return i
    J["scenes"][0]["nodes"] = [put(n) for n in nodes]
    if scene_info: J["scenes"][0]["extras"] = scene_info
    while len(B) % 4: B.append(0)
    J["buffers"] = [{"byteLength": len(B)}]; j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + bytes(B))
    return 28 + len(j) + len(B)
