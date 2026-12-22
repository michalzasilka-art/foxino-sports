"""Shapes, colours and the GLB file for Rob (numpy only, runs in Blender's Python).
Axes are the game's: x = Rob's left, y = up, z = his front. A shape is made in the frame of its bone (the limb hangs along -y)
and moved to the bone's place at rest. Every bone is unturned at rest, so a clip's rotation is the bone's turn away from
"stands straight, arms down, palms to the front"."""
import json
import math
import struct

import numpy as np


# ------------------------------------------------------------------ colours: light, base, shade, deep (sRGB)
RAMPS = {
    "turq":   ("#8AECF3", "#3FC7E4", "#2788CC", "#2A3F9A"),      # the body
    "turqd":  ("#5FD6EA", "#2FAFD6", "#2473BC", "#28348C"),      # its second plates (a little deeper)
    "indigo": ("#5B52C6", "#3B3398", "#2B2375", "#1D1652"),      # rings, collars
    "dark":   ("#5A5F92", "#343762", "#23234A", "#171534"),      # rubber in the joints, soles
    "metal":  ("#EEF2FF", "#B9C0DC", "#7F83B4", "#45447E"),      # joint balls, rods
    "ink":    ("#1B2150", "#0D1130", "#0A0C24", "#070818"),      # the screen
    "rim":    ("#F4FFFB", "#C6F5F0", "#8CCFE0", "#5A7FC0"),      # the light edge round the screen
    "orange": ("#FFB24E", "#FF8A1F", "#E85A2A", "#A03050"),      # gloves, ears
    "oranged": ("#FF9A3A", "#F4701C", "#CC4530", "#8A2A55"),     # their seams and cuffs
    "palm":   ("#FFE9BE", "#FFD08A", "#F09A62", "#B25A66"),      # the soft inside of the gloves
    "heart":  ("#FF7272", "#FF2F48", "#D01850", "#7E1450"),
    "glow":   ("#FFD064", "#FF9A24", "#E8641A", "#A83A1E"),      # behind the hatch
    "can":    ("#FF8A3C", "#F2501E", "#C8321E", "#8A2430"),
    "bolt":   ("#FFFBD2", "#FFF09A", "#FFD860", "#FFB030"),
    "eye":    ("#F2FCFF", "#C9F3FF", "#A8E2FF", "#7FC4FF"),
    "cream":  ("#FFFFFF", "#F6F3EA", "#D2CCE4", "#9B92C4"),
    "string": ("#FFFFFF", "#F1F4FF", "#CDD2F0", "#A4A8D8"),
}


