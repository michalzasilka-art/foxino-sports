"""The glacier of the fjord: a front of ice 22 to 28 m high along the right shore (s 238 to 326), the tower that breaks off (Calf_1..3) and the fresh scar behind it.
   blender -b --factory-startup -P ice.py -- <out.glb>
Every column is a convex body, split where ice breaks, its edges planed off and shaded round; snow lies on top, icicles hang from it, the foot is melted hollow by the water."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import fj_lib as L  # noqa: E402
from fj_lib import Body, Mesh, hexl, mix, ramp, rot, sst, unit  # noqa: E402

ICE, SNOW, SHINE = "M_ToyShiny", "M_ToySnow", "M_ToyShiny"
BODY = [(-.10, hexl("#1c8fc4")), (.02, hexl("#2fa9dc")), (.22, hexl("#63c3ee")), (.50, hexl("#96d8f6")), (.78, hexl("#c4ecfb")), (1.0, hexl("#eefaff"))]
FRESH = [(-.10, hexl("#0fa3c8")), (.05, hexl("#22bfdc")), (.35, hexl("#4fd6ec")), (.70, hexl("#8be8f6")), (1.0, hexl("#d8fafd"))]
VEIN = hexl("#1f9fe0")
DEEP, NOTCH, WHITE = hexl("#1b58b8"), hexl("#19b4c9"), hexl("#f8fcff")
SNOWC, SNOWLOW = hexl("#eef5ff"), hexl("#cfe2f8")
TOP = 26.0


# ------------------------------------------------------------------ one block, coloured
def slabs(P, N, veins):
    """a face cut along the veins (bands n.x in [d - w, d + w]) -> [(points, normals, is it blue?)]; all faces of a block are cut alike, so the edges fit"""
    parts = [(P, N, False)]
    for n, d, w in veins:
        out = []
        for p, q, b in parts:
            for sg, lim in ((1, d - w), (-1, -(d + w))):
                a, c = clip(p, q, sg * n, lim)                      # a = outside the band on this side, c = the rest
                if a is not None:
                    out.append((a[0], a[1], b))
                if c is None:
                    p = None
                    break
                p, q = c
            if p is not None:
                out.append((p, q, True))
        parts = out
    return parts


def clip(P, N, n, d):
    """-> (part with n.x <= d, part with n.x >= d), None for an empty one"""
    h = P @ n - d
    if (h <= 1e-6).all():
        return (P, N), None
    if (h >= -1e-6).all():
        return None, (P, N)
    A, B = [], []
    for i in range(len(P)):
        k = (i + 1) % len(P)
        if h[i] <= 1e-6:
            A.append((P[i], N[i]))
        if h[i] >= -1e-6:
            B.append((P[i], N[i]))
        if h[i] * h[k] < 0 and abs(h[i]) > 1e-6 and abs(h[k]) > 1e-6:
            u = h[i] / (h[i] - h[k])
            x = (P[i] + (P[k] - P[i]) * u, unit(N[i] + (N[k] - N[i]) * u))
            A.append(x), B.append(x)
    return tuple((np.array([p for p, _ in X]), np.array([q for _, q in X])) if len(X) > 2 else None for X in (A, B))


def lay(M, body, w, rng, tone=0.0, table=BODY, mat=ICE, y0=0.0, plain=False, skip=None, R=None, t=(0, 0, 0), veins=(), white=.5):
    """body (its own axes) -> mesh; colour by height, every face a little different, edges nearly white, veins of old blue ice"""
    bias = tone + rng.uniform(-.09, .09)
    faces = body.plain() if plain else body.soft(w, skip=skip or (lambda n1, n2, t1, t2: n1[2] < -.5 or n2[2] < -.5 or n1[1] < -.8 or n2[1] < -.8))
    R = np.eye(3) if R is None else R
    kind = {}
    for P, N, n, tag, edge, blue in [(p, q, n, g, e, b) for P0, N0, n, g, e in faces for p, q, b in slabs(P0, N0, veins)]:
        k = tuple(np.round(n, 2))
        if k not in kind:
            kind[k] = rng.uniform(-.09, .09)
        C = []
        for p, q in zip(P, N):
            h = (y0 + p[1]) / TOP
            c = ramp(table, h + bias + (0 if edge else kind[k]) - (.16 if tag == "c" and not edge else 0) + .10 * n[1])
            if blue:
                c = mix(c, VEIN, .30 if edge else .62)
            elif edge:
                c = mix(c, WHITE, white)
            if q[1] > .55 and tag == "t":
                c = mix(c, SNOWC, .9)
            C.append(c)
        M.poly(P @ R.T + np.asarray(t), N @ R.T, C, mat)


def outline(P, n, k=1):
    """the edge of a top face, made rounder"""
    P = np.asarray(P)
    for _ in range(k):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [a * .74 + b * .26, a * .26 + b * .74]
        P = np.array(Q)
    return P


def pillow(M, P, n, th, out, rng, drops=0, R=None, t=(0, 0, 0), lod=0, front=(0, 0, 1)):
    """a cushion of snow on the top face P (normal n): hangs over the edge all round, underside closed; icicles under its front"""
    R = np.eye(3) if R is None else R
    t = np.asarray(t, float)
    c = P.mean(axis=0)
    if lod:
        th, out = th * .8, out * .6
    Q = outline(P, n, 1 if lod == 0 else 0)
    if len(Q) > 12:
        Q = Q[::2]
    away = Q - c
    away -= np.outer(away @ n, n)
    dist = np.linalg.norm(away, axis=1, keepdims=True)
    away = away / np.maximum(dist, 1e-6)
    wob = np.array([rng.uniform(.75, 1.3) for _ in Q])[:, None]
    ring = lambda o, h: Q + away * np.maximum(o, -.8 * dist) + UPW(n) * h
    if lod == 0:
        rows = [ring(-.35, -.06), ring(out * .9 * wob, -.10 - .10 * wob), ring(out * 1.12 * wob, th * .38), ring(out * .35, th * .86), ring(-.45 * dist, th * 1.12 * np.ones_like(wob))]
        cols = [SNOWLOW, SNOWLOW, mix(SNOWLOW, SNOWC, .5), SNOWC, SNOWC]
    else:
        rows = [ring(-.2, -.05), ring(out, th * .1), ring(-.25 * dist, th)]
        cols = [SNOWLOW, SNOWC, SNOWC]
    X = np.array(rows)
    S = Mesh()
    S.grid(X, [[k] * len(Q) for k in cols], SNOW, close=True)
    top = X[-1]
    mid = top.mean(axis=0) + UPW(n) * th * .06
    for i in range(len(top)):
        S.poly([top[i], top[(i + 1) % len(top)], mid], np.tile(n, (3, 1)), SNOWC, SNOW)
    v = sum(np.cross(p[1] - p[0], p[2] - p[0]) @ (p.mean(axis=0) - (c + n * th * .4)) for p, _, _, _ in S.T)
    if v < 0:
        S.T = [(p[::-1], -q[::-1] if i < len(S.T) - len(top) else q[::-1], k[::-1], m) for i, (p, q, k, m) in enumerate(S.T)]
    M.add(S, t, R)
    if drops and lod == 0:
        f = [i for i in range(len(Q)) if away[i] @ np.asarray(front, float) > .25]
        for _ in range(drops):
            i = f[rng.integers(len(f))] if f else 0
            a = Q[i] + away[i] * out * .55 + (Q[(i + 1) % len(Q)] - Q[i]) * rng.uniform(0, .9)
            icicle(M, a + np.array((0, -.08, 0)), rng.uniform(.10, .20), rng.uniform(.6, 2.0), R, t)


UPW = lambda n: unit(np.asarray(n) * .5 + L.UP * .5)


def icicle(M, a, r, h, R, t):
    ring = [a + np.array((math.cos(k) * r, 0, math.sin(k) * r)) for k in (0.4, 0.4 + 2.094, 0.4 + 4.189)]
    tip = a + np.array((0, -h, 0))
    for i in range(3):
        p, q = ring[i], ring[(i + 1) % 3]
        P = np.array([p, tip, q])
        n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
        if n @ (P.mean(axis=0) - a - np.array((0, -h / 3, 0))) < 0:
            P, n = P[::-1], -n
        out = [unit((x - a) * (1, 0, 1) + n * .02) if np.linalg.norm((x - a) * (1, 0, 1)) > 1e-3 else n for x in P]
        M.poly(P @ R.T + t, np.array(out) @ R.T, [mix(hexl("#bfeafb"), WHITE, .55) if x[1] > tip[1] + .1 else hexl("#7fd2f2") for x in P], ICE)


# ------------------------------------------------------------------ a column of the front
def column(M, s, w, h, front, seed, lod, depth=10.0, bottom=-1.3, yaw=0.0, row=0, drops=5, kind=0):
    """at s metres, w wide, h high, its face `front` metres out from the shore line (< 0 = behind it)"""
    r = np.random.default_rng(seed)
    R, t, _ = L.frame(s, -L.shoreR(s), yaw)
    B = Body.box((-w / 2, bottom, -depth), (w / 2, h + 3, front))
    for sg in (-1, 1):                                              # the corners at the front are broken off
        a, c = r.uniform(.55, 1.05), r.uniform(.12, .30) * w
        n = np.array((sg * math.sin(a), r.uniform(-.05, .05), math.cos(a)))
        B = B.cut(n, unit(n) @ np.array((sg * (w / 2 - c), 0, front)))
    n = np.array((r.uniform(-.10, .10), r.uniform(-.03, .10), 1))   # the face leans a little
    B = B.cut(n, unit(n) @ np.array((0, h * .45, front - .02)))
    sg = 1 if r.random() < .5 else -1
    if kind == 0:                                                   # a table that falls towards the water: its snow is seen from below
        top = np.array((sg * r.uniform(.12, .40), 1, r.uniform(.12, .40)))
        B = B.cut(top, unit(top) @ np.array((0, h, front - depth * .22)), "t")
        ridge = np.array((-top[0] * r.uniform(.8, 1.6), 1, r.uniform(-.1, .3)))
        B = B.cut(ridge, unit(ridge) @ np.array((sg * w * .16, h + .2, front - depth * .25)), "t")
    elif kind == 1:                                                 # a blade: one side snow, the other a clean break
        B = B.cut((sg * 1.0, .62, .15), unit((sg * 1.0, .62, .15)) @ np.array((sg * w * .06, h, front - 1.4)), "s")
        B = B.cut((-sg * .62, 1, .34), unit((-sg * .62, 1, .34)) @ np.array((sg * w * .06, h, front - 1.4)), "t")
        B = B.cut((sg * .25, .5, 1), unit((sg * .25, .5, 1)) @ np.array((0, h - 1.2, front - 1.0)), "s")
    else:                                                           # a needle, leaning a little
        tip = np.array((sg * w * .12, h, front - 2.2))
        for q, g in (((1.0, .50, .25), "s"), ((-1.0, .44, .30), "s"), ((sg * .2, .42, 1.0), "s"), ((-sg * .55, 1, .1), "t")):
            B = B.cut(q, unit(q) @ (tip + np.array((np.sign(q[0]) * .35 if abs(q[0]) > .9 else 0, 0, .25 if q[2] > .9 else 0))), g)
    # melted hollow at the water: the lowest metre stands back
    base = B.cut(L.UP, 1.05, "b")
    B = B.cut(-L.UP, -(.86 if bottom < 0 else bottom), "b")
    if bottom < 0:
        q = Body([(np.stack([P[:, 0] * .94, P[:, 1], np.where(P[:, 2] > -2, P[:, 2] - .55, P[:, 2])], axis=1), n, g) for P, n, g in base.F])
        for P, N, n, tag, _ in q.plain():
            if n[1] < .5 and n[2] > -.5:
                M.poly(P @ R.T + t, N @ R.T, [mix(NOTCH, hexl("#1787c2"), sst(.2, 1.1, p[1])) for p in P], ICE)
    # where it is cracked
    parts = [B]
    if lod == 1 and row == 0 and h > 12:
        n = unit(((1 if r.random() < .5 else -1) * r.uniform(.16, .5), 1, .1))
        parts = [q for q in B.split(n, n @ np.array((0, h * r.uniform(.40, .62), front)), .10) if len(q.F) > 3]
    if lod == 0:
        cuts = [h * r.uniform(.24, .46), h * r.uniform(.60, .74)] if row == 0 and h > 18 and r.random() < .75 else [h * r.uniform(.36, .60)]
        for y in cuts:
            n = unit(((1 if r.random() < .5 else -1) * r.uniform(.16, .62), 1, r.uniform(-.12, .30)))
            nxt = []
            for q in parts:
                nxt += q.split(n, n @ np.array((0, y, front)))
            parts = [q for q in nxt if len(q.F) > 3]
        nxt = []
        for q in parts:
            X = q.pts()
            if row == 0 and w > 6.2 and np.ptp(X[:, 1]) > 4 and r.random() < .55:
                n = unit((1, r.uniform(-.34, .34), r.uniform(-.5, .5)))
                nxt += q.split(n, n @ np.array((r.uniform(-.2, .2) * w, X[:, 1].mean(), front)))
            else:
                nxt.append(q)
        parts = [q for q in nxt if len(q.F) > 3]
    hi = max(q.pts()[:, 1].max() for q in parts)
    veins = []
    if row == 0 and lod == 0:                                       # one or two bands of old, dense ice, the same slant all through the column
        n = unit(((1 if r.random() < .5 else -1) * r.uniform(.35, .9), 1, r.uniform(-.2, .3)))
        for y in ([.34, .70] if r.random() < .5 else [r.uniform(.35, .65)]):
            veins.append((n, n @ np.array((0, h * (y + r.uniform(-.06, .06)), front)), r.uniform(.14, .42)))
    for i, q in enumerate(parts):
        X = q.pts()
        c = X.mean(axis=0)
        if lod == 0 and i:
            q = q.move((r.uniform(-.10, .10), 0, r.uniform(-.50, .28))).about(c, rot(L.UP, r.uniform(-.05, .05)))
        size = min(np.ptp(X[:, 0]), np.ptp(X[:, 1]))
        lay(M, q, min(.24, .030 * size + .07) if lod == 0 else .26, r, plain=lod > 0 and row > 0, R=R, t=t, veins=veins, skip=None if lod == 0 else lambda n1, n2, t1, t2: min(n1[2], n2[2]) < -.05 or "b" in t1 + t2 or "t" in t1 + t2)
        for P, n, g in q.F:                                         # snow where it can lie
            if g == "t" and n[1] > .6 and L.area(P) > 2.5:
                pillow(M, P, n, r.uniform(.7, 1.05), .34, r, drops if row == 0 else 0, R, t, lod)
            elif lod == 0 and row == 0 and g == "c" and n[1] > .8 and P[:, 1].max() < hi - 4 and L.area(P) > 3:   # a ledge: only its outer rim
                pass


def rubble(M, s, out, size, seed, lod, sink=.25):
    """broken pieces at the foot"""
    r = np.random.default_rng(seed)
    R, t, _ = L.frame(s, -L.shoreR(s) + out, r.uniform(-.6, .6))
    a, b, c = size * r.uniform(.8, 1.2), size * r.uniform(.7, 1.25), size * r.uniform(.7, 1.0)
    B = Body.box((-a / 2, -b / 2, -c / 2), (a / 2, b / 2, c / 2))
    for _ in range(6):
        n = unit(r.normal(size=3))
        B = B.cut(n, (abs(n[0]) * a + abs(n[1]) * b + abs(n[2]) * c) / 2 * r.uniform(.52, .74), "s")
    Q = rot((1, 0, 0), r.uniform(-.5, .5)) @ rot((0, 0, 1), r.uniform(-.6, .6))
    B = B.move((0, b * (.5 - sink), 0), Q)
    B = Body([(P, n, "t" if n[1] > .72 else g) for P, n, g in B.F]).cut(-L.UP, .5, "b")
    lay(M, B, .07 * size, r, tone=.36, plain=lod > 0, R=R, t=t, skip=lambda n1, n2, t1, t2: n1[1] < -.8 or n2[1] < -.8)


# (s, width, height, how far out, turn) of the front, and of the peaks behind it
FRONT = [(239.6, 5.4, 9.5, -1.2, .12, 2), (244.4, 6.4, 16.5, -.7, .05, 1), (250.4, 7.6, 24.5, .4, -.04, 0), (256.8, 6.4, 20.0, -1.3, .06, 1), (263.0, 7.8, 27.5, .7, .03, 0), (270.0, 7.8, 22.6, 1.6, -.03, 1),
         (285.9, 8.2, 24.6, 1.4, .04, 1), (292.6, 6.6, 19.6, -1.0, -.05, 0), (299.0, 7.8, 27.0, .6, .02, 2), (305.8, 7.2, 20.6, -.8, .06, 0), (312.0, 6.6, 24.6, .3, -.06, 1), (317.7, 6.2, 15.4, -.5, .04, 0), (322.6, 5.4, 8.6, -1.2, .10, 2)]
BACK = [(246.8, 7.5, 24.6, -5.0), (259.6, 8.0, 28.6, -5.4), (267.5, 7.0, 26.6, -6.0), (273.6, 6.5, 27.8, -8.2), (280.6, 8.0, 26.4, -8.6), (289.6, 7.5, 28.4, -5.2), (302.8, 7.5, 28.0, -5.4), (309.4, 7.0, 25.6, -5.0)]
STONES = [(241.6, 1.2, 1.7), (246.9, 1.9, 2.6), (248.9, 3.3, 1.2), (253.7, 1.6, 2.1), (259.8, 1.8, 3.0), (261.6, 3.6, 1.3), (267.0, 2.6, 1.6), (272.9, 3.2, 1.5), (283.6, 3.4, 1.7), (289.4, 2.0, 2.8), (290.9, 3.8, 1.1), (296.0, 1.5, 2.2), (303.0, 1.7, 2.7), (304.9, 3.4, 1.2), (309.2, 1.3, 2.0),
          (314.6, 1.8, 2.4), (319.8, 1.1, 1.8)]
PIECES = [("Ice_1", 236, 260), ("Ice_2", 260, 294), ("Ice_3", 294, 330)]


def front(a, b, lod):
    M = Mesh()
    for i, (s, w, h, f, y, k) in enumerate(FRONT):
        if a <= s < b:
            column(M, s, w, h, f, 100 + i * 7, lod, yaw=y, kind=k)
    for i, (s, w, h, f) in enumerate(BACK):
        if a <= s < b:
            column(M, s, w, h, f, 300 + i * 7, lod, depth=8, bottom=9, row=1, drops=0, kind=(2, 1, 0)[i % 3])
    for i, (s, o, z) in enumerate(STONES):
        if a <= s < b and (lod == 0 or z > 2):
            rubble(M, s, o, z, 500 + i, lod)
    return M


# ------------------------------------------------------------------ the tower that breaks off, and the wound
def calf(lod=0):
    """-> three meshes in the tower's own axes (z = over the water), each from its foot up; all sides closed"""
    r = np.random.default_rng(41)
    B = Body.box((-4.1, -1.3, -3.1), (4.1, 28, 3.1))
    for n, p in [((-.72, .05, .70), (-2.6, 0, 3.0)), ((.80, .04, .60), (3.0, 0, 2.6)), ((.06, .055, 1), (0, 4, 3.0)), ((-1, .035, -.06), (-4.0, 6, 0)), ((1, .05, .05), (4.0, 6, 0)), ((-.6, .03, -.8), (-3.3, 0, -2.6)), ((.6, .06, -.8), (3.2, 0, -2.7)),
                 ((.10, .06, -1), (0, 5, -3.0))]:
        B = B.cut(n, unit(n) @ np.array(p, float))
    B = B.cut((.34, 1, .30), unit((.34, 1, .30)) @ np.array((0, 24.6, 0.)), "t").cut((-.55, 1, .10), unit((-.55, 1, .10)) @ np.array((-1.0, 24.9, 0)), "t")
    n1, n2 = unit((.20, 1, .16)), unit((-.24, 1, .10))
    low, rest = B.split(n1, n1 @ np.array((0, 8.6, 0)))
    mid, top = rest.split(n2, n2 @ np.array((0, 17.0, 0)))
    out = []
    for i, (q, foot) in enumerate(((low, 0.0), (mid, 8.6), (top, 17.0))):
        M = Mesh()
        ps = [q]
        if lod == 0:
            n = unit([(1, .12, .45), (1, -.2, -.35), (1, .25, .2)][i])
            c = q.pts().mean(axis=0)
            ps = list(q.split(n, n @ (c + np.array(([-.9, .8, .3][i], 0, 0))), .05))
            if i == 1:
                m = unit((-.3, 1, .35))
                ps = [ps[0]] + list(ps[1].split(m, m @ ps[1].pts().mean(axis=0), .05))
        for k, b in enumerate(ps):
            if k:
                b = b.move((0, 0, [-.18, .16, -.14][i] * k))
            b = b.move((0, -foot, 0))
            lay(M, b, .24, r, y0=foot, tone=.06, skip=lambda n1, n2, t1, t2: lod > 0 and min(n1[2], n2[2]) < -.05)
            for P, n, g in b.F:
                if g == "t" and n[1] > .6 and L.area(P) > 1.5:
                    pillow(M, P, n, .85, .34, r, 6, None, (0, 0, 0), lod)
        out.append((M, foot))
    return out


