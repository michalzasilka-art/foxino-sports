"""THE RAVINE for ULTRA: Blender D's own scripts (../hp3-ravine) run again with the same blocks, places and seeds; their rock goes through urock.py, their ice is made finer here.
    blender -b --factory-startup -P uravine.py -- <any> <out folder> [walls1 walls2 walls3 walls4 river1 river2 tunnel]
writes <out>/rv-<piece>-u.glb with the node names of today: X near, X_LOD1 from the middle distance, X_LOD2 = today's light one."""
import math
import os
import sys
import time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "hp3-ravine")]
import numpy as np  # noqa: E402
import rv_lib as R0  # noqa: E402
import stone  # noqa: E402
import urock  # noqa: E402
import walls as W  # noqa: E402
import gorges as G  # noqa: E402
import tunnel as T  # noqa: E402
from rv_lib import C, M, Straight, lerp, noise, sst, unit, sheet, turn_to, parts, ICE_T, ICE_M, ICE_B, hexl  # noqa: E402
from urock import curve, thin  # noqa: E402

OUT, JOBS = sys.argv[sys.argv.index("--") + 2], sys.argv[sys.argv.index("--") + 3:]
WHITE = hexl("#EAF7FF")
OLD_BUILD, OLD_SAVE = stone.build, R0.save
NOW, KEPT, REC, CFG = [None], {}, [False], {}


def log(*a):
    print(*a, flush=True)


class Spy(Straight):
    """remembers the place that is built now"""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        NOW[0] = self


def save(out, name, nodes):
    if REC[0]:
        KEPT[name] = {n["name"]: n for n in nodes}
        return None
    old = KEPT.get(name, {})
    for n in [n for n in nodes if n["name"].endswith("_LOD1")]:
        if n["name"] in old:
            nodes = nodes + [{**old[n["name"]], "name": n["name"][:-1] + "2"}]
    log(name, {n["name"]: R0.tris(n["mesh"]) for n in nodes})
    used = [m for m in R0.MATS if any(m == a for n in nodes for a, _ in n.get("mesh") or [])]
    return M.write_glb(os.path.join(OUT, "rv-" + name + "-u.glb"), nodes, {m: R0.MATS[m] for m in used})


def eyes(z0, z1, high=(0.3, 3.0, 8.0), side=(-4, 0, 4), step=4.0):
    return np.array([(x, h, z) for z in np.arange(z0, z1, step) for x in side for h in high], float)


# ------------------------------------------------------------------ rock: walls and gorges
LAST = [None]


def groups(blocks):
    """left and right of the run, and what stands far outside, each in its own volume (small volumes: fine steps, little memory)"""
    out = {}
    for b in blocks:
        P = np.concatenate([p for _, p in stone.solid(b.planes)])
        out.setdefault(CFG["key"](P.min(0), P.max(0), P.mean(0)), []).append(b)
    return out


def build(blocks, ground=None, bury=0.8, seed=1, warm=0.5, light=1.0, fine=True, ao_k=1.0, solids=(), bed=2.2, keep=None, snow_h=0.5, paint=None, mat="M_ToyStone"):
    if CFG.get("own"):
        return CFG["own"](blocks, ground, seed, fine, paint, mat, keep)
    if fine:
        LAST[0] = blocks                                                               # (the lighter step keeps the small blocks too)
    blocks = LAST[0]
    k = groups(blocks)
    w = {q: len(L) * CFG["share"](q) for q, L in k.items()}
    bag = []
    for i, (q, L) in enumerate(sorted(k.items(), key=lambda t: str(t[0]))):
        for b in L:
            b.size = 0.55 if b.small else 1.0
        f = w[q] / sum(w.values())
        t = time.time()
        c = dict(CFG["rock"])
        c["vox"] = CFG["vox"](q)
        c["soft"] = 1 if c["vox"] > 0.12 else 0
        c["ice"] = int(round(c.get("ice", 0) * f))
        c["n_clefts"] = int(round(c.get("n_clefts", 0) * f + 0.3))
        c["n_splinters"] = int(round(c.get("n_splinters", 0) * f + 0.3))
        others = [b.at for u, l in k.items() if u != q for b in l] + list(solids)
        r = urock.rock(L, ground, seed + 11 * i, int(CFG["tris"][0 if fine else 1] * f), int(CFG["snow"][0 if fine else 1] * f), warm=warm, light=light, fine=fine, bury=min(bury, 0.6), solids=others, log=lambda *a: None, face=CFG["face"](q), **c)
        bag += r
        log("   ", q, "near" if fine else "far", len(L), "blocks", [(a, len(m[3])) for a, m in r], "%.0f s" % (time.time() - t))
    if CFG.get("more"):
        bag += CFG["more"](blocks, ground, fine)
    return bag


def bank(blocks, ground, fine, side, half, z0, z1, x1, high=0.75, wide=1.5, tris=(520, 170), seed=5):
    """snow blown against the foot of the rocks on one side"""
    solid = lambda P: np.min([b.at(P) for b in blocks], 0)
    m = urock.drift(solid, ground, (3.0, x1, z0, z1) if side > 0 else (-x1, -3.0, z0, z1), high, wide, seed, tris[0 if fine else 1], vox=0.2, ok=lambda X, Z: sst(0.15, 1.0, np.abs(X) - half(Z)))
    return [] if m is None else [("M_ToySnow", m)]


def seep(rs, b, sg, zc, w, top, low, fine):
    """as walls.seep, finer: round ribs of uneven width, waves where the water froze in turns, ragged ends that run out into icicles"""
    F = [(n, d) for n, d in zip(np.asarray(b.N, float), np.asarray(b.D, float)) if n[0] * sg > 0.12]

    def front(y, z):
        return min(((d - n[1] * y - n[2] * z) / n[0]) * sg for n, d in F) * sg
    cols, a = [], zc - w / 2
    while a < zc + w / 2 - 0.25:                                                       # (the same draws as today: the same places)
        q = rs.uniform(0.38, 0.85)
        cols.append((a, q, rs.uniform(0.0, 0.42)))
        a += q * 0.95
    r2 = np.random.RandomState(int(abs(zc * 100)) % 9999)
    more = []
    for a, q, e in cols:                                                               # a broad rib is two or three thin ones
        k = 1 if q < 0.62 else 2
        cut = np.sort(np.r_[0, r2.uniform(0.35, 0.65, k - 1), 1])
        more += [(a + q * cut[i], q * (cut[i + 1] - cut[i]) + 0.02, max(0.0, e + r2.uniform(-0.10, 0.16)), q) for i in range(k)]
    n, nv = (3, 9) if fine else (2, 6)
    V = np.linspace(0, 1, nv) ** 0.85
    U = [(a + w1 * j / n, math.sin(math.pi * j / n) ** 0.7 if j else 0.0, i) for i, (a, w1, e, q) in enumerate(more) for j in range(n)] + [(more[-1][0] + more[-1][1], 0.0, len(more) - 1)]
    P, K = np.empty((nv, len(U), 3)), np.empty((nv, len(U), 3))
    ph = r2.uniform(0, 6.28, len(more))
    ends = []
    for i, v in enumerate(V):
        for j, (z, k, c) in enumerate(U):
            a, w1, e0, q = more[c]
            e = e0 if k else max(e0, more[max(c - 1, 0)][2]) + 0.03
            y = low + (top - low) * (e + (1 - e) * v)
            ring = 0.5 + 0.5 * math.sin(y * 9.5 + ph[c] + 1.5 * math.sin(y * 2.1 + ph[c]))        # it froze in turns
            o = 0.03 + k * (w1 + 0.12) * (0.10 + 0.62 * math.sin(min(1.0, v * 1.6 + 0.12) * math.pi * 0.62) * (1 - 0.55 * v)) * (0.86 + 0.14 * ring)
            mid = a + w1 / 2
            zz = z + (mid - z) * (0.80 if v == 0 else 0.25 * max(0, 1 - v / 0.25))
            P[i, j] = (front(y, zz) + sg * o, y, zz)
            t = lerp(lerp(ICE_M[None], ICE_T, [0.20 + 0.75 * v + 0.16 * (ring - 0.5)]), WHITE, [0.55 * v * k + 0.18 * ring * k])[0]
            K[i, j] = lerp(lerp(ICE_B[None], ICE_M, [0.40 + 0.4 * v]), t[None], [min(1.0, 1.5 * k)])[0]
            if i == 0 and j % n == n // 2 and fine and e < 0.6:
                ends.append((P[0, j, 0] - sg * 0.02, y + 0.10, zz, 0.055 + 0.05 * w1, r2.uniform(0.25, 0.8)))
    m = [sheet(P, K, (sg, 0.15, 0))]
    if fine and ends:
        m += [stone.tidy(q) for q in urock.icicles(r2, ends, (ICE_T, ICE_M), 5)]
    return M.join(m)