def s2l(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def hexlin(h):
    h = h.lstrip("#")
    return s2l(tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
oklab = lambda c: M2 @ np.cbrt(M1 @ np.asarray(c))
unlab = lambda q: np.clip(I1 @ (I2 @ q) ** 3, 0, 1)
LAB = {k: [oklab(hexlin(h)) for h in v] for k, v in RAMPS.items()}


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def colour(ramp, h, dark=0.0):
    """h 0..1 = bottom..top of the part (0.5 = the base colour), dark 0..1 = crease. -> linear RGB"""
    li, ba, sh, de = LAB[ramp]
    c = ba + (li - ba) * 0.62 * sst(0.45, 1.05, h) if h > 0.45 else ba + (sh - ba) * 0.46 * sst(0.45, -0.1, h)
    if dark > 0:
        c = c + (sh - c) * min(1.0, dark * 1.35)
        c = c + (de - c) * 0.8 * sst(0.4, 1.0, dark)
    return unlab(c)


def across(ramp, t):
    """t 0..1 over the whole ramp, deep -> light (for lamps)"""
    q = LAB[ramp][::-1]
    t = min(.9999, max(0.0, t)) * 3
    i = int(t)
    return unlab(q[i] + (q[i + 1] - q[i]) * (t - i))


# ------------------------------------------------------------------ geometry
def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def supel(t, e):
    """unit superellipse (e = 2 round, 4 = a square with round corners)"""
    c, s = math.cos(t), math.sin(t)
    return math.copysign(abs(c) ** (2 / e), c), math.copysign(abs(s) ** (2 / e), s)


class Geo:
    """points + triangles; each triangle knows its bone, material, colour ramp, smoothing group and colour gradient"""

    def __init__(self):
        self.V, self.F, self.A, self.UV = [], [], [], {}
        self.now = dict(bone="Chest", mat="M_ToyShiny", ramp="turq", grp=0, y0=0.0, y1=1.0, ao=1.0, flat=None, fade=None)
        self.at = np.zeros(3)
        self.R = np.eye(3)
        self.ngrp = 1

    def use(self, **k):
        self.now = {**self.now, **k}
        if "grp" not in k:
            self.now["grp"] = self.ngrp
            self.ngrp += 1
        return self

    def place(self, at=(0, 0, 0), R=None):
        self.at, self.R = np.asarray(at, float), np.eye(3) if R is None else R
        return self

    def v(self, p):
        self.V.append(self.R @ np.asarray(p, float) + self.at)
        return len(self.V) - 1

    def tri(self, a, b, c, **k):
        if a == b or b == c or a == c:
            return
        A, B, C = self.V[a], self.V[b], self.V[c]
        if np.linalg.norm(np.cross(B - A, C - A)) < 1e-10:
            return
        self.F.append((a, b, c))
        self.A.append({**self.now, **k} if k else self.now)

    def quad(self, a, b, c, d, **k):
        V = self.V
        if np.linalg.norm(V[a] - V[c]) <= np.linalg.norm(V[b] - V[d]) + 1e-9:
            self.tri(a, b, c, **k)
            self.tri(a, c, d, **k)
        else:
            self.tri(a, b, d, **k)
            self.tri(b, c, d, **k)

    def ring(self, pts):
        return [self.v(p) for p in pts]

    def bridge(self, A, B, **k):
        """two rings of the same length (or one point); A below B, both turning x -> z"""
        n = max(len(A), len(B))
        for i in range(n):
            j = (i + 1) % n
            if len(A) == 1:
                self.tri(A[0], B[i], B[j], **k)
            elif len(B) == 1:
                self.tri(A[i], B[0], A[j], **k)
            else:
                self.quad(A[i], B[i], B[j], A[j], **k)

    # -------------------------------------------------------------- a turned shape round the y axis
    def lathe(self, prof, n, sx=1.0, sz=1.0, e=2.0, warp=None, phase=0.0):
        """prof: [(y, r, {colour of the band up to the next point}), ...] from the bottom, up the outside, in at the top.
        r = 0 closes the end with one point."""
        rings = []
        for q in prof:
            y, r = q[0], q[1]
            ex = q[2] if len(q) > 2 else {}
            pts = [(0.0, y, 0.0)] if r < 1e-6 else [(c * r * sx, y, s * r * sz) for c, s in (supel(2 * math.pi * (i + phase) / n, e) for i in range(n))]
            if warp:
                pts = [warp(np.array(p)) for p in pts]
            rings.append((self.ring(pts), ex))
        for (A, k), (B, _) in zip(rings, rings[1:]):
            self.bridge(A, B, **k)
        return rings

    # -------------------------------------------------------------- a shape built of rings round the z axis (seen from the front)
    def rings(self, L, close0=False, close1=False):
        """L: [(points turning x -> y, {colour of the band to the next ring})], from the middle of the front outwards and round to the back"""
        R = [(self.ring(p), k) for p, k in L]
        for (A, k), (B, _) in zip(R, R[1:]):
            self.bridge(A, B, **k)
        return R

    # -------------------------------------------------------------- a round bar along a path
    def tube(self, path, radii, n, cap0=1, cap1=1, squash=(1, 1), up=(0, 0, 1), phase=0.0):
        """caps: 0 open, 1 = round end (one extra ring), 2 = rounder"""
        P = [np.asarray(p, float) for p in path]
        T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]
        T = [t / np.linalg.norm(t) for t in T]
        st = []
        for c, i, s in ((cap0, 0, -1), (cap1, len(P) - 1, 1)):
            e = []
            r = radii[i]
            if c:
                e.append((P[i] + T[i] * s * r, 0.0, T[i]))
                for q in range(c, 0, -1):
                    a = math.pi / 2 * q / (c + 1)
                    e.append((P[i] + T[i] * s * r * math.sin(a), r * math.cos(a), T[i]))
            st.append(e)
        seq = st[0] + [(P[i], radii[i], T[i]) for i in range(len(P))] + st[1][::-1]
        R = []
        up = np.asarray(up, float)
        for p, r, t in seq:
            u = up - t * (up @ t)
            u /= np.linalg.norm(u)
            w = np.cross(t, u)
            R.append(self.ring([p]) if r < 1e-6 else self.ring([p + (w * math.cos(a) * squash[0] + u * math.sin(a) * squash[1]) * r for a in (2 * math.pi * (i + phase) / n for i in range(n))]))
        for A, B in zip(R, R[1:]):
            self.bridge(A, B)
        return R

    def ball(self, c, r, n, m, s=(1, 1, 1), y0=-1.0, y1=1.0):
        """a ball (or the slice y0..y1 of it), pole up"""
        a0, a1 = math.asin(max(-1, y0)), math.asin(min(1, y1))
        prof = [(math.sin(a) * r, max(0.0, math.cos(a)) * r if abs(abs(a) - math.pi / 2) > 1e-6 else 0.0) for a in (a0 + (a1 - a0) * i / m for i in range(m + 1))]
        at, R = self.at, self.R
        self.at = at + R @ np.asarray(c, float)
        self.R = R @ np.diag(s)
        self.lathe(prof, n)
        self.at, self.R = at, R

    def plate(self, outline, h, bevel, z=lambda x, y: 0.0, nrm=None, back=False, fan=None):
        """a raised shape on a surface: outline (x, y) turning left; h = height; bevel = round edge; z(x, y) = the surface under it"""
        O = [np.asarray(p, float) for p in outline]
        n = len(O)

        def inset(d):
            out = []
            for i in range(n):
                a, b, c = O[i - 1], O[i], O[(i + 1) % n]
                e1, e2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
                n1, n2 = np.array([-e1[1], e1[0]]), np.array([-e2[1], e2[0]])
                m = n1 + n2
                m = m / max(0.35, (m @ m) / 2)
                out.append(b + m * d)
            return out
        lift = lambda p, q: (p[0], p[1], z(p[0], p[1]) + q)
        I = inset(bevel)
        rows = [self.ring([lift(p, 0) for p in O]), self.ring([lift(p, h - bevel * 0.7) for p in O]), self.ring([lift(p, h) for p in I])]
        for A, B in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.quad(A[i], A[j], B[j], B[i])
        if fan is not None:
            for t in fan:
                self.tri(*[rows[-1][i] for i in t])
        else:
            c = np.mean(I, axis=0)
            m = self.v(lift(c, h))
            for i in range(n):
                self.tri(rows[-1][i], rows[-1][(i + 1) % n], m)
        return rows

    # -------------------------------------------------------------- finish
    def mirror(self, start, a="L", b="R"):
        """copy everything made since triangle `start` to the other side (x -> -x) and to the other bones"""
        n0 = len(self.V)
        F, A = self.F[start:], self.A[start:]
        used = sorted({i for f in F for i in f})
        new = {}
        for i in used:
            self.V.append(self.V[i] * (-1, 1, 1))
            new[i] = len(self.V) - 1
        g = {}
        for f, k in zip(F, A):
            self.F.append((new[f[0]], new[f[2]], new[f[1]]))
            q = g.get(id(k))
            if q is None:
                bn = k["bone"]
                q = g[id(k)] = {**k, "bone": bn[:-1] + b if bn.endswith(a) else bn, "grp": (k["grp"], "m")}
            self.A.append(q)
        return n0

    def bake(self, ao=None):
        """-> per material: positions, normals, colours, bone names, triangles. Points are shared only inside one group and one colour."""
        V = np.array(self.V)
        key, weld = {}, np.zeros(len(V), int)
        for i, p in enumerate(np.round(V, 6)):
            weld[i] = key.setdefault(tuple(p), i)
        F = np.array([[weld[i] for i in f] for f in self.F])
        ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
        F, A = F[ok], [a for a, o in zip(self.A, ok) if o]
        E = V[F]
        fn = np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0])
        area = np.linalg.norm(fn, axis=1)
        un = fn / np.maximum(area[:, None], 1e-12)
        N = {}
        for t, f in enumerate(F):
            for c in range(3):
                p, q, r = V[f[c]], V[f[(c + 1) % 3]], V[f[(c + 2) % 3]]
                u, w = q - p, r - p
                ang = math.acos(np.clip(u @ w / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-12), -1, 1))
                k = (f[c], A[t]["grp"])
                N[k] = N.get(k, 0) + un[t] * ang * math.sqrt(area[t])
        out = {}
        dark = ao(V, F, A, N) if ao else {}
        for t, f in enumerate(F):
            a = A[t]
            O = out.setdefault(a["mat"], dict(P=[], N=[], C=[], B=[], I=[], idx={}, UV=[]))
            tri = []
            for c in range(3):
                k = (f[c], a["grp"], a["ramp"], a["bone"], a["y0"], a["flat"])
                i = O["idx"].get(k)
                if i is None:
                    i = O["idx"][k] = len(O["P"])
                    n = N[(f[c], a["grp"])]
                    y = V[f[c]][1]
                    h = a["flat"] if a["flat"] is not None else (y - a["y0"]) / max(1e-6, a["y1"] - a["y0"])
                    O["P"].append(V[f[c]])
                    O["N"].append(n / max(1e-9, np.linalg.norm(n)))
                    O["C"].append(across(a["ramp"], a["fade"](V[f[c]])) if a["fade"] else colour(a["ramp"], h, a["ao"] * dark.get((f[c], a["grp"]), 0.0)))
                    O["B"].append(a["bone"])
                    O["UV"].append(self.UV.get(f[c], (0.0, 0.0)))
                tri.append(i)
            O["I"].append(tri)
        for O in out.values():
            del O["idx"]
            for q in "PNC":
                O[q] = np.array(O[q], np.float32)
            O["I"] = np.array(O["I"], np.uint32)
        return out


