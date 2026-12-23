"""PADDLING, the fjord's rock (Blender D): the fangs of the rapids and the walls of the narrows.
    blender -b --factory-startup -P rock.py -- <out> [rapids] [narrows]        needs <out>/land.glb (node look/land.cjs <out>/land.glb)"""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import stone  # noqa: E402
from vol import sst, hexl  # noqa: E402
from stone import wedge, Block  # noqa: E402
from land import Land, Strip, shore  # noqa: E402
from pdl import join, face, lerp, grid, write_glb, tidy, cone  # noqa: E402
MATS = {"M_ToyStone": {}, "M_ToySnow": {}, "M_ToyShiny": {}}
ICE_T, ICE_M, ICE_B, WHITE = hexl("#D3F0FA"), hexl("#6DBFE8"), hexl("#2B5FB4"), hexl("#F4FBFF")


def pts(b):
    return np.concatenate([P for _, P in stone.solid(b.planes)])


def shift(b, v):
    v = np.asarray(v, float)
    q = Block([(n, d + n @ v) for n, d in b.planes], b.edge, b.snow, b.tone, b.light, b.small)
    return q


def to_side(b, sd, d, y=99.0):
    """moves a block sideways until its nearest corner (below y) stands d metres from the middle of the course"""
    P = pts(b)
    P = P[P[:, 1] < y] if (P[:, 1] < y).any() else P
    return shift(b, (sd * (d - (P[:, 0] * sd).min()), 0, 0))


def fang(rs, sd, z, r, H, ln, edge, y0=-1.6, back=None, **k):
    """a rock like a tooth: it leans over the water, its top is one slope that falls away to the bank"""
    c = rs.uniform(0.62, 0.95) if back is None else back
    return wedge(rs, sd * 16, z, r * 0.80, y0, H - 0.75 * c * r, "step", 5, slope=(3, 9), turn=(math.pi if sd > 0 else 0) + rs.uniform(-0.35, 0.35), lean=(-sd * ln, rs.uniform(-0.05, 0.10)), snow=1.0, edge=edge, cap=(-sd * c, rs.uniform(-0.30, 0.30)), **k)


def paint(P, N, c, A, edge):
    """deeper towards the water (its wet foot is made by stone.build)"""
    return c * (0.74 + 0.26 * sst(0.0, 7.0, P[:, 1]))[:, None]


def collect(L):
    r = {}
    for m, q in L:
        if q is not None and len(q[3]):
            r.setdefault(m, []).append([np.asarray(q[0], float), np.asarray(q[1], float), np.asarray(q[2], float), np.asarray(q[3])])
    return [(m, tidy(join(v))) for m, v in r.items()]


def drape(L, S, lift=0.0):
    return [(m, S.bend(q)) for m, q in collect(L)]


def nearest(parts, y1):
    """how near the rock comes to the middle of the course, below the height y1 -> (metres, at which z)"""
    P = np.concatenate([q[0] for _, q in parts])
    P = P[P[:, 1] < y1]
    i = np.abs(P[:, 0]).argmin()
    return round(float(abs(P[i, 0])), 2), round(float(P[i, 2]), 1)


# ---------------------------------------------------------------- the rapids: fangs that lean over the white water
def clear(bs, lo, hi, most=1.7):
    """keep blocks (one, or two that stand on each other) really out of the stretch lo..hi of the bank: push them aside, or give None when it is too far"""
    q = np.concatenate([P for b in bs for t, P in stone.solid(b.planes)])[:, 2]
    a, e = q.min(), q.max()
    if e <= lo or a >= hi:
        return bs
    p = lo - e if e - lo < hi - a else hi - a
    print("   in the waterfall's gap: %.1f to %.1f, moved %.2f" % (a - lo, e - lo, p) if abs(p) <= most else "   in the waterfall's gap: %.1f to %.1f, left out" % (a - lo, e - lo))
    return [shift(b, (0, 0, p)) for b in bs] if abs(p) <= most else None