def walls(no):
    name, s0, s1 = W.CHUNKS[no]
    seed = 70 + no
    W.enumerate = lambda L, *a: [(no, W.CHUNKS[no])] if L is W.CHUNKS else enumerate(L, *a)      # (one stretch alone, with its own number: the same seeds)
    W.Straight, W.save, W.plant, W.asked = Spy, save, lambda c: [], R0.asked
    REC[0], stone.build, W.seep = True, OLD_BUILD, OLD_SEEP
    W.make(OUT)
    REC[0], stone.build, W.seep = False, build, seep
    mid = (s0 + s1) / 2
    zz = np.arange(-60, 61, 1.0)
    H = np.array([C.half_all(mid + z) for z in zz])
    half = lambda Z: np.interp(Z, zz, H)

    def more(blocks, ground, fine):
        P = np.concatenate([p for b in blocks for _, p in stone.solid(b.planes)])
        z0, z1 = P[:, 2].min() - 1, P[:, 2].max() + 1
        z0, z1 = (z0, min(z1, 0.6)) if P[:, 2].mean() < 0 else (max(z0, -0.6), z1)       # (the two halves meet in the middle)
        return [q for sd in (-1, 1) for q in bank([b for b in blocks], ground, fine, sd, half, z0, z1, 13.0, seed=seed + sd)]
    n = {"wall_1": 1.0, "wall_2": 1.1, "wall_3": 0.8, "wall_4": 0.6}[name]
    CFG.clear()
    CFG.update(key=lambda a, b, c: ("L" if c[0] > 0 else "R", int(min(abs(a[0]), abs(b[0])) > 8.5)), share=lambda q: (1.0, 0.45)[q[1]], vox=lambda q: (0.105, 0.15)[q[1]], face=lambda q: np.array((-1.0 if q[0] == "L" else 1.0, 0, 0)), tris=(int(7000 * n), int(1900 * n)), snow=(int(1700 * n), int(440 * n)), more=more,
               rock=dict(rimh=(0.62, 0.05, 0.55), relief=0.26, least=-0.4, size=1.2, limit=16, thick=0.62, steps=0.0, ice=22, n_clefts=4, n_splinters=10, eyes=eyes(s0 - mid - 70, s1 - mid + 24), splinter_ok=lambda p: abs(p[0]) > half(p[2]) + 0.9, ice_ok=lambda P: np.abs(P[:, 0]) > half(P[:, 2]) + 0.8, less=lambda P: np.clip((np.abs(P[:, 0]) - half(P[:, 2]) - 0.3) / 0.9, 0.72, 1)))
    W.make(OUT)


OLD_SEEP, OLD_FLOES = W.seep, G.Gorge.floes


# ------------------------------------------------------------------ the rivers
def floes(g, seed, n, reach=21, fine=True):
    """as Gorge.floes: thick plates with broken outlines, a worn light edge in two steps, layers in their sides, snow the wind has left in the middle"""
    if not fine:
        return OLD_FLOES(g, seed, n, reach, True)                                      # (today's near ones are the middle step)
    rs, out = np.random.RandomState(seed), []
    for k in range(n):
        x, z, r = rs.uniform(-1, 1) * reach, rs.uniform(g.z0 + 2.2, g.z1 - 2.2), rs.uniform(1.0, 2.5)
        up, tip = rs.uniform(0.04, 0.20), rs.uniform(-0.07, 0.07, 2)
        if k < n * 0.4:
            z, r = (g.z0 + 1.5 if k % 2 else g.z1 - 1.5) + rs.uniform(-0.3, 0.3), rs.uniform(1.9, 3.4)
        elif k % 4 == 0:
            r, up, tip = rs.uniform(1.5, 2.4), 0.40, rs.choice((-1, 1), 2) * rs.uniform(0.35, 0.75, 2)
        m = int(rs.choice((5, 6, 7)))
        a = np.arange(m) / m * 2 * math.pi + rs.uniform(-0.35, 0.35, m)
        q = np.stack([np.cos(a) * r * rs.uniform(0.75, 1.15, m), np.zeros(m), np.sin(a) * r * rs.uniform(0.6, 1.0, m)], 1)
        th = rs.uniform(0.35, 0.6)
        r2 = np.random.RandomState(seed * 100 + k)                                      # broken sides: two or three points between two corners, a corner is cut off
        Q, near = [], fine and abs(x) < 8
        for i in range(m):
            p, p1 = q[i], q[(i + 1) % m]
            c = 0.14
            Q += [p + (p1 - p) * c]
            for t in (0.36, 0.64) if near and k % 3 == 0 else (0.5,) if abs(x) < 13 else ():
                Q.append(p + (p1 - p) * (t + r2.uniform(-0.07, 0.07)) - unit((p + p1) / 2) * r2.uniform(0.0, 0.10) * r)
            Q.append(p + (p1 - p) * (1 - c))
        q = np.array(Q)
        m = len(q)
        t = unit(np.array((-tip[0], 1, -tip[1])))
        tilt = lambda P: P + np.array((0, 1.0, 0)) * (P[:, :1] * tip[0] + P[:, 2:] * tip[1])
        side = unit(q)
        o = np.array((x, g.water + 0.05 + up, z))
        wob = lambda P, s: 0.05 * noise(P[:, 0] / 0.7 + k, P[:, 2] / 0.7, seed=s)
        snowy = r2.uniform(0.62, 0.80)
        rows = [(q * 0.95, -th, ICE_B * 1.1, side - (0, 0.2, 0)), (q * (0.97 + 0.05 * r2.uniform(0, 1, (m, 1))), -0.55 * th, lerp(ICE_B[None], ICE_M, [0.75])[0], side),
                (q, -0.16, ICE_M, side + (0, 0.1, 0)), (q * 0.985, -0.05, ICE_T, side * 0.8 + (0, 0.6, 0)), (q * 0.94, 0.0, lerp(ICE_T[None], WHITE, [0.5])[0], side * 0.3 + (0, 1.0, 0)), (q * snowy * (1 + 0.12 * r2.uniform(-1, 1, (m, 1))), 0.01, lerp(ICE_T[None], WHITE, [0.7])[0], side * 0.4 + (0, 1.0, 0)),
                (q * snowy * 0.86, 0.11, M.SNOW, side * 0.25 + (0, 1.0, 0)), (q * 0.34, 0.15, M.SNOW, side * 0.05 + (0, 1.0, 0))]
        if not near:
            rows = [rows[i] for i in ((0, 2, 3, 5, 6) if abs(x) < 13 else (0, 2, 5, 6))]
        elif k % 4:
            rows = [rows[i] for i in (0, 2, 3, 4, 5, 6)]
        V = np.concatenate([o + tilt(P * (1, 0, 1) + (0, h, 0)) for P, h, _, _ in rows] + [[o + (0, 0.16, 0)]])
        V[:, 1] += np.where(V[:, 1] > o[1] + 5, 0, 0)
        N = unit(np.concatenate([np.broadcast_to(nn, (m, 3)) for _, _, _, nn in rows] + [t[None]]))
        K = np.concatenate([np.repeat(np.asarray(c)[None], m, 0) * (1 + 0.10 * noise(np.arange(m) * 0.9, i * 2.0, seed=seed + k))[:, None] for i, (_, _, c, _) in enumerate(rows)] + [M.SNOW[None]])
        L = len(rows)
        I = [f for i in range(L - 1) for b in range(m) for f in ((i * m + b, (i + 1) * m + b, (i + 1) * m + (b + 1) % m), (i * m + b, (i + 1) * m + (b + 1) % m, i * m + (b + 1) % m))] + [((L - 1) * m + b, L * m, (L - 1) * m + (b + 1) % m) for b in range(m)]
        out.append(turn_to([V, N, np.clip(K, 0, 1), np.array(I)], None))
    return M.join(out)