# ------------------------------------------------------------------ the GLB file
class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.j = dict(asset=dict(version="2.0", generator="rob_geo.py"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], skins=[], animations=[])
        self.mats = {}

    def acc(self, a, kind, target=None, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        ct = {"float32": 5126, "uint8": 5121, "uint16": 5123, "uint32": 5125, "int16": 5122}[a.dtype.name]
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
            d["min"] = np.atleast_1d(a.min(axis=0)).tolist()
            d["max"] = np.atleast_1d(a.max(axis=0)).tolist()
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def material(self, name):
        if name not in self.mats:
            pbr = dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0.9 if "Metal" in name else 0.0, roughnessFactor={"M_ToyShiny": 0.3, "M_ToyMetal": 0.35, "M_ToyGlow": 1.0}.get(name, 0.6))
            self.mats[name] = len(self.j["materials"])
            self.j["materials"].append(dict(name=name, pbrMetallicRoughness=pbr))
        return self.mats[name]

    def node(self, **k):
        self.j["nodes"].append(k)
        return len(self.j["nodes"]) - 1

    def mesh(self, name, prims, bones=None, uv=False):
        """prims from Geo.bake(); bones = {name: index} for a skinned mesh"""
        ps = []
        for m, O in prims.items():
            at = dict(POSITION=self.acc(O["P"], "VEC3", 34962, mm=True), NORMAL=self.acc(O["N"], "VEC3", 34962))
            C = np.concatenate([np.round(np.clip(O["C"], 0, 1) * 65535), np.full((len(O["C"]), 1), 65535)], axis=1).astype(np.uint16)
            at["COLOR_0"] = self.acc(C, "VEC4", 34962, norm=True)
            if uv:
                at["TEXCOORD_0"] = self.acc(np.array(O["UV"], np.float32), "VEC2", 34962)
            if bones:
                J = np.zeros((len(O["B"]), 4), np.uint8)
                J[:, 0] = [bones[b] for b in O["B"]]
                W = np.zeros((len(O["B"]), 4), np.float32)
                W[:, 0] = 1
                at["JOINTS_0"] = self.acc(J, "VEC4", 34962)
                at["WEIGHTS_0"] = self.acc(W, "VEC4", 34962)
            ps.append(dict(attributes=at, indices=self.acc(O["I"].reshape(-1).astype(np.uint16), "SCALAR", 34963), material=self.material(m)))
        self.j["meshes"].append(dict(name=name, primitives=ps))
        return len(self.j["meshes"]) - 1

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        j = {k: v for k, v in self.j.items() if v != []}
        j["buffers"] = [dict(byteLength=len(self.bin))]
        t = json.dumps(j, separators=(",", ":")).encode()
        t += b" " * (-len(t) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(t) + 8 + len(self.bin)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(self.bin), b"BIN\0") + self.bin)