def scar(lod=0):
    """the wound behind the tower, in the axes of its place (d -27.5): a shell of fresh blue ice, hollow like a bite, with both sides and a heap of splinters at the foot"""
    r = np.random.default_rng(77)
    M = Mesh()
    nx, ny, W, H = (8, 7, 7.0, 22.4) if lod == 0 else (4, 4, 7.0, 22.4)
    xs, ys = np.linspace(-W, W, nx), np.linspace(-1.2, H, ny)
    P, C = [], []
    for j, y in enumerate(ys):
        a, b = [], []
        for i, x in enumerate(xs):
            u, v = x / W, (y - 9) / 14
            inn = 0 < i < nx - 1
            z = 4.0 * abs(u) ** 2.4 * (.35 if j == ny - 1 else 1) - .9 * math.cos(v * 2.6) + (r.uniform(-.75, .75) if inn else 0)
            a.append((x + (r.uniform(-.5, .5) if inn else 0), y + (r.uniform(-1.1, 1.1) if 0 < j < ny - 1 else .9 * u * (j > 0)), z))
            b.append(ramp(FRESH, y / 25 + r.uniform(-.10, .10) + .12 * abs(u)))
        P.append(a), C.append(b)
    M.grid(P, C, ICE, flat=True)
    if sum((n[0] @ np.array((0, 0, 1))) for _, n, _, _ in M.T) < 0:
        M.T = [(p[::-1], -n[::-1], c[::-1], m) for p, n, c, m in M.T]
    # one colour for each facet, its edges a breath lighter: reads as broken glass, not as cloth
    M.T = [(p, n, np.tile(c.mean(axis=0) * r.uniform(.90, 1.10), (3, 1)), m) for p, n, c, m in M.T]
    roof = np.array(P[-1] + [(W, H + .9, -3.4), (-W, H - .9, -3.4)])   # its top: snow, so the shell has no thin edge
    n = unit((-.9 / W, 1, 0))
    if np.cross(roof[-1] - roof[0], roof[nx - 1] - roof[0]) @ n > 0:
        roof = roof[::-1]
    pillow(M, roof, n, 1.0, .40, r, 9, None, (0, 0, 0), lod)
    for x, y, z, k in [(-3.0, .4, 2.6, 2.2), (-.9, .2, 2.2, 1.6), (1.4, .3, 2.0, 2.5), (3.3, .3, 2.9, 1.8), (.3, .1, 3.7, 1.1)]:
        B = Body.box((-k / 2, -k / 2, -k / 2), (k / 2, k / 2, k / 2))
        for _ in range(4):
            n = unit(r.normal(size=3))
            B = B.cut(n, k * .5 * r.uniform(.95, 1.25))
        B = B.move((x, y, z), rot(unit(r.normal(size=3)), r.uniform(.2, .8))).cut(-L.UP, .6, "b")
        lay(M, B, .10, r, tone=.30, table=FRESH, plain=lod > 0, skip=lambda n1, n2, t1, t2: n1[1] < -.8 or n2[1] < -.8)
    return M