def rims(g, fine=True):
    """as Gorge.rims: the snow behind the blocks of both edges. The ridden snow of ULTRA ends there with a cut edge (0 to 0.27 m high, highest at its side ridges): this lip covers it by a few centimetres and dives under it half a metre further on. Its front is a thick rounded cap that goes down into the rock: nobody looks under it"""
    out = []
    xs = np.linspace(-34, 34, 69) if fine else np.array([-34, -26, -19, -13, -10, -8, -6.5, -4.8, -3, 0, 3, 4.8, 6.5, 8, 10, 13, 19, 26, 34.0])
    k = g.bank
    E = np.array((0.24, 0.26, 0.30, 0.45, 0.75, 0.5 * (0.75 + k), k - 0.1, k + 0.4, k + 0.9, max(4.6, k + 2.4)) if fine else (0.24, 0.30, 0.45, k - 0.1, k + 0.4, max(4.6, k + 2.4)))
    col = lerp(np.repeat(M.SNOW[None], len(E), 0), hexl("#8FB0EA"), np.interp(E, (0.24, 0.26, 0.30, 0.45), (0.75, 0.40, 0.10, 0.0)))
    lip = np.interp(np.abs(xs), (4.0, 5.2, 6.4, 8.2, 10.0, 12.0), (0.13, 0.19, 0.32, 0.32, 0.17, 0.12))
    for sd, zw, rim in ((-1, g.z0, g.near), (1, g.z1, g.far)):
        P = np.empty((len(xs), len(E), 3))
        for j, e in enumerate(E):
            y = np.array([float(rim(np.array([x]), np.array([zw + sd * max(e, k + 0.15)]))[0]) for x in xs])
            in_ = np.interp(e, (0.24, 0.26, 0.30, 0.45, 0.75, k + 0.4, k + 0.9, E[-1]), (-1.50, -0.75, -0.32, -0.08, 0.0, 0.0, 1.0, 1.0))
            up = lip * (1 - max(0, in_)) + (-0.10 if e < E[-1] else -0.30) * max(0, in_) + min(0, in_)
            wave = 0.14 * noise(xs / 2.3, e / 1.4, seed=61) * sst(9.0, 13.0, np.abs(xs)) * (0 < j < len(E) - 1)
            P[:, j] = np.stack([xs, y + up + wave, zw + sd * (e + (0.10 * noise(xs / 1.9, sd * 3.0, seed=62) + 0.04) * (e < 0.7))], 1)
        out.append(sheet(P, np.broadcast_to(col[None], P.shape).copy(), (0, 1, 0)))
    return M.join(out)


def behind(g, fine):
    """dark rock right before the bare cut of the hill, on both banks: what one sees through a cleft between two blocks. The cut leans: at the ice it stands right at the edge, on top as far behind it as the bank is wide"""
    out = []
    xs = np.arange(-34, 34.1, 2.27 if fine else 5.7)
    vs = np.array((0, 0.3, 0.55, 0.8, 1.0) if fine else (0, 0.6, 1.0))
    for sd, zw, rim in ((-1, g.z0, g.near), (1, g.z1, g.far)):
        X, V = np.meshgrid(xs, vs, indexing="ij")
        q = noise(X / 1.9, V * 5.0, seed=91 + sd)
        X = X + 0.5 * noise(X / 1.3, V * 7.0, seed=95 + sd) * (V > 0) * (V < 1)
        top = np.array([float(rim(np.array([x]), np.array([zw + sd * (g.bank + 0.15)]))[0]) for x in X.ravel()]).reshape(X.shape) - 0.38
        lo = g.fl - 1.0
        P = np.stack([X, lo + (top - lo) * V, zw + sd * (g.bank * V - 0.24 - 0.30 * (0.5 + 0.5 * q))], -1)
        i, j = [a.ravel() for a in np.meshgrid(np.arange(len(xs) - 1), np.arange(len(vs) - 1), indexing="ij")]
        T = np.concatenate([np.stack([P[i, j], P[i + 1, j], P[i + 1, j + 1]], 1), np.stack([P[i, j], P[i + 1, j + 1], P[i, j + 1]], 1)])
        n = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
        T = np.where((n[:, 2] * -sd < 0)[:, None, None], T[:, ::-1], T)
        n = np.where((n[:, 2] * -sd < 0)[:, None], -n, n)
        col = np.clip(urock.ROCK_D * np.random.RandomState(7 + sd).uniform(0.62, 0.86, len(T))[:, None], 0, 1)
        out.append([T.reshape(-1, 3), np.repeat(n, 3, 0), np.repeat(col, 3, 0), np.arange(3 * len(T)).reshape(-1, 3)])
    return [("M_ToyStone", M.join(out))]


