"""The mountain of parts 1 for ULTRA: today's own scripts (../hp3-mountain/pieces.py) run again with the same blocks, places and seeds, only their rock goes through urock.py.
    blender -b --factory-startup -P upieces.py -- <folder of COURSE.json + hp3_course.py> <out folder> [crags towers cliff ...]
writes <out>/<piece>-u.glb with the node names of today."""
import math
import os
import re
import sys
import time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "hp3-mountain")]
import numpy as np  # noqa: E402
import pieces as P0  # noqa: E402   (reads the same command line)
import stone  # noqa: E402
import urock  # noqa: E402
from mt_lib import write_glb  # noqa: E402

OUT, JOBS = P0.OUT, P0.JOBS
OLD = stone.build
CFG = {}                                                                                # what urock.rock() gets for the piece that is made now


def build(blocks, ground=None, bury=0.8, seed=1, warm=0.5, light=1.0, fine=True, ao_k=1.0, solids=(), bed=2.2, keep=None, snow_h=0.5, paint=None, mat="M_ToyStone"):
    c = dict(CFG)
    snow = c.pop("snow", (1100, 300))
    g = ground or (lambda x, z: np.full(np.broadcast(np.asarray(x), np.asarray(z)).shape, min(float(b.cut()[0][1][:, 1].min()) for b in blocks) + 1.0))
    bury = c.pop("bury", min(bury, 1.2))
    t = time.time()
    tris = c.pop("tris", (4500, 1100))
    r = urock.rock(blocks, g, seed, tris[0 if fine else 1], snow[0 if fine else 1], paint_fn=paint, bury=bury, warm=warm, light=light, solids=solids, keep=keep, mat=mat, fine=fine, **c)
    P0.log("   rock", "near" if fine else "far", "%.1f s" % (time.time() - t))
    return r


OLD_NODES, REC = {}, [False]


def save(name, nodes):
    """X = Ultra near, X_LOD1 = Ultra from the middle distance, X_LOD2 = today's light one"""
    if REC[0]:
        OLD_NODES[name] = {n["name"]: n for n in nodes}
        return None
    for n in [n for n in nodes if n["name"].endswith("_LOD1")]:
        o = OLD_NODES.get(name, {}).get(n["name"])
        if o:
            nodes = nodes + [{**o, "name": n["name"][:-1] + "2"}]
    nodes = nodes + (DRIFTS if name == "crags" else [])
    used = [m for m in P0.MATS if any(m == a for n in P0.walk(nodes) for a, _ in n.get("mesh") or [])]
    return write_glb(os.path.join(OUT, name + "-u.glb"), nodes, {m: P0.MATS[m] for m in used})


def today(job):
    """today's piece, for its light step"""
    REC[0], stone.build = True, OLD
    getattr(P0, job)()
    REC[0], stone.build = False, build