def rapids(L):
    s0, s1, out = 163.0, 207.0, []
    S = Strip((s0 + s1) / 2)
    g = S.ground(L, s0 - S.s - 4, s1 - S.s + 4, 32)
    for sd, name in ((1, "Rapids_L"), (-1, "Rapids_R")):
        rs, B = np.random.RandomState(31 if sd > 0 else 58), []
        free = lambda a, e: sd > 0 and a - e < 192.6 and a + e > 183.4                     # (the waterfall)
        # the fangs: at the edge of the water, high, bent over it like teeth; their backs slope away and carry the snow
        for s, H, r, ln, e in ((166.8, 6.6, 1.9, 0.20, 0.5), (172.6, 11.5, 2.7, 0.25, 0.3), (178.6, 7.4, 1.9, 0.22, 0.0), (195.6, 9.6, 2.3, 0.24, 0.3), (201.6, 6.2, 1.9, 0.20, 0.7)) if sd > 0 else (
                (165.6, 6.0, 1.9, 0.18, 0.6), (171.4, 8.2, 2.1, 0.22, 0.2), (178.2, 12.5, 2.8, 0.25, 0.2), (185.4, 7.2, 1.9, 0.22, 0.0), (191.0, 10.2, 2.4, 0.24, 0.2), (197.6, 6.6, 2.0, 0.20, 1.0), (203.6, 5.2, 1.9, 0.18, 2.2)):
            z, sh = s - S.s, shore(s, sd)
            b = fang(rs, sd, z, r, H, ln, 0.17)
            B.append(to_side(b, sd, sh - 0.5 + e, 1.0))
            for k, (q, w) in enumerate(((rs.uniform(0.42, 0.55), 0.70), (rs.uniform(0.22, 0.32), 0.52))):      # its broken neighbours
                B.append(to_side(fang(rs, sd, z + (-1 if (k + (H > 8)) % 2 else 1) * r * (1.02 + 0.12 * k), r * w, H * q, ln * 0.7, 0.14), sd, sh - 0.9 + e - 0.2 * k, 1.0))
        # behind them, half in the slope
        for s in np.arange(s0 + 4, s1 - 1, 8.6):
            s += rs.uniform(-1, 1)
            r = rs.uniform(2.3, 3.1)
            if free(s, r):
                continue
            H = float(g(sd * (shore(s, sd) + 3.4), s - S.s)) + rs.uniform(2.6, 5.0)
            B.append(to_side(fang(rs, sd, s - S.s, r, H, 0.12, 0.20), sd, shore(s, sd) + rs.uniform(0.5, 1.2), 3.0))
        # boulders in the water, low and wet: nothing nearer than 10.7 m
        for s, r, H, d in ((168.6, 1.0, 1.3, 11.2), (175.4, 1.25, 1.9, 10.95), (182.0, 0.8, 1.1, 10.9), (193.6, 0.9, 1.0, 11.0), (198.6, 1.2, 1.7, 11.2), (204.2, 1.0, 1.1, 12.4)) if sd > 0 else (
                (168.4, 1.15, 1.6, 11.2), (174.6, 0.95, 1.2, 10.9), (182.2, 1.2, 1.8, 10.85), (188.2, 0.9, 1.1, 10.9), (194.4, 1.2, 1.7, 11.2), (200.6, 1.0, 1.2, 12.6)):
            b = wedge(rs, sd * 12, s - S.s, r * 0.80, -1.3, H, "step", 7, slope=(9, 27), lean=(-sd * 0.12, rs.uniform(-0.1, 0.1)), snow=1.1, edge=0.26, cap=(-sd * rs.uniform(0.05, 0.3), rs.uniform(-0.3, 0.3)))
            B.append(to_side(b, sd, d))
        if sd > 0:
            B = [c[0] for c in (clear([b], 183.7 - S.s, 192.3 - S.s) for b in B) if c]
        for e, fine in (("", True), ("_far", False)):
            q = stone.build([b for b in B], g, 0.5, 5, fine=fine, snow_h=0.42, warm=0.35, paint=paint, bed=1.6, wet=0.85)
            if fine:
                print(name, "nearest below 3 m", nearest(collect(q), 3), "anywhere", nearest(collect(q), 99), "highest", round(max(float(m[0][:, 1].max()) for _, m in q), 1))
            out.append(dict(name=name + e, at=(S.x0, 0, S.z0), mesh=drape(q, S)))
    return out