def fall(rs, x0, x1, y0, top, z, fine=True, col=1.25, throw=1.0):
    """as gorges.fall: columns grown together, two steps where it bulges, a broad foot; here every column is a bundle of thin ones, with rings, creases and curtains of icicles in rows"""
    xs, x = [], x0
    while x < x1 - 0.3:                                                                # (the same draws as today)
        w = rs.choice((0.55, 0.8, 1.15, 1.7), p=(0.25, 0.3, 0.27, 0.18)) * rs.uniform(0.85, 1.15) * col
        xs.append((x, min(w, x1 - x)))
        x += w * 0.94
    ph, len_ = rs.uniform(0, 6, len(xs)), rs.uniform(-0.05, 0.05, len(xs))
    r2 = np.random.RandomState(int(abs(x0 * 10)) + 5)
    U = []                                                                             # (x, how far out 0..1 on the big column, big column, small rib 0..1)
    for i, (a, w) in enumerate(xs):
        k = max(1, int(round(w / 0.52)))
        cut = np.r_[0, np.sort((np.arange(1, k) + r2.uniform(-0.25, 0.25, k - 1)) / k), 1]
        for u in range(k):
            for j in range(3 if fine else 2):
                t = cut[u] + (cut[u + 1] - cut[u]) * j / (3 if fine else 2)
                U.append((a + w * t, math.sin(math.pi * t) ** 0.55 if t > 0 else 0.0, i, abs(math.sin(math.pi * j / (3 if fine else 2))) ** 0.7, cut[u + 1] - cut[u]))
    U.append((xs[-1][0] + xs[-1][1], 0.0, len(xs) - 1, 0.0, 0.3))
    V = np.r_[np.linspace(0, 0.97, 13 if fine else 11), 1.0, 1.03, 1.06]
    P, K = np.empty((len(V), len(U), 3)), np.empty((len(V), len(U), 3))
    mid = (x0 + x1) / 2
    for i, v in enumerate(V):
        for j, (u, b, c, rib, rw) in enumerate(U):
            if v > 1.02:                                                               # (the columns overlap a little: on top that would be teeth)
                u = U[0][0] + (U[-1][0] - U[0][0]) * j / (len(U) - 1)
            w, t = xs[c][1], top(u)
            vv = min(1.0, max(0.0, v + (len_[c] if 0.1 < v < 0.9 else 0)))
            y = y0 + (t - y0) * min(v, 1.0)
            ring = 0.5 + 0.5 * math.sin(y * 7.5 + ph[c] * 3 + 1.2 * math.sin(y * 1.7 + ph[c]))
            out = 0.35 + 1.5 * throw * (1 - vv) ** 2.6 + 1.05 * throw * math.exp(-((vv - 0.42 - 0.05 * math.sin(c * 2.1)) / 0.09) ** 2) + 0.75 * throw * math.exp(-((vv - 0.78 - 0.04 * math.sin(c * 1.7)) / 0.08) ** 2)
            out += b * w * (0.52 + 0.18 * math.sin(ph[c] + v * 9)) + rib * rw * w * 0.34 * (0.75 + 0.25 * ring) + 0.05 * float(noise(np.array(u * 2.3), y * 1.1, seed=77))
            edge = min(1.0, (u - x0) / 1.2 + 0.12, (x1 - u) / 1.2 + 0.12)
            out *= 0.25 + 0.75 * edge
            if j in (0, len(U) - 1):
                out = -1.1
            xx = mid + (u - mid) * (1.12 - 0.22 * min(v, 1.0))
            if v >= 0.99:
                f = float(noise(np.array(u * 0.9), 3.0, seed=79))                          # the snow on top: a soft cushion with an uneven rim
                out = 0.30 if v < 1.02 else (-0.45 if v < 1.05 else -1.35 + 0.55 * f)
                y = t + (0.10 if v < 1.02 else (0.30 + 0.10 * f if v < 1.05 else -0.12))
            P[i, j] = (xx, y, z - out)
            q = 0.5 + 0.5 * float(noise(np.array(u * 1.7), v * 9.0, seed=8))
            crease = lerp(ICE_B[None], ICE_M, [0.32 + 0.40 * v])[0]
            light = lerp(lerp(ICE_M[None], ICE_T, [0.10 + 0.55 * v + 0.35 * (q - 0.5) + 0.20 * (ring - 0.5)]), WHITE, [0.25 * v * v + 0.30 * (q - 0.5) + 0.22 * ring * rib])[0]
            K[i, j] = lerp(crease[None], light[None], [min(1.0, 0.25 * (b > 0.02) + 0.85 * rib + 0.15 * b)])[0]
            if v > 0.97:
                K[i, j] = M.SNOW
    K, k = np.clip(K, 0, 1), len(V) - 3                                                 # front and top are two sheets: the back of the cushion looks the other way
    def slopes(Q, o):
        n = unit(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)))
        return n * np.where((n * np.asarray(o, float)).sum(2) < 0, -1, 1)[..., None]
    Na, Nb = slopes(P[:k + 1], (0, 0.2, -1)), slopes(P[k:], (0, 1, 0))
    Na[-1] = Nb[0] = unit(Na[-1] + Nb[0])                                              # (a round edge between them)
    L = [sheet(P[:k + 1], K[:k + 1], (0, 0.2, -1), N=Na), sheet(P[k:], K[k:], (0, 1, 0), N=Nb)]
    if fine:
        ic = []
        for v, o, per in ((0.97, 0.85, 2.0), (0.80, 1.35, 1.7), (0.43, 1.75, 1.5)):       # rows of icicles from the edge and from both steps, long ones in the middle of a row
            for u in np.arange(x0 + 0.45, x1 - 0.4, 1 / per):
                u = u + r2.uniform(-0.16, 0.16)
                h = (top(u) - y0) * v
                k = 0.45 + 0.55 * abs(math.sin(u * 1.9 + v * 7))
                ic.append((mid + (u - mid) * (1.12 - 0.22 * v), y0 + h + 0.05, z - o * (0.55 + 0.45 * throw) - r2.uniform(0, 0.22), r2.uniform(0.07, 0.17) * (0.6 + 0.6 * k), h * r2.uniform(0.16, 0.36) * k))
        L += [stone.tidy(q) for q in urock.icicles(r2, ic, (ICE_T, ICE_M), 5)]
    return L


def river1():
    rivers("river-1")


def river2():
    rivers("river-2")


def falls():
    rivers("ice-fall")