# ------------------------------------------------------------------ together
def shade(M, bvh, reach, k=.80, lift=.05):
    D = L.dark(M, bvh, reach, lift=lift)
    M.T = [(P, N, np.array([mix(c, DEEP if m == ICE else hexl("#8fb2ea"), k * d ** 1.15) for c, d in zip(C, e)]), m) for (P, N, C, m), e in zip(M.T, D)]


def quat(t):
    return (0, math.sin(t / 2), 0, math.cos(t / 2))


def main(path):
    eyes = [np.array((*L.at(s, d)[:1], y, L.at(s, d)[1])) for s in list(range(156, 336, 10)) + [60, 110, 350, 372, 400, 431] for d in (-9, 0, 9) for y in (1.2, 5.0)]
    G, tri = L.GLB(), {}
    RC, TC, tc = L.frame(278, -20.5)
    RS, TS, ts = L.frame(278, -27.5)
    for lod in (0, 1):
        suf = "_LOD1" if lod else ""
        ice = {n: front(a, b, lod) for n, a, b in PIECES}
        sc = Mesh().add(scar(lod), TS, RS)
        ca = calf(lod)
        tower = [Mesh().add(m, TC + np.array((0, f, 0)), RC) for m, f in ca]
        still = list(ice.values()) + [sc]
        bare = L.tree(still)                                       # (without the tower: what one sees when it's gone)
        for n, M in list(ice.items()) + [("Scar", sc)]:
            was = L.sizes(M)
            lost = L.seen_from(M, bare, eyes)
            lost += L.drop_crumbs(M, 9 if lod == 0 else 5, was)
            tri[n + suf] = (M.count(), lost)
        full = L.tree(list(ice.values()) + [sc])
        for M in still:
            shade(M, full, 3.6)
        allt = L.tree(tower)
        for (m, f), M in zip(ca, tower):
            shade(M, allt, 3.0)
        for n, a, b in PIECES:
            s = (max(a, 240) + min(b, 322)) / 2
            o = np.array((L.at(s, -L.shoreR(s))[0], 0, L.at(s, -L.shoreR(s))[1]))
            M = ice[n]
            M.T = [(P - o, N, C, m) for P, N, C, m in M.T]
            G.add(n + suf, M, t=o, extras=dict(s=[a, b]))
        M = Mesh()
        M.T = [((P - TS) @ RS, N @ RS, C, m) for P, N, C, m in sc.T]
        G.add("Scar" + suf, M, t=TS, q=quat(ts))
        for i, ((m, f), w) in enumerate(zip(ca, tower)):
            M = Mesh()
            o = TC + np.array((0, f, 0))
            M.T = [((P - o) @ RC, N @ RC, C, q) for P, N, C, q in w.T]
            G.add("Calf_%d%s" % (i + 1, suf), M, t=o, q=quat(tc))
            tri["Calf_%d%s" % (i + 1, suf)] = (M.count(), 0)
    G.save(path)
    print("ICE", {k: v[0] for k, v in tri.items()}, "near", sum(v[0] for k, v in tri.items() if "LOD" not in k), "light", sum(v[0] for k, v in tri.items() if "LOD" in k), "hidden taken away", {k: v[1] for k, v in tri.items() if v[1]})


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