# ---------------------------------------------------------------- ice on the rock
def face_at(b, sd, y, z):
    """how far from the middle of the course the front of the block is at this height"""
    return max(((d - n[1] * y - n[2] * z) / n[0]) * sd for n, d in zip(b.N, b.D) if n[0] * sd < -0.12)


def rim(b, sd):
    """the edge of the block's top that hangs over the water: two points"""
    T = [(b.N[t][1], P) for t, P in stone.solid(b.planes) if t >= 0]
    P = max(T, key=lambda q: q[0])[1]
    E = [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
    return min(E, key=lambda e: (e[0][0] + e[1][0]) * sd / 2 - 0.15 * np.linalg.norm(e[1] - e[0]))


def icicles(rs, b, sd, n, h, fine):
    a, c = rim(b, sd)
    if n < 1 or not fine:
        return []
    out, w = [], np.linalg.norm(c - a)
    for i in range(n):
        t = (i + 0.5 + rs.uniform(-0.35, 0.35)) / n
        p = lerp(a, c, [t])[0] if a.ndim > 1 else a + (c - a) * t
        l, r = h * rs.uniform(0.45, 1.1) * (1 - 0.8 * abs(t - 0.5)), min(0.16, 0.42 * w / n) * rs.uniform(0.7, 1.1)
        root = p + np.array((sd * r * 0.35, 0.10, 0))
        out.append(cone(root, root - np.array((sd * 0.05, l, 0)), r, ICE_T, 4, tipcol=ICE_M))
    return [("M_ToyShiny", face(m)) for m in out]


def seep(rs, b, sd, zc, w, top, low, fine):
    """water that ran down the rock and froze: ribs of ice on the face of the block, with ragged ends"""
    e = rim(b, sd)                                                                       # (only as wide as the edge it runs over)
    z0, z1 = sorted((e[0][2], e[1][2]))
    w = min(w, (z1 - z0) * 0.8 - 0.3)
    if w < 0.9:
        return ("M_ToyShiny", None)
    zc = min(max(zc, z0 + 0.25 + w / 2), z1 - 0.25 - w / 2)

    kf = max((i for i in range(len(b.N)) if b.N[i][0] * sd < -0.12), key=lambda i: (b.D[i] - b.N[i][1] * (top - 1) - b.N[i][2] * zc) / b.N[i][0] * sd)

    def front(y, z):                                                                     # (one face only: ice does not run round a corner)
        return (b.D[kf] - b.N[kf][1] * y - b.N[kf][2] * z) / b.N[kf][0]
    cols, a = [], zc - w / 2
    W_ = rs.uniform(0.7, 1.3, max(2, round(w / 0.62)))
    for q in W_ / W_.sum() * w:
        cols.append((a, q, rs.uniform(0.0, 0.42)))
        a += q
    V = (0.0, 0.10, 0.36, 0.68, 0.93, 1.0) if fine else (0.0, 0.5, 1.0)
    U = [p for i, (a, q, e) in enumerate(cols) for p in (((a, 0, i), (a + 0.3 * q, 0.9, i), (a + 0.7 * q, 0.9, i)) if fine else ((a, 0, i), (a + 0.5 * q, 1, i)))] + [(cols[-1][0] + cols[-1][1], 0, len(cols) - 1)]
    P, K = np.empty((len(V), len(U), 3)), np.empty((len(V), len(U), 3))
    mix = lambda a, b, t: a + (b - a) * t
    for i, v in enumerate(V):
        for j, (z, k, c) in enumerate(U):
            e = cols[c][2] if k else max(cols[c][2], cols[max(c - 1, 0)][2]) + 0.05
            y = low + (top - low) * (e + (1 - e) * v)
            o = (0.03 if k else -0.03) + k * cols[c][1] * (0.10 + 0.50 * math.sin(min(1.0, v * 1.6 + 0.12) * math.pi * 0.62) * (1 - 0.55 * v))
            zz = z + ((cols[c][0] + cols[c][1] / 2) - z) * (0.75 if v == 0 and k else 0)
            P[i, j] = (front(y, zz) - sd * o, y, zz)
            K[i, j] = mix(mix(ICE_M, ICE_T, 0.25 + 0.75 * v), WHITE, 0.45 * v) if k else mix(ICE_B, ICE_M, 0.35 + 0.4 * v)
    q, m = grid(P, K, (-sd, 0.15, 0)), len(U)
    a = np.array([i * m + j for i in range(len(V) - 1) for j in range(m - 1)])                # (one sheet, one side: every triangle goes the same way round)
    I = np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
    n = np.cross(q[0][I[:, 1]] - q[0][I[:, 0]], q[0][I[:, 2]] - q[0][I[:, 0]])
    q[3] = I[:, ::-1] if (n * q[1][I].sum(1)).sum() < 0 else I
    return ("M_ToyShiny", q)


# ---------------------------------------------------------------- the narrows: two walls, a gate of towers in front, a gap for the waterfall, landings for the footbridge
BRIDGE = 366.0


def narrows(L):
    S = Strip(364.0)
    g = S.ground(L, 326 - S.s, 402 - S.s, 40)
    out = []
    for sd, name in ((1, "Narrows_L"), (-1, "Narrows_R")):
        rs, B, ICE = np.random.RandomState(11 if sd > 0 else 23), [], []
        gap = lambda a, r: sd < 0 and a - r < 353.0 and a + r > 347.0                       # (the waterfall)
        out_of = lambda bs: clear(bs, 347.7 - S.s, 352.3 - S.s) if sd < 0 else bs
        at_bridge = lambda a, r: abs(a - BRIDGE) < r + 2.6
        # the towers of the gate, then column beside column
        s, i = 332.4 if sd < 0 else 334.4, 0
        while s < 396:
            r = (3.9 if i == 0 else rs.uniform(2.7, 3.6))
            H = (25.5 if sd < 0 else 24.0) if i == 0 else rs.uniform(16.5, 22.5) * (1 - 0.45 * sst(380, 398, s))
            if gap(s, r * 0.9):
                s += 1.0
                continue
            d = max(13.0, min(shore(s + q, sd) for q in (-r, 0, r)) - 0.45) + rs.uniform(0.0, 0.35)      # (every foot stands in the water: nothing hangs on the slope)
            if at_bridge(s, r):
                d = 17.6
            ln, z = rs.uniform(0.05, 0.10), s - S.s
            if i % 3 != 1:                                                              # two storeys: a wide foot with a ledge full of snow, a narrower column on it, set back and turned
                h = H * rs.uniform(0.42, 0.66)
                low = to_side(fang(rs, sd, z, r * 1.10, h, ln * 0.6, 0.22, y0=-1.8, back=rs.uniform(0.15, 0.35)), sd, d, 2.0)
                b = fang(rs, sd, z + rs.uniform(-0.15, 0.15) * r, r * 0.80, H, ln * 1.2, 0.22, y0=-1.8, back=rs.uniform(0.3, 0.6))
                b = shift(b, (sd * (face_at(low, sd, h - 0.8, z) + rs.uniform(0.7, 1.3) - face_at(b, sd, h - 0.8, z)), 0, 0))
                q = out_of([low, b])
                low, b = q or (None, None)
                B.append(low)
            else:
                b = to_side(fang(rs, sd, z, r, H, ln, 0.22, y0=-1.8, back=rs.uniform(0.25, 0.6)), sd, d, 2.0)
                b = (out_of([b]) or [None])[0]
            B.append(b)
            if i == 0:                                                                  # shoulders of the gate's tower
                for q, w, o in ((0.78, 0.62, -1.05), (0.50, 0.55, -1.75)):
                    B.append(to_side(fang(rs, sd, z + o * r, r * w, H * q, ln, 0.20, y0=-1.8, back=0.5), sd, max(13.0, min(shore(s + o * r - 2, sd), shore(s + o * r + 2, sd)) - 0.35), 2.0))
            if b and not at_bridge(s, r):
                ICE.append((b, "i", 5 if i else 7, 2.0))
                if i in (2, 5, 9):
                    ICE.append((b, "s", s - S.s, r * 1.0))
                q = rs.uniform(0.25, 0.62)                                              # a broken step in front of it
                ss = s + rs.choice((-1, 1)) * r * rs.uniform(0.6, 1.0)
                if not gap(ss, r * 0.6 + 1.6) and not at_bridge(ss, 1.0):
                    c = to_side(fang(rs, sd, ss - S.s, r * rs.uniform(0.50, 0.66), H * q, 0.05, 0.17, y0=-1.8), sd, max(12.8, shore(ss, sd) - 0.9), 2.0)
                    c = (out_of([c]) or [None])[0]
                    B.append(c)
                    if c and H * q > 6:
                        ICE.append((c, "i", 3, 1.1))
            s += r * 1.60
            i += 1
        # the landing of the bridge: a flat rock 9.55 m up
        z = BRIDGE - S.s
        side = [((-sd, 0.05, 0.03), 13.3 * -1 + 0.05 * 9.55 + 0.03 * z), ((-sd * 0.42, 0.06, 1.0), None), ((-sd * 0.36, 0.08, -1.0), None), ((sd, 0.05, 0.1), 21.0), ((0, 1.0, 0), 9.55), ((0, -1.0, 0), 1.8)]
        side = [(n, d if d is not None else np.dot(n, (sd * 13.3, 9.55, z + np.sign(n[2]) * 1.75))) for n, d in side]
        c = Block(side, edge=0.18, snow=0.55)
        B.append(c)
        # pinnacles right behind the wall
        for s, r, H in ((341.0, 3.0, 25.0), (358.5, 3.4, 26.5), (373.5, 3.0, 23.5), (384.0, 3.0, 18.5)) if sd > 0 else ((341.5, 2.9, 24.0), (358.0, 3.2, 27.0), (375.0, 3.2, 24.5), (386.0, 2.8, 18.0)):
            B.append(to_side(fang(rs, sd, s - S.s, r, H, 0.04, 0.22, y0=2.0, back=0.5), sd, shore(s, sd) + 4.6, 30.0))
            B[-1] = (out_of([B[-1]]) or [None])[0]
        B = [b for b in B if b]
        for e, fine in (("", True), ("_far", False)):
            q = stone.build(B, g, 0.5, 5, fine=fine, snow_h=0.5, warm=0.35, paint=paint, bed=2.0, wet=0.95)
            r2 = np.random.RandomState(5)
            for b, kind, a, h in ICE:
                top = rim(b, sd)
                hh = float(min(top[0][1], top[1][1]))
                if kind == "i":
                    q += icicles(r2, b, sd, a, h, fine)
                else:
                    q.append(seep(r2, b, sd, a, h, hh - 0.6, max(0.6, hh - r2.uniform(8, 12)), fine))
            if fine:
                print(name, "blocks", len(B), "nearest below 3 m", nearest(collect(q), 3), "anywhere", nearest(collect(q), 99), "highest", round(max(float(m[0][:, 1].max()) for _, m in q), 1))
            out.append(dict(name=name + e, at=(S.x0, 0, S.z0), mesh=drape(q, S)))
    return out


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    L = Land(os.path.join(A[0], "land.glb"))
    for n in A[1:] or ["rapids", "narrows"]:
        write_glb(os.path.join(A[0], n + ".glb"), globals()[n](L), MATS)