def rivers(only=None):
    """river-1, river-2 and the frozen falls, as gorges.make() makes them (only: one of them, a build may not take longer than 6 minutes)"""
    G.Straight, G.save, G.last = Spy, save, lambda out: None
    old = G.Gorge.floes, G.Gorge.rims, G.fall, G.Gorge.walls
    REC[0], stone.build = True, OLD_BUILD
    G.make(OUT)
    REC[0], stone.build = False, build
    G.Gorge.floes, G.Gorge.rims, G.fall = floes, rims, fall

    def blocks(g, *a, **k):                                                              # (one sees them from the edge down to the ice; heights are level here, the way falls)
        CFG["rock"]["under"] = lambda x, z: np.full(np.broadcast(np.asarray(x), np.asarray(z)).shape, g.fl)
        E = eyes(-70, 24, (0.3, 3.0, 9.0), (-6, 0, 6))
        E[:, 1] += [C.y(g.S.s + float(q)) - g.y0 for q in E[:, 2]]
        CFG["rock"]["eyes"] = E
        lip = [float(r(np.array([0.0]), np.array([q]))[0]) for r, q in ((g.near, g.z0 - 0.7), (g.far, g.z1 + 0.7))]
        log("    edges", [round(q, 2) for q in lip])
        CFG["rock"]["less"] = lambda P: np.where(np.abs(P[:, 0]) < 4.2, np.interp(np.where(P[:, 2] < 0, lip[0], lip[1]) - P[:, 1], (0.9, 2.0), (0.22, 1.0)), 1.0)   # (calm only at the edge he rides over, the bank below it is rock like the rest)
        CFG["more"] = lambda blocks_, ground, fine: behind(g, fine)
        B = old[3](g, *a, **k)
        for b in B:                                                                      # (the planes, cracks and chips take away up to half a metre: beside the way the steps of the slope keep their height)
            V = np.concatenate([p for _, p in stone.solid(b.planes)])
            if V[:, 2].mean() > g.z1 and np.abs(V[:, 0]).min() > 5.5 and not b.small:
                b.planes = [(n, d + (0.42 if n[1] > 0.55 else 0.38 * abs(n[0]))) for n, d in b.planes]
                b.D = np.array([d for _, d in b.planes])
        return B
    G.Gorge.walls = blocks
    zone = lambda x: 0 if abs(x) < 13 else (1 if abs(x) < 27 else 2) * (1 if x > 0 else -1)
    CFG.clear()
    CFG.update(key=lambda a, b, c: ("far" if c[2] > 0 else "near", zone(c[0])), share=lambda q: (1.0 if q[0] == "far" else 1.15) * (1.0, 0.42, 0.15)[abs(q[1])], vox=lambda q: (0.11, 0.14, 0.2)[abs(q[1])], face=lambda q: np.array((0, 0, -1.0 if q[0] == "far" else 1.0)), tris=(5900, 1700), snow=(1500, 440),
               rock=dict(rimh=(0.62, 0.05, 0.55), relief=0.24, least=-0.3, size=1.3, limit=16, thick=0.5, steps=0.0, ice=34, n_clefts=4, n_splinters=0, less=lambda P: np.where(np.abs(P[:, 0]) < 4.2, 0.22, 1.0), ice_ok=lambda P: np.abs(P[:, 0]) > 4.6))
    make_river, blank = G.river, []

    def river(id, seed, falls=(), n=22, extra=None):
        if only in (None, id):
            return make_river(id, seed, falls, n, extra)
        g = G.Gorge(id)
        old[3](g, seed, [(a - 0.5, b + 0.5) for a, b in falls])
        return g, blank
    G.river, G.save = river, lambda out, name, nodes: save(out, name, nodes) if only in (None, name) else None
    if only not in (None, "ice-fall"):
        G.fall = lambda *a, **k: old[2](np.random.RandomState(1), 0.0, 2.0, *a[3:])       # (not kept)
    G.make(OUT)
    G.river, G.save = make_river, save
    G.Gorge.floes, G.Gorge.rims, G.fall, G.Gorge.walls = old


# ------------------------------------------------------------------ the tunnel
AX, RI, RU, S0, CUTS, HOLES, HOLE_A = T.AX, T.RI, T.RU, T.S0, T.CUTS, T.HOLES, T.HOLE_A


def cave(s0, s1, a0, a1, seed, fine):
    """the wall of the cave as one skin: the same plates as today (scatter, seeds), each broken into three to six planes, thin cracks with ice behind them, chips at the corners; full depth only where an arch stands before it"""
    rs = np.random.RandomState(seed)
    box_ = (a0 * RU, a1 * RU, s0 - S0, s1 - S0)
    P0 = R0.scatter(rs, box_, 2.7)
    cells = []
    for Q in R0.snap(R0.voronoi(P0, box_)):                                              # (the same draws in the same order as tunnel.walls)
        if len(Q) < 3:
            continue
        m, c = len(Q), Q.mean(0)
        ac = c[0] / RU
        stony = noise(np.array(c[0] / 5.2), c[1] / 7.5, seed=31) > 0.34 and abs(ac) > 0.45
        rp, tilt = rs.uniform(0.27, 0.80), rs.uniform(-0.16, 0.16, 2)
        if rs.uniform() < 0.22:
            rp, tilt = rs.uniform(0.25, 0.4), rs.uniform(-0.30, 0.30, 2)
        if min(abs(c[1] + S0 - q) for q in CUTS) < 1.5:
            rp, tilt = max(rp, 0.78), tilt * 0.4
        rs.uniform(-0.06, 0.10, (m, 1))
        cells.append(dict(c=c, stony=bool(stony), rp=rp, tilt=tilt, tone=rs.uniform(0.80, 1.16)))
    r2 = np.random.RandomState(seed + 500)
    for q in cells:
        q["f"] = []
        for _ in range(r2.randint(4, 8)):                                                # broken planes that fall away to the rim of the plate
            a = r2.uniform(0, 6.28)
            p = q["c"] + np.array((math.cos(a), math.sin(a))) * r2.uniform(0.15, 0.95)
            g = np.array((math.cos(a), math.sin(a))) * r2.uniform(0.06, 0.34) + r2.uniform(-0.12, 0.12, 2)
            q["f"].append((p, g))
        for _ in range(r2.randint(1, 4)):                                                # chips
            a = r2.uniform(0, 6.28)
            q["f"].append((q["c"] + np.array((math.cos(a), math.sin(a))) * r2.uniform(0.95, 1.25), np.array((math.cos(a), math.sin(a))) * r2.uniform(0.6, 1.1)))
    CX = np.array([q["c"] for q in cells])
    S = P0                                                                              # (the plates are the cells of these points)
    own = np.array([((S - q["c"]) ** 2).sum(1).argmin() for q in cells])

    def field(U, Z):
        """radius of the ice, distance to the next crack, number of the plate"""
        q = np.stack([U, Z], -1)
        w = q + 0.10 * np.stack([noise(U / 0.7, Z / 0.7, seed=91), noise(U / 0.7, Z / 0.7, seed=92)], -1)      # cracks are not straight
        d = np.sqrt(((w[..., None, :] - S[own]) ** 2).sum(-1))
        k = np.argsort(d, -1)[..., :2]
        A, B = S[own][k[..., 0]], S[own][k[..., 1]]
        e = (((w - (A + B) / 2) * (A - B)).sum(-1)) / np.linalg.norm(A - B, axis=-1)
        rim = np.min(np.stack([U - box_[0], box_[1] - U, Z - box_[2], box_[3] - Z]), 0)
        r = np.empty(U.shape)
        for i, c in enumerate(cells):
            m = k[..., 0] == i
            if not m.any():
                continue
            v = q[m] - c["c"]
            base = np.maximum(RI + c["rp"] + v @ c["tilt"], RI + 0.24)
            f = base
            for p, g in c["f"]:
                f = np.maximum(f, base + (q[m] - p) @ g)
            r[m] = np.minimum(f, base + 0.34)
        big = 0.5 + 0.5 * noise(U / 3.1, Z / 3.1, seed=95)                                # most cracks are fine, some are real ones
        r = r + (0.10 + 0.34 * sst(0.62, 0.80, big)) * (1 - sst(0.02, 0.10 + 0.10 * sst(0.62, 0.80, big), e)) + 0.05 * (1 - sst(0.05, 0.30, e)) + 0.022 * noise(U / 0.42, Z / 0.42, seed=96)
        full = RI + 1.05
        r = np.maximum(r, r + (full - r) * (1 - sst(0.0, 0.28, rim)))
        return np.minimum(r, RI + 1.12), np.minimum(e, rim), k[..., 0]
    step = 0.115 if fine else 0.20
    U, Z = np.meshgrid(np.linspace(box_[0], box_[1], int((box_[1] - box_[0]) / step) + 2), np.linspace(box_[2], box_[3], int((box_[3] - box_[2]) / step) + 2), indexing="ij")
    r, e, k = field(U, Z)
    P = np.stack([np.sin(U / RU) * r, AX + np.cos(U / RU) * r, Z], -1).reshape(-1, 3).astype(np.float32)
    n, m = U.shape
    a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
    area = (box_[1] - box_[0]) * (box_[3] - box_[2])
    Q, I = urock.decimate(P, np.stack([a, a + m, a + m + 1, a + 1], 1), int(area * (10.8 if fine else 4.0)))
    I = np.asarray(I)
    f = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])
    c = Q[I].mean(1)
    if np.einsum("ij,ij->i", f, np.stack([-c[:, 0], AX - c[:, 1], 0 * c[:, 2]], 1)).sum() < 0:                    # (all or none: one by one the steep sides of the cracks turned round and looked like holes)
        I = I[:, ::-1]
    back = lambda P: field(np.arctan2(P[:, 0], P[:, 1] - AX) * RU, P[:, 2])
    V, N, cid, J = urock.corners(Q, I, back(c)[2], 24)
    r, e, _ = back(V)
    q = np.array([(c["stony"], c["tone"]) for c in cells])[cid]
    st, tone = q[:, 0] > 0.5, q[:, 1]
    A = sst(-0.02, 0.30, e)
    K = np.where(st[:, None], T.rock(V, 3), T.ice(V, 3)) * tone[:, None]
    vein = np.abs(noise(V[:, 0] / 1.1 + 0.5 * V[:, 1], V[:, 1] / 0.8, V[:, 2] / 1.1, seed=97))
    day = T.daylight(V[:, 2])
    K = lerp(K, ICE_T, np.where(st, 0, (0.10 + 0.30 * day) * (1 - sst(0.02, 0.12, vein))))      # white veins
    edge = sst(0.05, 0.14, e) * (1 - sst(0.14, 0.42, e))
    K = lerp(K, np.where(st[:, None], M.ROCK_L, ICE_T), edge * (0.32 + 0.12 * day) * (0.5 + 0.5 * noise(V[:, 0] / 1.3, V[:, 1] / 1.3, V[:, 2] / 1.3, seed=98)))     # worn thin edges
    K = K * (0.42 + 0.58 * A)[:, None] * (0.86 + 0.28 * np.clip(0.5 - 0.5 * N[:, 1], 0, 1))[:, None]
    mesh = stone.tidy([V, N, np.clip(K, 0, 1), J])
    L = [(float((s0 + s1) / 2), mesh)]
    if fine:
        ic = []
        for _ in range(int((s1 - s0) * 3.2)):                                             # small icicles in the cracks of the roof
            u, z = r2.uniform(-0.85, 0.85) * RU, r2.uniform(box_[2] + 0.2, box_[3] - 0.2)
            if not box_[0] + 0.2 < u < box_[1] - 0.2:
                continue
            for _ in range(6):                                                           # (walk to the next crack)
                _, e0, _ = field(np.array([u]), np.array([z]))
                g = np.array([field(np.array([u + 0.05]), np.array([z]))[1][0] - e0[0], field(np.array([u]), np.array([z + 0.05]))[1][0] - e0[0]]) / 0.05
                u, z = u - g[0] * e0[0] * 0.7, z - g[1] * e0[0] * 0.7
            r_, e_, _ = field(np.array([u]), np.array([z]))
            if e_[0] > 0.12 or not box_[0] < u < box_[1] or not box_[2] < z < box_[3]:
                continue
            for w in range(r2.randint(1, 4)):
                x, y = math.sin(u / RU) * (r_[0] - 0.05) + r2.uniform(-0.2, 0.2) * (w > 0), AX + math.cos(u / RU) * (r_[0] - 0.05)
                h = min(r2.uniform(0.15, 0.85) * (1 if w == 0 else 0.6), y - 5.1)
                if h > 0.12:
                    ic.append((x, y, z + r2.uniform(-0.2, 0.2) * (w > 0), 0.025 + 0.055 * h, h))
        L += [(float((s0 + s1) / 2), stone.tidy(q)) for q in urock.icicles(r2, ic, (ICE_T, ICE_M), 5)]
    return L