def field(place, step=0.5, reach=26):
    """the snow at one place of a crag, in the crag's own numbers -> (axis, ground, metres beside the ridden snow)"""
    ax, C = np.arange(-reach, reach + step, step), P0.C
    Q, E = np.full((len(ax), len(ax)), 1e9, np.float32), np.full((len(ax), len(ax)), 1e9, np.float32)
    n, s, d, turn, k = place
    p, h = C.pos(s, d), C.heading(s) + (math.pi if d > 0 else 0) + turn * math.pi / 180
    y0, c, q = C.ground(s, d), math.cos(h), math.sin(h)
    for a in np.arange(s - reach * k * 1.3, s + reach * k * 1.3, step * k * 0.9):
        half = C.half_all(a)
        for b in np.arange(d - reach * k * 1.3, d + reach * k * 1.3, step * k * 0.9):
            w = C.pos(a, b)
            x, z = (w[0] - p[0]) / k, (w[-1] - p[-1]) / k
            i, j = int(round((x * c - z * q + reach) / step)), int(round((x * q + z * c + reach) / step))
            if 0 <= i < len(ax) and 0 <= j < len(ax):
                Q[i, j] = min(Q[i, j], (C.ground(a, b) - y0) / k)
                E[i, j] = min(E[i, j], abs(b) - half)
    for A in (Q, E):
        for _ in range(3):                                                              # (places between two samples)
            e = np.pad(A, 1, mode="edge")
            m = np.min([e[1 + a:e.shape[0] - 1 + a, 1 + b:e.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
            A[A > 1e8] = m[A > 1e8]
    return ax, Q, E


def lookup(ax, G):
    step, reach = ax[1] - ax[0], -ax[0]

    def g(x, z):
        x, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(z, np.float32))
        a, b = np.clip((x + reach) / step, 0, len(ax) - 1.001), np.clip((z + reach) / step, 0, len(ax) - 1.001)
        i, j = a.astype(int), b.astype(int)
        u, v = a - i, b - j
        return (G[i, j] * (1 - v) + G[i, j + 1] * v) * (1 - u) + (G[i + 1, j] * (1 - v) + G[i + 1, j + 1] * v) * u
    return g


DRIFTS = []


def drifts(name, F, blocks, high, wide, tris):
    """one heap of snow for every place where this crag stands: drift_<number in CRAGS>"""
    solid = lambda P: np.min([b.at(P) for b in blocks], 0)
    for (no, k), (ax, Q, E) in F.items():
        g, e = lookup(ax, Q), lookup(ax, E)
        m = urock.drift(solid, g, (-16, 16, -18, 20), high / k ** 0.3, wide, 90 + no, tris, ok=lambda X, Z: urock.sst(0.2, 1.8, e(X, Z)))
        if m is not None:
            DRIFTS.append(dict(name="drift_%d" % no, mesh=[("M_ToySnow", m)]))
            P0.log("  drift", no, "triangles", len(m[3]), "beside the run", round(float(e(m[0][:, 0], m[0][:, 2]).min()), 1))


def places(name, numbers=False):
    js = open(os.path.join(HERE, "..", "..", "sports", "snow", "hp3mountain.js"), encoding="utf8").read()
    L = [eval("[" + m + "]") for m in re.findall(r"\[('[a-d]', [^\]]+)\]", js[js.index("export const CRAGS"):js.index("// what whips past him")])]
    L = [(i, q) for i, q in enumerate(L) if q[0] == name and q[1] < 300]
    return L if numbers else [q for _, q in L]


def eyes(name):
    """every place where the lens may be while this crag is in the picture (all places where it stands), in its own numbers"""
    E, C = [], P0.C
    for n, s, d, turn, k in places(name):
        p, h = C.pos(s, d), C.heading(s) + (math.pi if d > 0 else 0) + turn * math.pi / 180
        y0, c, q = C.ground(s, d), math.cos(h), math.sin(h)
        for a in np.arange(max(0, s - 90), s + 34, 4.0):
            for b in (-9, -4, 0, 4, 9):
                for up in (0.3, 4, 12):
                    w = C.pos(a, b)
                    x, z = w[0] - p[0], w[-1] - p[-1]
                    E.append(((x * c - z * q) / k, (C.y(a) + up - y0) / k, (x * q + z * c) / k))
    return np.array(E)


def crags():
    today("crags")
    # (b, c and d also stand in the field as loose rocks, turned any way: only crag_a may lose the faces that no lens of the run sees)
    B = {"crag_a": dict(size=2.0, ice=16, tris=(5600, 1050), snow=(1300, 330), eyes=eyes("a"), n_clefts=5, n_splinters=9, face=np.array((-1.0, 0, 0)), least=-0.4, relief=0.36, limit=16), "crag_b": dict(size=2.0, ice=16, tris=(5200, 1050), snow=(1300, 320), n_clefts=5, n_splinters=9, face=np.array((-1.0, 0, 0)), least=-0.4, relief=0.36, limit=16),
         "crag_c": dict(size=1.25, ice=10, vox=0.09, thick=0.7, tris=(3200, 850), snow=(850, 220), n_clefts=2, n_splinters=7, relief=0.20, limit=16), "crag_d": dict(size=0.95, ice=7, vox=0.075, thick=0.6, tris=(2900, 850), snow=(800, 200), n_clefts=2, n_splinters=6, relief=0.15, limit=16)}
    names, seen = iter([n for n in B for _ in (0, 1)]), {}

    def one(blocks, ground=None, *a, **k):
        n = next(names)
        CFG.clear()
        CFG.update(dict(vox=0.12, thick=1.0, bury=60))
        CFG.update(B[n])
        new = n not in seen
        if new:
            F[n] = {(no, p[4]): field(p) for no, p in places(n[-1], True)}
            ax = np.arange(-26, 26.5, 0.5)
            seen[n] = lookup(ax, np.min([f[1] for f in F[n].values()], 0))
            P0.log(n, "lowest snow under it", round(float(min(seen[n](np.array([x * 1.0]), np.array([z * 1.0]))[0] for x in range(-6, 7, 2) for z in range(-8, 9, 2))), 1))
        CFG["under"] = seen[n]
        if new:
            size = CFG["size"]
            drifts(n, F[n], blocks, 1.25 if size > 1.5 else 0.8, 2.6 if size > 1.5 else 1.7, 420 if size > 1.5 else 260)
        return build(blocks, ground, *a, **k)
    F = {}
    stone.build = one
    P0.crags()
    stone.build = build


def slabs():
    import uslabs
    uslabs.slabs(save)


def cornice():
    import usnow
    REC[0] = True
    f = lambda name, nodes: save(name, nodes) if REC[0] else None
    P0.save = f
    P0.cornice()
    REC[0], P0.save, P0.cornice = False, save, lambda: None
    usnow.cornice(save)


def close():
    """the rock teeth and snow blades right beside him: X, X_LOD1 = Ultra light, X_LOD2 = today's"""
    import usnow
    today("close")
    old, nodes = OLD_NODES["close"], []
    for name, seed, L in (("tooth_a", 3, ((0, 0, 0.62, 1.30, "point", (0.55, 1.35), 0.10), (0.42, 0.75, 0.40, 0.62, "step", (0.8, 1.2), 0.05))),
                          ("tooth_b", 8, ((0, 0, 0.80, 0.80, "step", (0.75, 1.25), 0.06), (-0.30, -0.78, 0.42, 0.44, "point", (0.8, 1.1), 0.0), (0.25, 0.95, 0.36, 0.36, "step", (1.0, 1.0), 0.0))),
                          ("tooth_c", 14, ((0, 0, 0.56, 1.75, "point", (0.60, 1.20), -0.16), (0.10, -0.72, 0.46, 0.95, "point", (0.7, 1.2), -0.08)))):
        rs = np.random.RandomState(seed)
        B = [stone.wedge(rs, x, z, r, -2.2, h, top, 5, slope=(7, 17), lean=(0.05, ln), flat=fl, turn=math.pi / 2 + rs.uniform(-0.2, 0.2), snow=0.8 if top == "step" else 0.0, edge=0.07, light=1.0) for x, z, r, h, top, fl, ln in L]
        for e, fine in (("", True), ("_LOD1", False)):
            m = urock.rock(B, lambda x, z: np.zeros(np.broadcast(np.asarray(x), np.asarray(z)).shape), seed, 620 if fine else 190, 200 if fine else 70, vox=0.036, size=0.56, bury=0.25, thick=0.20, warm=0.25, fine=fine, n_clefts=1, n_splinters=5, reach=((0.3, 0.30), (0.9, 0.35)), crumbs=0.12, log=P0.log, limit=30, deep=0.10, wear=0.05)
            nodes.append(dict(name=name + e, mesh=P0.more(m, "M_ToySnow", [usnow.skirt(seed, fine)])))
    nodes += usnow.fins()
    nodes += [{**n, "name": k + "_LOD2"} for k, n in old.items()]
    save("close", nodes)


def at_set(id):
    """a place of the course in the numbers of this set"""
    p = P0.Place(P0.C, id)
    return p, lambda s, d, up: p.loc(s, d, P0.C.y(s) + up)


def eyes_set(id, s0, s1, side=(-9, -4, 0, 4, 9), high=(0.3, 3.5, 10)):
    f = at_set(id)[1]
    return np.array([f(s, d, h) for s in np.arange(s0, s1, 4.0) for d in side for h in high])


def cliff():
    today("cliff")
    CFG.update(dict(relief=0.36, limit=16, size=1.7, vox=0.12, thick=0.62, bury=0.9, tris=(9500, 2200), snow=(2600, 620), ice=34, n_clefts=6, n_splinters=16, eyes=eyes_set("cliff-1", 40, 190), face=np.array((0, 0, 1.0)), less=lambda P: np.where(np.abs(P[:, 0]) < 3.6, 0.30, 1.0), ice_ok=lambda P: np.abs(P[:, 0]) < 13, splinter_ok=lambda p: abs(p[0]) > 8.5))
    P0.cones = lambda *a: []
    P0.cliff()


def towers():
    today("towers")
    lim = P0.C.jump("q2")["over"]["gap"] + 0.62                                         # the free gap between the two: also for snow, icicles and splinters

    def free(P):
        P = P.copy()
        sd = np.sign(np.median(P[:, 0]))
        P[:, 0] = sd * np.maximum(P[:, 0] * sd, lim)
        return P
    CFG.update(dict(free=free, ice_ok=lambda P: np.abs(P[:, 0]) > lim + 0.4, splinter_ok=lambda p: abs(p[0]) > lim + 1.2, relief=0.32, limit=16, size=1.6, vox=0.12, thick=0.7, tris=(5200, 1200), snow=(1000, 260), ice=16, n_clefts=3, n_splinters=9, eyes=eyes_set("towers", 110, 260, high=(0.3, 4, 9, 16))))
    P0.towers()


def ice_paint(y0, y1, seed=3):
    """old ice: light and milky above, deep blue below, every block of another winter; thin worn edges glow, white veins run through it"""
    old = P0_ICE(y0, y1, seed)

    def f(R, P, N, cid, A):
        hue = np.array([(1.0, 1.0, 1.0) if getattr(c, "hue", None) is None else c.hue for c in R.cells] + [(1.0, 1.0, 1.0)])[cid]
        tone = np.array([c.tint for c in R.cells] + [1.0])[cid]
        c = old(P, N, None, 0.35 + 0.65 * A, False) * hue * tone[:, None]
        t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)
        e = 0.17
        conv = np.clip((R.g.at(P - N * e) + e) / e * 2.6, 0, 1)
        vein = np.abs(urock.noise(P[:, 0] / 1.3 + 0.4 * P[:, 1], P[:, 1] / 0.9, P[:, 2] / 1.3, seed + 8))
        c = urock.lerp(c, P0.ICE_T, conv * (0.35 + 0.55 * t))
        c = urock.lerp(c, P0.ICE_T, 0.55 * (1 - urock.sst(0.02, 0.10, vein)) * (0.3 + 0.7 * t))
        c = urock.lerp(c, urock.M.SNOW, 0.35 * urock.sst(0.72, 0.97, N[:, 1]))
        return c * (0.90 + 0.22 * np.clip(N @ stone.SKY * 0.5 + 0.5, 0, 1))[:, None]
    return f


P0_ICE, P0_SHEET = P0.ice_paint, P0.sheet


def soft_sheet(P, Col, out, close=False):
    """a sheet with twice as many points each way, on soft lines through the old ones"""
    import usnow
    n, m = P.shape[:2]
    up = lambda A, k: usnow.curve(A, k, 0.40)
    Q = up(P, 2 * n - 1).transpose(1, 0, 2)
    Q = (np.concatenate([up(np.concatenate([Q[-2:-1], Q, Q[1:2]]), 2 * (m + 2) - 1)[2:-2]]) if close else up(Q, 2 * m - 1)).transpose(1, 0, 2)
    K = np.clip(up(up(Col, 2 * n - 1).transpose(1, 0, 2), 2 * m - 1).transpose(1, 0, 2), 0, 1)
    return P0_SHEET(Q, K, (lambda P: P - P[:, :-1].mean(1, keepdims=True)) if callable(out) else out, close)


def crevasse():
    today("crevasse")
    CFG.update(dict(size=1.5, vox=0.15, thick=0.75, tris=(9500, 2600), snow=(3200, 800), ice=30, n_clefts=7, eyes=eyes_set("crevasse", 90, 215, high=(0.3, 4, 12)), steps=0.12, wear=0.06, chips=1.4, limit=24, less=None))
    P0.ice_paint, P0.sheet = ice_paint, soft_sheet
    P0.crevasse()
    P0.ice_paint, P0.sheet = P0_ICE, P0_SHEET


stone.build, P0.save = build, save
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for job in JOBS:
        CFG.clear()
        globals()[job]()
        P0.log(job, "done")