LASTR = []


def hang(L):
    """the icicles of tunnel.py on the stone as it is now: each one starts 0.1 m inside the stone over it (or right beside), its tip stays where it was; where there is no stone, there is no icicle"""
    if not LASTR:
        return L
    out, g = [], LASTR[-1].g
    for x, y, z, r, h in L:
        for dz in (0, 0.12, -0.12, 0.24, -0.24, 0.36, -0.36, 0.5, -0.5, 0.65, 0.8, 1.0, 1.2):
            Y = np.arange(y - 0.5, y + 1.6, 0.03)
            v = g.at(np.stack([np.full(len(Y), x), Y, np.full(len(Y), z + dz)], 1)) < 0
            i = np.nonzero(v[1:] & ~v[:-1])[0]
            if v[0] or not len(i):
                continue
            top = Y[i[0] + 1] + 0.16
            a = np.arange(6) * math.pi / 3                                                   # the whole root in the stone, not half of it in the air before it
            if (g.at(np.stack([x + 1.1 * r * np.cos(a), np.full(6, top), z + dz + 1.1 * r * np.sin(a)], 1)) > -0.02).any():
                continue
            out.append((x, top, z + dz, r * 0.9, min(max(0.3, top - (y - h)), 2.3)))
            break
    log("    icicles", len(out), "of", len(L))
    return out


def lenses():
    """where the lens can be round the tunnel and in it"""
    E = eyes(-110, 60, (0.3, 2.0, 3.5, 6.0), (-4, -2, 0, 2, 4), 5.0)
    return E[(np.hypot(E[:, 0], E[:, 1] - AX) < RI) | (E[:, 2] < -34) | (E[:, 2] > 36)]


def arch(blocks, ground, seed, fine, paint, mat, keep):
    """a frame of ice wedges: each block with tilted planes, chips and round worn edges"""
    if mat != "M_ToyShiny":
        CFG["own"] = None
        LASTR.clear()
        CFG["rock"]["keep_R"] = LASTR if fine else None
        r = build(blocks, ground, 0.8, seed, 0.45, fine=fine)
        CFG["own"] = arch
        return r
    rs, cells = np.random.RandomState(seed * 7 + 3), []
    open_ = bool(np.any(keep(np.array([(0.0, AX + 6.4, 0.0), (0.0, AX + 6.0, 0.0), (0.2, AX + 6.4, 0.0)]))))
    for i, b in enumerate(blocks):
        V = np.concatenate([p for _, p in stone.solid(b.planes)])
        pl = list(zip(b.N, b.D))
        more = []
        for n, d in pl:
            more += urock.facets(rs, V, n, d, 0.75, 1.0)
        for _ in range(4):
            q = urock.chip(rs, V, 0.75)
            more += [q] if q else []
        c0 = V.mean(0) - (0, AX, 0)
        o = unit(c0 * (1, 1, 0))
        if not (open_ and V[:, 1].max() > AX + 2.6):                # it ends behind the skin of the cave with a broken face of its own (cut in the volume the edge was a saw)
            for a in (-0.35, 0.0, 0.35):
                q = unit(o + a * np.array((-o[1], o[0], 0)) + rs.uniform(-0.12, 0.12, 3) * (1, 1, 1))
                more.append((q, q @ np.array((0, AX, 0)) + q @ np.array((0, 0, V[:, 2].mean())) + (RI + rs.uniform(1.35, 1.75)) * (q @ o)))
        c = urock.Cell(pl + more, 0.07, b.tone, 0, 0)
        c.no = i
        if not c.ok(0.05):
            c = urock.Cell(pl, 0.07, b.tone, 0, 0)
            c.ok(0.0)
        cells.append(c)
    lo, hi = np.min([c.box[0] for c in cells], 0), np.max([c.box[1] for c in cells], 0)
    lo[1] = max(lo[1], -0.7)
    vox = 0.075
    R = urock.Rock(cells, lo - 4 * vox, hi + 4 * vox, vox, (), seed=seed, size=0.9)
    LASTR[:] = [R]
    P, I = urock.light_step(R.g, 620 if fine else 200, lambda P: P[:, 1] < -0.45, lenses(), 1.5, 0.05)
    fn = unit(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]))
    V, N, cid, J = urock.corners(P, I, np.maximum(R.cell(P[I].mean(1) - fn * vox * 0.7), 0), 24)
    A = urock.near_dark(V, N, R.g.at, ((0.15, 0.35), (0.45, 0.35), (1.0, 0.2)))
    K = np.empty((len(V), 3))
    for c in np.unique(cid):
        m = cid == c
        Q = np.concatenate([p for _, p in stone.solid(list(zip(blocks[max(c, 0)].N, blocks[max(c, 0)].D)))])
        P1 = np.concatenate([V[m], np.repeat(Q.mean(0)[None], 4 * m.sum() + 1, 0)])          # (paint() finds the block by the middle of the points it gets)
        N1 = np.concatenate([N[m], np.zeros((len(P1) - m.sum(), 3))])
        A1 = np.concatenate([A[m], np.ones(len(P1) - m.sum())])
        a, b = paint(P1, N1, None, A1, False)[:m.sum()], paint(P1, N1, None, A1, True)[:m.sum()]
        e = 0.11
        conv = np.clip((R.g.at(V[m] - N[m] * e) + e) / e * 2.4, 0, 1) * (0.35 + 0.65 * np.clip(0.5 + 0.5 * noise(V[m, 0] / 0.9, V[m, 1] / 0.9, V[m, 2] / 0.9, seed=seed), 0, 1))
        K[m] = lerp(a, b, conv)
    return [("M_ToyShiny", stone.tidy([V, N, np.clip(K, 0, 1), J]))]


def hill(fine):
    """as tunnel.hill: the snow over the ice, blown into soft waves, thick rolled edges round the three holes, layers in their walls"""
    if REC[0]:
        return OLD_HILL(fine)
    rs = np.random.RandomState(9)
    cut = sorted([float(c) + (0.35 if i in HOLES else -0.35 if i - 1 in HOLES else 0) for i, c in enumerate(CUTS)][1:-1])
    zs = [505.4] + cut + [566.6]
    k = 2.4 if fine else 3.2
    zs = np.array(sorted(set(round(float(q), 3) for a, b in zip(zs[:-1], zs[1:]) for q in np.linspace(a, b, max(2, int(round((b - a) / k)) + 1)))))
    a = np.radians([-104, -95, -86, -77, -68, -60, -54, -50, -47, -40, -30, -20, -10, 0, 10, 20, 30, 40, 47, 50, 54, 60, 68, 77, 86, 95, 104]) if fine else np.radians([-104, -84, -64, -47, -24, 0, 24, 47, 64, 84, 104])
    Z, A = np.meshgrid(zs, a, indexing="ij")
    near = np.full(Z.shape, 9.0)
    for h in HOLES:                                                                      # metres to the rim of the next hole
        dz = np.maximum(np.maximum(CUTS[h] + 0.35 - Z, Z - CUTS[h + 1] + 0.35), 0)
        da = np.maximum(np.abs(A) - HOLE_A, 0) * 7.0
        near = np.minimum(near, np.hypot(dz, da))
    r = 7.0 + 0.45 * noise(Z / 5.0, A * 2.0, seed=4) + 0.10 * noise(Z / 1.6, A * 5.0, seed=14) + 0.20 * np.exp(-((near - 0.7) / 0.5) ** 2) - 0.10 * (near < 0.05)
    r[[0, -1]] -= 0.12
    P = np.stack([np.sin(A) * r, AX + np.cos(A) * r, Z - S0], -1)
    K = lerp(np.broadcast_to(M.SNOW, (r.size, 3)), hexl("#B9CBF2"), 0.5 * (near < 0.05).ravel() + 0.12 * (0.5 + 0.5 * noise(Z / 2.2, A * 4, seed=15)).ravel()).reshape(*r.shape, 3)
    full = sheet(P, K, lambda P: P - np.stack([0 * r, 0 * r + AX, P[..., 2]], -1))
    c = full[0][full[3]].mean(1)
    ang = np.arctan2(c[:, 0], c[:, 1] - AX)
    inh = np.zeros(len(c), bool)
    for h in HOLES:
        inh |= (c[:, 2] > CUTS[h] + 0.3 - S0) & (c[:, 2] < CUTS[h + 1] - 0.3 - S0) & (np.abs(ang) < HOLE_A)
    full[3] = full[3][~inh]
    out = [stone.tidy(full)]
    BLUE = hexl("#7FA6E6")
    rows = 7 if fine else 3
    for i, sg in ((0, -1), (len(zs) - 1, 1)):                                            # both ends: a thick cut of snow over the gate
        t = np.linspace(0, 1, rows)
        E = np.empty((len(a), rows, 3))
        for j, q in enumerate(a):
            rr = r[i, j] + (5.2 - r[i, j]) * t
            dz = np.interp(t, (0, 0.10, 0.22, 0.5, 1), (0, 0.10, 0.06, -0.35, -0.9)) + 0.07 * noise(q * 6, t * 6, seed=16) * (t > 0) * (t < 1)
            E[j] = np.stack([np.sin(q) * rr, AX + np.cos(q) * rr, P[i, j, 2] + sg * dz], -1)
        lay = 0.5 + 0.5 * np.sin(t * 21)
        out.append(sheet(E, np.broadcast_to(lerp(np.repeat(M.SNOW[None], rows, 0), BLUE, np.clip(0.95 * t + 0.10 * lay, 0, 1))[None], E.shape).copy(), (0, 0, sg)))
    for h in HOLES:
        z0, z1 = CUTS[h] - S0, CUTS[h + 1] - S0
        for sg in (-1, 1):
            nz = 15 if fine else 5
            z = np.linspace(z0 - 0.1, z1 + 0.1, nz)
            t = np.linspace(0, 1, rows + 1)
            Q = np.empty((nz, rows + 1, 3))
            for i, q in enumerate(z):
                rr = np.interp(t, (0, 0.5, 0.9, 1), (4.75, 5.9, 6.85, 7.05))
                da = np.interp(t, (0, 0.5, 0.88, 1), (0.10, 0.06, -0.012, 0.0)) + 0.016 * noise(q / 0.7, t * 7, seed=17 + h) * (t < 0.95)
                Q[i] = np.stack([np.sin(sg * (HOLE_A + da)) * rr, AX + np.cos(HOLE_A + da) * rr, np.full(len(t), q)], -1)
            lay = 0.5 + 0.5 * np.sin(t * 24 + 1)
            out.append(sheet(Q, np.broadcast_to(lerp(np.repeat(M.SNOW[None], rows + 1, 0), BLUE, np.clip(0.9 * (1 - t) + 0.10 * lay, 0, 1))[None], Q.shape).copy(), (-sg, 0.5, 0)))
            if fine:
                r2 = np.random.RandomState(40 + h * 3 + sg)
                L = []
                for q in np.arange(z0 + 0.4, z1 - 0.2, 0.62):
                    x, y = math.sin(sg * (HOLE_A + 0.05)) * 5.2, AX + math.cos(HOLE_A + 0.05) * 5.2
                    ln = min(r2.uniform(0.2, 0.75), y - 5.05)
                    if ln > 0.12:
                        L.append((x, y, q + r2.uniform(-0.1, 0.1), 0.03 + 0.05 * ln, ln))
                out += [stone.tidy(q) for q in urock.icicles(r2, L, sides=5)]
    if fine:                                                                             # a low bank of snow along both walls
        z = np.arange(506.4, 565.7, 0.9) - S0
        for sg in (-1, 1):
            prof = ((4.02, -0.10), (4.14, 0.03), (4.32, 0.16), (4.62, 0.30), (5.15, 0.42))
            B = np.empty((len(z), len(prof), 3))
            for j, (x, y) in enumerate(prof):
                w = (0.45 + 0.75 * (0.5 + 0.5 * noise(z / 1.9, sg * 3.0, seed=18)))
                B[:, j] = np.stack([sg * (x + 0.05 * noise(z / 0.9, j * 1.0, seed=19)), y * (w if y > 0 else 1) + 0 * z, z], -1)
            t = np.linspace(0, 1, len(prof))
            c = lerp(np.repeat(M.SNOW[None], len(prof), 0), hexl("#8FB0EA"), 0.25 + 0.45 * t)
            out.append(sheet(B, np.broadcast_to(c[None], B.shape).copy(), (0, 1.0, 0)))
    return out


OLD_HILL, OLD_BARS, OLD_ICICLES, OLD_WALLS = T.hill, T.bars, T.icicles, T.walls


def ring(P, r0, r1, n, col, z0, z1):
    """a collar round a bar that runs along z"""
    return R0.tube([(P[0], P[1], z0), (P[0], P[1], z0 + 0.012), (P[0], P[1], z1 - 0.012), (P[0], P[1], z1)], [r0, r1, r1, r0], col, n, caps=False)


def bars(fine=True):
    """three steel bars: really round, with sleeves where the pieces meet, round ends, plates with bolts at the feet"""
    if REC[0]:
        return OLD_BARS(fine)
    if not fine:
        return OLD_BARS(True)                                                          # (today's near ones are the middle step)
    R, out = C.jump("q6")["rail"], []
    y = lambda s: R["y0"] + (R["y1"] - R["y0"]) * (s - R["s0"]) / (R["s1"] - R["s0"]) - C.y(s)
    r, STEEL, DARK, CORAL = R["r"], T.STEEL, T.DARK, T.CORAL
    box = R0.box
    for name, d, col in (("Rail_L", -2.3, STEEL), ("Rail_M", 0.0, CORAL), ("Rail_R", 2.3, STEEL)):
        end = R["s1"] - (0.5 if name == "Rail_R" else 0)
        s = [R["s0"], *np.arange(R["s0"] + 2, end - 0.5, 2), end]
        P = [(-d, y(q) - r, q - S0) for q in s]
        a, b = np.array(P[0]), np.array(P[-1])
        head = [a + (0, -0.62, -0.75), a + (0, -0.40, -0.60), a + (0, -0.20, -0.42), a + (0, -0.07, -0.22), a + (0, -0.015, -0.08)]
        tail = [b + (0, -0.012, 0.08), b + (0, -0.06, 0.22), b + (0, -0.18, 0.42), b + (0, -0.38, 0.60), b + (0, -0.60, 0.75)]
        L = [R0.tube(head + P[:1] + P[1:-1:2] + P[-1:] + tail, r, col, 13, end=DARK)]
        for q in s[2:-1:2]:                                                               # sleeves: 2 cm lower than the bar, so they stand out below and stay inside it on top, where the board slides (never in one plane with it)
            p = (-d, y(q) - r - 0.020, q - S0)
            L.append(ring(p, r * 0.98, r + 0.014, 13, lerp(np.asarray(col)[None], DARK, [0.45])[0], q - S0 - 0.09, q - S0 + 0.09))
        for q in np.arange(R["s0"] + 0.9, R["s1"], 4.0):
            h, z = y(q) - 2 * r, q - S0
            L += [box((-d, (h - 0.5) / 2, z), (0.045, h + 0.5, 0.17), DARK, drop=((1, -1),)), box((-d, (h - 0.5) / 2, z - 0.085), (0.12, h + 0.5, 0.022), DARK, drop=((1, -1),)), box((-d, (h - 0.5) / 2, z + 0.085), (0.12, h + 0.5, 0.022), DARK, drop=((1, -1),))]      # an I-beam
            L += [box((-d, h - 0.03, z), (0.26, 0.05, 0.34), DARK), box((-d, h - 0.075, z), (0.20, 0.04, 0.26), STEEL)]
            L += [R0.tube([(-d, h - 0.10, z + 0.09), (-d, -0.25, z + 0.62)], 0.040, DARK, 8, caps=False), box((-d, 0.03, z + 0.12), (0.46, 0.06, 0.78), STEEL, drop=((1, -1),))]
            for x in (-0.17, 0.17):
                for w in (-0.20, 0.44):
                    L.append(R0.tube([(-d + x, 0.055, z + w), (-d + x, 0.095, z + w)], 0.032, DARK, 5))
        out.append((name, M.join(L)))
    return out


def tunnel():
    T.Straight, T.save = Spy, save
    REC[0], stone.build = True, OLD_BUILD
    T.make(OUT)
    REC[0], stone.build = False, build
    T.walls, T.hill, T.bars = cave, hill, bars
    T.icicles = lambda L, sides=4: [stone.tidy(q) for q in urock.icicles(np.random.RandomState(len(L)), hang(L), (ICE_T, ICE_M), 6)] if L else []
    CFG.clear()
    lim = RI + 0.16
    CFG.update(own=arch, key=lambda a, b, c: 0, share=lambda q: 1.0, vox=lambda q: 0.13, face=lambda q: np.array((0, 0, -1.0)), tris=(4400, 1300), snow=(1200, 380),
               rock=dict(eyes=lenses(), faces=True, rimh=(0.62, 0.05, 0.55), relief=0.24, size=1.35, limit=16, thick=0.7, steps=0.12, ice=0, n_clefts=0, n_splinters=7, splinter_ok=lambda p: abs(p[0]) > 5.8, ice_ok=lambda P: np.abs(P[:, 0]) > 5.2, free=lambda P: P))
    T.make(OUT)
    T.walls, T.hill, T.bars, T.icicles = OLD_WALLS, OLD_HILL, OLD_BARS, OLD_ICICLES


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for job in JOBS:
        t = time.time()
        if job.startswith("walls"):
            walls(int(job[5:]) - 1)
        else:
            globals()[job]()
        log(job, "done in %.0f s" % (time.time() - t))
