"""The game pieces of the mountain, against Coder 4's COURSE.json.
    blender -b --factory-startup -P pieces.py -- <folder of COURSE.json + hp3_course.py> <out folder> [cornice slabs cliff towers crags crevasse river1 river2 icefall gorge tunnel far]
writes <out>/<piece>.glb (plain, see pack.cjs for the packed ones). The helicopter is in heli.py."""
import math
import os
import sys
import time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from vol import Grid, noise, sst, smax, smin, hexl  # noqa: E402
import mt_lib as M  # noqa: E402
import stone  # noqa: E402
from stone import wedge, spire, Block  # noqa: E402
from mt_lib import Place, write_glb, lerp  # noqa: E402

COURSE, OUT, *JOBS = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, COURSE)
from hp3_course import Course  # noqa: E402
C = Course(os.path.join(COURSE, "COURSE.json"))
T0 = time.time()
MATS = {"M_ToyStone": {}, "M_ToySnow": {}, "M_ToyPearl": {}, "M_ToyShiny": {}, "M_ToyMetal": {}}


def log(*a):
    print("[%5.1f]" % (time.time() - T0), *a, flush=True)


def save(name, nodes):
    used = [m for m in MATS if any(m == a for n in walk(nodes) for a, _ in n.get("mesh") or [])]
    return write_glb(os.path.join(OUT, name + ".glb"), nodes, {m: MATS[m] for m in used})


def walk(nodes):
    for n in nodes:
        yield n
        yield from walk(n.get("children", []))


def more(parts, mat, extra):
    """add meshes to the part with this material"""
    old = [m for a, m in parts if a == mat]
    return [(a, m) for a, m in parts if a != mat] + [(mat, M.join(old + list(extra)))]


def points(parts):
    return np.concatenate([m[0] for _, m in parts])


# ------------------------------------------------------------------ the two rock towers he flies between
def towers():
    p, O = Place(C, "towers"), C.jump("q2")["over"]
    gap, top = O["gap"], O["top"]
    ground = p.patch(200, 230, -20, 20)
    nodes = []
    for name, sd, seed in (("Tower_L", 1, 21), ("Tower_R", -1, 35)):                 # sd = 1: on his left (+x)
        rs = np.random.RandomState(seed)
        L = -0.075 * sd                                                              # they lean towards each other
        B = [*spire(rs, sd * 8.3, 0.0, 3.0, -4, top + 1.0, 3, (L, 0.01), shrink=0.80, light=1.0),
             *spire(rs, sd * 9.4, -3.0, 2.5, -4, top * 0.70, 2, (L, 0.03), shrink=0.8, first=0.55),
             *spire(rs, sd * 8.7, 3.2, 2.3, -5, top * 0.58, 2, (L, -0.03), shrink=0.8, first=0.6),
             wedge(rs, sd * 11.6, 0.8, 2.6, -4, top * 0.44, "step", snow=1.2),
             wedge(rs, sd * 7.4, -4.6, 1.5, -4, top * 0.22, "step", snow=1.2, small=True)]
        lim = gap + 0.45                                                             # the free gap: nothing nearer to the middle than this
        for b in B:
            b.planes.append((np.array((-sd, 0.03, 0.0)) / math.hypot(1, 0.03), -(lim + 0.25 * rs.uniform())))
            b.__init__(b.planes, b.edge, b.snow, b.tone, b.light, b.small)
        near = [stone.build(B, ground, seed=seed), stone.build([b for b in B if not b.small], ground, seed=seed, fine=False)]
        log(name, "nearest to the middle", [round(float((sd * points(m)[:, 0]).min()), 2) for m in near], "top", round(float(points(near[0])[:, 1].max()), 1))
        nodes += [dict(name=name + e, mesh=m) for e, m in zip(("", "_LOD1"), near)]
    save("towers", nodes)


# ------------------------------------------------------------------ sheets: a grid of points with soft normals (snow, ice, the tunnel)
def sheet(P, Col, out, close=False):
    """P, Col: arrays (n, m, 3); out: which way the outside looks (vector or function of the points) -> mesh"""
    n, m = P.shape[:2]
    du, dv = np.empty_like(P), np.empty_like(P)
    du[1:-1], du[0], du[-1] = P[2:] - P[:-2], P[1] - P[0], P[-1] - P[-2]
    dv[:, 1:-1], dv[:, 0], dv[:, -1] = P[:, 2:] - P[:, :-2], P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
    if close:
        dv[:, 0] = dv[:, -1] = P[:, 1] - P[:, -2]
    N = np.cross(du, dv)
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    o = out(P) if callable(out) else np.asarray(out, float)
    flip = (N * o).sum() < 0
    N = -N if flip else N
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    I = np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
    q = np.linalg.norm(P.reshape(-1, 3)[I[:, [1, 2, 0]]] - P.reshape(-1, 3)[I], axis=2).min(1) > 1e-4
    I = I[q]
    return [P.reshape(-1, 3).astype(np.float32), N.reshape(-1, 3).astype(np.float32), Col.reshape(-1, 3).astype(np.float32), I[:, ::-1] if flip else I]


def cones(L, sides=4, col=(M.ICE_L, M.ICE)):
    """icicles: (x, y, z, radius, length)"""
    out = []
    for x, y, z, r, h in L:
        a = np.arange(sides) / sides * 2 * math.pi + x * 7
        d = np.stack([np.cos(a), np.zeros(sides), np.sin(a)], 1)
        P = np.concatenate([np.array((x, y, z)) + d * r, np.array([[x, y - h, z]])])
        N = np.concatenate([d + (0, -0.15, 0), [[0, -1.0, 0]]])
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        I = np.array([(i, sides, (i + 1) % sides) for i in range(sides)])
        f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        out.append([P, N, np.concatenate([np.repeat(col[0][None], sides, 0), col[1][None]]), I[:, ::-1] if (f * d).sum() < 0 else I])
    return out


# ------------------------------------------------------------------ the cornice: a lip of wind-packed snow that hangs over the face
def cornice():
    p = Place(C, "cornice")
    up, down = p.patch(8, 13.98, -16, 16, 0.5, 0.5), p.patch(14.5, 20, -16, 16, 0.5, 0.5)
    nodes = []
    for e, nd, rows in (("", 34, None), ("_LOD1", 13, (0, 2, 3, 4, 7, 10))):
        d = np.linspace(-13.4, 13.4, nd + 1)
        x = -d
        lip = 1.15 + 0.55 * noise(x / 3.7, 1.3, seed=3) + 0.28 * noise(x / 1.3, 4.1, seed=4)       # how far it hangs over
        lip = lip * (1 - 0.72 * np.exp(-((x + 6.2) / 1.3) ** 2)) * (1 - 0.6 * np.exp(-((x - 9.0) / 0.9) ** 2)) * (1 - sst(9.5, 13.4, np.abs(x))) + 0.42    # two places where a piece has already gone
        top, bot = up(x, np.full_like(x, -0.1)), down(x, np.full_like(x, 0.7))
        H = top - bot
        thick = 0.42 + 0.18 * noise(x / 2.4, 9.0, seed=6)
        #        z of the profile, height (0 = top, 1 = foot), shade
        prof = [(-1.4, -0.07 / 3.2, 0.0), (0.05, -0.065 / 3.2, 0.0), ("lip", -0.8, 0.0), ("lip", 0.05, 0.1), ("lip", 0.6, 0.35), ("lip", 1.0, 0.9), (0.95, "u", 1.0), (0.62, 0.40, 0.75), (0.66, 0.58, 0.55), (0.78, 0.80, 0.35), (1.5, 1.06, 0.1)]
        P, Cc = np.empty((len(prof), nd + 1, 3)), np.empty((len(prof), nd + 1, 3))
        for i, (z, h, k) in enumerate(prof):
            z = {2: 0.55 * lip, 3: 0.93 * lip + 0.02, 4: lip + 0.05, 5: 0.80 * lip}[i] if z == "lip" else np.full_like(x, z)
            y = top - (0.07, 0.004)[i] if i < 2 else top - 0.10 - 0.06 * lip if i == 2 else top - 0.16 - 0.10 * lip if i == 3 else top - 0.12 * lip - thick * 0.62 if i == 4 else top - 0.12 * lip - thick * 1.05 if i == 5 else top - thick - 0.42 if i == 6 else top - H * h
            if i >= 6:
                z = z + 0.16 * noise(x / 1.6, i * 3.3, seed=8) * (i < 10)
            if i == 10:
                y = down(x, z) - 0.25
            if i == 9:
                y = down(x, z) + 0.35
            P[i] = np.stack([x, y, z], 1)
            Cc[i] = lerp(np.broadcast_to(M.SNOW, (len(x), 3)), hexl("#8FA6DC"), np.full(len(x), k) * (0.9 + 0.2 * noise(x / 2, i, seed=9)))
        if rows:
            P, Cc = P[list(rows)], Cc[list(rows)]
        m = [sheet(P, Cc, (0, 0.6, 1.0))]
        V, N, I, k = M.normals(m[0][0], m[0][3], 70)
        m = [[V, N, m[0][2][k], I]]
        if not rows:                                                                  # layers of the winter in its broken wall, and icicles under the lip
            rs = np.random.RandomState(4)
            L = [(x0 + rs.uniform(-0.1, 0.1), float(np.interp(x0, x[::-1], P[5, ::-1, 1])) + 0.10, float(np.interp(x0, x[::-1], P[5, ::-1, 2])) - 0.04, rs.uniform(0.05, 0.10), rs.uniform(0.3, 1.0)) for x0 in (-10.4, -9.9, -8.7, -3.9, -3.2, -2.9, -1.2, 0.6, 1.0, 2.4, 3.9, 4.3, 5.8, 6.9, 7.3, 10.3)]
            m += cones(L, 4)
        nodes.append(dict(name="cornice" + e, mesh=[("M_ToySnow", M.join(m))]))
    save("cornice", nodes)


# ------------------------------------------------------------------ the 9 m cliff
def cliff():
    p = Place(C, "cliff-1")
    up, down = p.patch(112, 119.98, -26, 26, 0.5, 1.0), p.patch(121, 134, -26, 26, 0.5, 1.0)
    gr = lambda x, z: np.where(np.asarray(z) < -0.3, up(x, z), down(x, z))
    rs, B = np.random.RandomState(12), []
    x = -20.5
    while x < 21:
        r = rs.uniform(2.1, 3.2)
        x += r * 0.86
        t, b = float(up(np.array([x]), np.array([-0.6]))[0]), float(down(np.array([x]), np.array([1.5]))[0])
        mid = abs(x) < 6.5
        y1 = t - (0.16 if mid else rs.uniform(0.0, 1.3))
        B.append(wedge(rs, x, rs.uniform(-0.2, 0.25) - 0.45 * r * 0.5, r, b - 2.5, y1, "step", 5, slope=(2, 7), flat=(1.05, 0.95), tilt=0.03 if mid else None, snow=0.35 if mid else 0.9, edge=0.17))
        for lo, hi, dz, q, sm in ((0.45, 0.74, 0.95, 0.72, False), (0.12, 0.40, 1.75, 0.80, True)):              # steps in front of it
            if rs.uniform() < ((0.8 if not sm else 0.6) if abs(x) < 15 else 0.25):
                B.append(wedge(rs, x + rs.uniform(-0.8, 0.8) * r * 0.6, dz + rs.uniform(-0.1, 0.35), r * q * rs.uniform(0.75, 1.0), b - 2.5, b + (t - b) * rs.uniform(lo, hi), "step", rs.choice((4, 5)), slope=(3, 11), snow=1.0, edge=0.14, small=sm))
        x += r * 0.62
    m = stone.build(B, gr, 0.9, 12, snow_h=0.42)
    L = []
    for _ in range(34):
        q = rs.uniform(-9, 9)
        b = max((b for b in B), key=lambda b: float(b.at(np.array([[q, float(up(np.array([q]), np.array([-0.6]))[0]) - 0.5, 0.6]]))[0]) * -1)
        z = 0.2
        while z < 3 and b.at(np.array([[q, float(up(np.array([q]), np.array([-0.6]))[0]) - 0.45, z]]))[0] < 0:
            z += 0.05
        if z > 0.5:
            L.append((q, float(up(np.array([q]), np.array([-0.6]))[0]) - 0.22, z - 0.07, rs.uniform(0.05, 0.12), rs.uniform(0.35, 1.7)))
    log("icicles", len(L), "blocks", len(B))
    save("cliff-1", [dict(name="cliff-1", mesh=more(m, "M_ToySnow", cones(L, 4))), dict(name="cliff-1_LOD1", mesh=stone.build([b for b in B if not b.small], gr, 0.9, 12, fine=False))])


# ------------------------------------------------------------------ the face breaks: plates of wind-packed snow beside him, cracks between them and under him
def world(s, d, up=0.0, on=None):
    q = C.pos(s, d)
    x, z = q[0], q[-1]
    return np.array((x, (on(s, d) if on else C.ground(s, d)) + up, z))


def weave(s):
    for w in C.C["weave"]:
        if w["s0"] < s < w["s1"]:
            u = (s - w["s0"]) / (w["s1"] - w["s0"])
            return w["side"] * w["amp"] * math.sin(2 * math.pi * w["n"] * u) * math.sin(math.pi * u) ** 0.5
    return 0.0


def voronoi(S, box):
    """cells of the points S inside box (a0, a1, b0, b1) -> [(polygon, neighbour of every side or -1)]"""
    out = []
    for i, p in enumerate(S):
        P, T = [np.array(q, float) for q in ((box[0], box[2]), (box[1], box[2]), (box[1], box[3]), (box[0], box[3]))], [-1] * 4
        for j in np.argsort(((S - p) ** 2).sum(1))[1:16]:
            if len(P) < 3:
                P, T = [], []
                break
            n, m = S[j] - p, (S[j] + p) / 2
            e = [float((q - m) @ n) for q in P]
            if max(e) <= 1e-9:
                continue
            Q, U = [], []
            for a in range(len(P)):
                b = (a + 1) % len(P)
                if e[a] <= 0:
                    Q.append(P[a]), U.append(T[a])
                    if e[b] > 0:
                        Q.append(P[a] + (P[b] - P[a]) * e[a] / (e[a] - e[b])), U.append(j)
                elif e[b] <= 0:
                    Q.append(P[a] + (P[b] - P[a]) * e[a] / (e[a] - e[b])), U.append(T[a])
            P, T = Q, U
        out.append((np.array(P), T))
    return out


def slabs():
    """the breaking face: every plate of it. Cracks = the dark lines on the snow (they lie flat, he rides over them), Plates_* = the thick plates that burst out of it: O beside the run, I on the run (only behind him)"""
    S0, S1, W, K = 27.0, 108.0, 15.6, 1.4                                            # K: a metre of course is 1.4 m of slope here
    rs, S, a, k = np.random.RandomState(11), [], S0 * K - 3, 0
    while a < S1 * K + 3:
        for b in (-14.2, -10.6, -7.4, -4.4, -1.5, 1.5, 4.4, 7.4, 10.6, 14.2):
            if abs(b) > 14 and k % 2:
                continue
            S.append((a + rs.uniform(-1.3, 1.3), b + (0.8 if k % 2 else -0.8) + rs.uniform(-0.8, 0.8)))
        a += 4.4
        k += 1
    S = np.array(S)
    cells = voronoi(S, (S0 * K, S1 * K, -W, W))

    def rough(p, q):                                                                  # the same break seen from both plates
        r = np.random.RandomState(int(abs(p @ (13.1, 7.7) + q @ (13.1, 7.7)) * 1000) % 99991)
        n = np.array((q[1] - p[1], p[0] - q[0]))
        return p + (q - p) * r.uniform(0.36, 0.64) + n * r.uniform(-0.12, 0.12) * (1 if tuple(p) < tuple(q) else -1)
    nodes, B, o = [], [], world(66, 0, on=lambda s, d: C.y(s))
    ride = lambda s, d: max(C.ground(s, d), C.ride(s, d)) if abs(d) <= C.hw(s) else C.ground(s, d)
    P3 = lambda q, up=0.0: world(q[0] / K, q[1], up, ride) - o
    DEEP, MID, HI = hexl("#2A43A2"), hexl("#5C79DA"), hexl("#C3D1F8")
    for i, (P, T) in enumerate(cells):
        s, d = S[i][0] / K, S[i][1]
        if len(P) < 3 or not (S0 + 0.5 < s < S1 - 0.5):
            continue
        L = np.array([q for a in range(len(P)) for q in ((P[a], rough(P[a], P[(a + 1) % len(P)])) if np.linalg.norm(P[a] - P[(a + 1) % len(P)]) > 3.1 else (P[a],))])
        L = np.array([q for a, q in enumerate(L) if np.linalg.norm(q - L[a - 1]) > 0.7])
        c, m = L.mean(0), len(L)
        r = np.linalg.norm(L - c, axis=1, keepdims=True)
        if m < 4 or r.min() < 0.8:
            continue
        h = max(C.half_all(q) for q in (s - 2, s, s + 2))
        outer = np.abs(L[:, 1]).min() > h - 0.6
        inset = lambda w: c + (L - c) * (1 - w / r)
        ctr = P3(c)
        nn = np.cross(P3(c + (1, 0)) - P3(c - (1, 0)), P3(c + (0, 1)) - P3(c - (0, 1)))
        nn *= np.sign(nn[1]) / np.linalg.norm(nn)
        ring = lambda I0, n0, n1: [f for b in range(m) for f in ((I0 + b, I0 + (b + 1) % m, n0 + (b + 1) % m), (I0 + b, n0 + (b + 1) % m, n0 + b))]

        def face(V, N, I):
            V, N, I = np.asarray(V), np.asarray(N), np.array(I)
            f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
            bad = np.einsum("ij,ij->i", f, N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]]) < 0
            I[bad] = I[bad][:, ::-1]
            return V, N / np.linalg.norm(N, axis=1, keepdims=True), I
        # the plate itself, round its own middle
        th, V, N, Cc = 1.9 if outer else 1.35, [], [], []
        jag = rs.uniform(-0.07, 0.07, (m, 1))
        for ins, dn, col, w in ((0.42, th, DEEP, 0.0), (0.26, 0.30, MID, 0.0), (0.20, 0.07, HI, 0.05), (0.20, 0.07, M.SNOW, 0.62), (0.40, 0.0, M.SNOW, 1.0)):
            p = np.array([P3(u) for u in inset(ins + jag)]) - nn * dn - ctr
            out = p - nn * (p @ nn)[:, None]
            out /= np.linalg.norm(out, axis=1, keepdims=True)
            V.append(p), N.append(out * (1 - w) + nn * w), Cc.append(np.repeat(col[None], m, 0))
        V.append(nn[None] * 0.05), N.append(nn[None]), Cc.append(M.SNOW[None])
        I = ring(0, m, 0) + ring(m, 2 * m, 0) + ring(3 * m, 4 * m, 0) + [(4 * m + b, 4 * m + (b + 1) % m, 5 * m) for b in range(m)]
        V, N, I = face(np.concatenate(V), np.concatenate(N), I)
        nodes.append(dict(name="Slab_%03d_%s%s%03d" % (round(s), "L" if d < 0 else "R", "O" if outer else "I", len(nodes)), at=ctr, mesh=[("M_ToySnow", stone.tidy([V, N, np.concatenate(Cc), I]))]))
        # its dark line on the snow, with a low light lip
        up, g, wide = 0.045 + 0.004 * (i % 4), np.array([[0.05 + 0.42 * (abs(math.sin(q @ (12.9, 78.2)) * 43758.5) % 1.0) ** 1.8] for q in L]), rs.uniform(0.35, 0.55)      # (a crack opens and closes, the same from both plates)
        a0, a1 = np.array([P3(u, up) for u in inset(0.004)]), np.array([P3(u, up) for u in inset(g)])
        V, N, Cc, I = [a0, a1], [np.repeat(nn[None], m, 0)] * 2, [np.repeat(DEEP[None], m, 0), np.repeat(lerp(DEEP[None], MID[None], np.array([0.6])), m, 0)], ring(0, m, 0)
        if not outer:
            V += [np.array([P3(u, up + 0.03) for u in inset(g + 0.01)]), np.array([P3(u, -0.03) for u in inset(g + wide)])]
            N += [np.repeat(nn[None], m, 0)] * 2
            Cc += [np.repeat(M.SNOW[None], m, 0)] * 2
            I = I + ring(2 * m, 3 * m, 0)
        V, N, I = face(np.concatenate(V), np.concatenate(N), I)
        B.append((S[i][0], stone.tidy([V, N, np.concatenate(Cc), I])))
    B.sort(key=lambda b: b[0])
    n, X = [len(q["mesh"][0][1][3]) for q in nodes], nodes
    log("outside", sum("O" in q["name"][9:] for q in X))
    # two meshes for all plates (136 nodes would weigh five times as much): the game finds the single plates again, they do not touch each other
    nodes = [dict(name="Plates_" + w, mesh=[("M_ToySnow", [np.asarray(x) for x in M.join([[q["mesh"][0][1][0] + q["at"], *q["mesh"][0][1][1:]] for q in X if w in q["name"][9:]])])]) for w in "IO"]
    nodes.append(dict(name="Cracks", mesh=[("M_ToySnow", [np.asarray(x) for x in M.join([b for _, b in B])])]))
    log("plates", len(n), "triangles", sum(n), "each", round(sum(n) / len(n)), "lines", sum(len(b[3]) for _, b in B), "half", round(C.half_all(60), 2))
    save("slabs", nodes)


# ------------------------------------------------------------------ what whips past him in the first 120 m: rock teeth that break through the snow, and blades of snow the wind has cut
def close():
    nodes = []
    for name, seed, L in (("tooth_a", 3, ((0, 0, 0.62, 1.30, "point", (0.55, 1.35), 0.10), (0.42, 0.75, 0.40, 0.62, "step", (0.8, 1.2), 0.05))),
                          ("tooth_b", 8, ((0, 0, 0.80, 0.80, "step", (0.75, 1.25), 0.06), (-0.30, -0.78, 0.42, 0.44, "point", (0.8, 1.1), 0.0), (0.25, 0.95, 0.36, 0.36, "step", (1.0, 1.0), 0.0))),
                          ("tooth_c", 14, ((0, 0, 0.56, 1.75, "point", (0.60, 1.20), -0.16), (0.10, -0.72, 0.46, 0.95, "point", (0.7, 1.2), -0.08)))):
        rs = np.random.RandomState(seed)
        B = [wedge(rs, x, z, r, -2.2, h, top, 5, slope=(7, 17), lean=(0.05, ln), flat=fl, turn=math.pi / 2 + rs.uniform(-0.2, 0.2), snow=0.8 if top == "step" else 0.0, edge=0.07, light=1.0) for x, z, r, h, top, fl, ln in L]
        m = stone.build(B, None, 0, seed, warm=0.25, fine=True, snow_h=0.34)
        # the snow the wind has packed against it: a skirt that runs out into the slope
        n = 12
        a = np.arange(n + 1) / n * 2 * math.pi
        far_ = 1.0 + 0.35 * noise(np.cos(a) * 1.4 + seed, np.sin(a) * 1.4, seed=seed)
        R = np.stack([np.stack([np.cos(a) * r * k, np.full(n + 1, y), np.sin(a) * r * k2 + z], 1) for r, k, k2, y, z in ((0.42, 0.85, 1.35, 0.26, 0.0), (0.95 * far_, 0.8, 1.35, 0.10, 0.10), (1.45 * far_, 0.8, 1.45, -0.14, 0.25))])
        m = more(m, "M_ToySnow", [sheet(R, np.stack([np.repeat(c[None], n + 1, 0) for c in (hexl("#A9BCF0"), M.SNOW, M.SNOW)]), (0, 1, 0), close=True)])
        nodes.append(dict(name=name, mesh=m))
    for name, seed, ln, h in (("fin_a", 5, 3.6, 0.72), ("fin_b", 6, 2.5, 1.02)):                # the crest hangs over to -x, long along the way he rides
        n = 9
        u = np.linspace(0, 1, n + 1)
        H = h * np.sin(math.pi * u ** 0.62) ** 0.8 * (1 + 0.20 * noise(u * 5, 0.3, seed=seed))
        z = (u - 0.42) * ln
        w = 0.55 + 0.75 * H
        X = np.stack([1.15 * w, 0.62 * w, 0.10 * w - 0.06, -0.26 * w, -0.20 * w, 0.02 * w, -0.40 * w], 1)      # the long back, the crest, under the overhang, the foot
        Y = np.stack([np.full(n + 1, -0.12), 0.42 * H, 0.92 * H, H, 0.84 * H, 0.30 * H, np.full(n + 1, -0.12)], 1)
        P = np.stack([X, Y, np.repeat(z[:, None], 7, 1) + 0.25 * Y], 2)
        Cc = np.stack([np.repeat(c[None], n + 1, 0) for c in (M.SNOW, M.SNOW, M.SNOW, M.SNOW, hexl("#8FA6EC"), hexl("#6F8AE0"), hexl("#C4D2F8"))], 1)
        a, b = sheet(P[:, :4], Cc[:, :4], (0.3, 1, 0)), sheet(P[:, 3:], Cc[:, 3:], (-1, 0.1, 0))      # two sheets: the crest stays a sharp line
        nodes.append(dict(name=name, mesh=[("M_ToySnow", stone.tidy([np.asarray(x) for x in M.join([a, b])]))]))
    save("close", nodes)


# ------------------------------------------------------------------ dark crags that stand beside the run: four pieces, used many times
def crags():
    nodes = []
    for name, slope, seed, deep, make in (
        ("crag_a", 0.75, 41, 16, lambda r: [*spire(r, 0, 0, 5.2, -14, 19, 3, (-0.10, -0.05), shrink=0.74), *spire(r, 3.4, -5.0, 4.2, -10, 13, 2, (-0.10, -0.04), shrink=0.72, first=0.6), *spire(r, 0.8, 5.0, 3.7, -16, 8.5, 2, (-0.08, 0.0), shrink=0.7, first=0.55), wedge(r, -3.6, 1.8, 2.2, -14, 3.6, "step", snow=1.2, small=True)]),
        ("crag_b", 0.75, 57, 18, lambda r: [*spire(r, 0, -6.5, 5.0, -8, 15, 2, (-0.12, 0), shrink=0.75, first=0.6), *spire(r, 0.6, 1.0, 4.8, -13, 11.5, 2, (-0.12, 0), shrink=0.75, first=0.55, top="step"), *spire(r, 0.2, 8.2, 4.4, -18, 6.0, 2, (-0.10, 0), shrink=0.7, first=0.6), wedge(r, -3.2, -2.6, 2.4, -12, 4.0, "step", snow=1.2, small=True)]),
        ("crag_c", 0.35, 63, 9, lambda r: [*spire(r, 0, 0, 3.8, -6, 9.5, 2, (0.05, 0), shrink=0.72, first=0.45), *spire(r, 2.6, 1.6, 2.6, -6, 5.0, 1, (0.03, 0.05)), wedge(r, -2.3, 1.4, 1.9, -6, 2.6, "step", snow=1.2), wedge(r, 0.8, -2.8, 1.8, -5, 3.2, "point", snow=1.0, small=True)]),
        ("crag_d", 0.35, 78, 7, lambda r: [wedge(r, 0, 0, 2.7, -5, 4.2, "point"), wedge(r, 2.7, -1.2, 2.2, -5, 2.7, "step", snow=1.2), wedge(r, -2.4, 1.2, 1.8, -5, 1.9, "step", snow=1.2), wedge(r, -4.4, -0.8, 1.2, -5, 1.0, "step", snow=1.2, small=True)])):
        rs = np.random.RandomState(seed)
        B = make(rs)
        g = lambda x, z, k=slope: -k * np.asarray(z, float) - 1.5 - 0.25 * np.abs(x)
        for b in B:                                                                    # the feet go much deeper and keep all their walls: the breaking face falls 45 degrees along the run too, and nothing may hang over it
            n, d = b.planes[-1]
            c = np.concatenate([P for _, P, _ in b.cut()])
            if -d < g(c[:, 0], c[:, 2]).max() + 3.0:                                   # (also an upper block, if its underside comes near the snow)
                b.planes[-1] = (n, max(d, 5.0) + deep)
                b.D[-1] = b.planes[-1][1]
        for e, L, fine in (("", B, True), ("_LOD1", [b for b in B if not b.small], False)):
            for b in L:
                b.edge = 0.30
            nodes.append(dict(name=name + e, mesh=stone.build(L, g, 60, seed, fine=fine, snow_h=0.6)))
        P = points(nodes[-2]["mesh"])
        top = P[P[:, 1] > g(P[:, 0], P[:, 2]) + 1.5]
        log(name, "radius", round(float(np.hypot(top[:, 0], top[:, 2]).max()), 1), "x", top[:, 0].min().round(1), top[:, 0].max().round(1), "z", top[:, 2].min().round(1), top[:, 2].max().round(1), "top", P[:, 1].max().round(1))
    save("crags", nodes)


# ------------------------------------------------------------------ the open places: walls of broken blocks down to the floor
ICE_T, ICE_M, ICE_B = hexl("#BFE6F6"), hexl("#5CA6DC"), hexl("#16307A")


LAYER = [np.array(c) for c in ((1.18, 1.10, 1.02), (0.80, 0.92, 1.06), (1.06, 1.12, 1.10), (0.62, 0.78, 1.00), (0.92, 1.00, 1.04))]   # storeys of old ice: milky, blue, light, deep, middle


def ice_paint(y0, y1, seed=3):
    """light above, dark blue below; the worn edges are the lightest"""
    def f(P, N, c, A, edge):
        t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)
        q = 0.5 + 0.5 * noise(P[:, 0] / 6, P[:, 1] / 1.6, P[:, 2] / 6, seed)
        c = lerp(lerp(np.broadcast_to(ICE_B, P.shape), ICE_M, sst(0.05, 0.75, t)), ICE_T, sst(0.55, 1.05, t + 0.25 * (q - 0.5)) * 0.8)
        if edge:
            c = lerp(c, ICE_T, 0.25 + 0.6 * t)
        return c * (0.55 + 0.45 * A)[:, None] * (0.86 + 0.28 * q)[:, None]
    return f


def chasm(id, ice=False, seed=5, reach=46, row2=0.6, extra=None, step=6.2, skip=None, layers=None):
    p, cut = Place(C, id), next(c for c in C.C["ground"]["cuts"] if c["id"] == id)
    s0, s1, fl = cut["s0"], cut["s1"], cut["y"] - p.y
    z0, z1 = s0 - p.s, s1 - p.s
    g = p.patch(s0 - 4, s1 + 4, -reach - 12, reach + 12, 0.4, 1.0)
    near, far = p.patch(s0 - 6, s0 - cut["bank"] - 0.05, -reach - 12, reach + 12, 0.5, 1.0), p.patch(s1 + cut["bank"] + 0.05, s1 + 6, -reach - 12, reach + 12, 0.5, 1.0)
    rs, B, B1 = np.random.RandomState(seed), [], []                                  # B near, B1 from far: the same but for the layers
    for sd, zw, rim in ((-1, z0, near), (1, z1, far)):                                 # the wall under the lip, and the wall he flies at
        x = -reach
        while x < reach:
            ax = abs(x)
            w = (step + 0.16 * max(0, ax - 10)) * rs.uniform(0.8, 1.25)
            lay = bool(layers) and sd > 0 and layers[0] < x < layers[1]
            if lay:
                w = rs.uniform(1.5, 3.7)
            x += w / 2
            if skip and sd > 0 and skip[0] - w * 0.4 < x < skip[1] + w * 0.4:
                x += w / 2
                continue
            G = lambda a, b: float(rim(np.array([a]), np.array([b]))[0])
            zr = zw + sd * (cut["bank"] + 0.1)
            top, H = G(x, zr), G(x, zr) - fl
            cap = ((G(x + 1.5, zr) - G(x - 1.5, zr)) / 3, (G(x, zr + sd * 2.0) - top) / 2.0 * sd)      # its top lies in the slope of the hill
            r = w * 0.60
            lift = 0.0
            if ax - r > 9.4:                                                              # beside his way the wall goes up in steps, not along the hill
                lift, cap = 0.25 * abs(cap[0]) * r, (0.28 * cap[0], cap[1])
            q = dict(sides=5, slope=(2, 9), turn=math.pi / 2 * -sd + rs.uniform(-0.35, 0.35), flat=(1.0, 1.35 / r + 0.05), edge=0.20, snow=0.8, light=0.9, small=ax > 17)
            if lay:                                                                       # the wall he sees right before he jumps: narrow columns of old ice in storeys, each storey its own blue, snow on the ledges
                y1, z, k, n = top - 0.40, zw + rs.uniform(-0.1, 0.55), 0, rs.randint(2, 4)
                B1.append(wedge(rs, x, z, r, fl - 1.5, y1, "step", cap=cap, **q))
                while k < n:
                    y0 = fl - 1.5 if k == n - 1 else y1 - rs.uniform(1.3, 3.4) * (1 + 0.5 * k)
                    b = wedge(rs, x + rs.uniform(-0.12, 0.12) * w, z, r * rs.uniform(0.98, 1.10), y0 - (0.5 if k < n - 1 else 0), y1, "step", cap=cap if k == 0 else (rs.uniform(-0.10, 0.10), rs.uniform(-0.12, 0.02)), **{**q, "slope": (0, 5), "turn": -math.pi / 2 + rs.uniform(-0.42, 0.42), "edge": 0.16 if k < 2 else 0.0})
                    b.small, b.plain = k > 1, k > 0                                       # (the deep storeys without worn edges, their snow with fewer rings)
                    b.tint = LAYER[(rs.randint(0, 2) + 2 * k) % len(LAYER)]
                    B.append(b)
                    y1, z, k = y0, z - rs.uniform(0.30, 0.85), k + 1
                x += w / 2
                continue
            B.append(wedge(rs, x, zw + sd * rs.uniform(0.0, 0.35), r, fl - 1.5, top + lift - (rs.uniform(-0.3, 0.8) if ax - r > 9.4 else 0.40), "step", cap=cap, **q))
            if rs.uniform() < row2 and ax < 30:
                B.append(wedge(rs, x + rs.uniform(-0.3, 0.3) * w, zw - sd * rs.uniform(0.8, 1.5), r * rs.uniform(0.5, 0.8), fl - 1.5, fl + H * rs.uniform(0.30, 0.74), "step", **{**q, "slope": (4, 12), "flat": (1.0, 0.8)}))
            x += w / 2
    if extra:
        B += extra(rs, p, fl, z0, z1, near, far)
    B1 = B1 + [b for b in B if not hasattr(b, "tint")]
    kw = dict(paint=ice_paint(fl - 1, fl + (C.y(s0 - 2) - cut["y"]) + 1.0), mat="M_ToyShiny") if ice else dict(warm=0.35)
    m = [stone.build(L, g, 0.5, seed, fine=fine, snow_h=0.45, **kw) for L, fine in ((B, True), (B1, False))]
    # the snow behind the blocks he flies at: a low bank from their backs up to the edge, or the dark cut of the hill shows as a line
    lid, k = [], cut["bank"]
    xs = np.unique(np.concatenate([np.linspace(-20, 20, 23), np.linspace(20, reach, 8), -np.linspace(20, reach, 8)]))
    for part in ([xs] if not skip else [xs[xs <= skip[0]], xs[xs >= skip[1]]]):
        y = far(part, np.full_like(part, z1 + k + 0.12))
        q = 0.5 + 0.5 * noise(part / 2.3, 1.7, seed=seed)
        lid.append(sheet(np.stack([np.stack([part, y + dy, np.full_like(part, z1) + dz], 1) for dy, dz in ((-0.95, 0.10 - 0.25 * q), (-0.34 + 0.08 * q, 0.18), (-0.10 + 0.05 * q, 0.55 * k + 0.12), (0.022, k - 0.02), (far(part, np.full_like(part, z1 + k + 0.5)) - y + 0.026, k + 0.5), (far(part, np.full_like(part, z1 + k + 1.1)) - y - 0.05, k + 1.1))]),
                         np.stack([np.repeat(lerp(M.SNOW[None], hexl("#9DB2E4")[None], np.array([a])), len(part), 0) for a in (0.8, 0.25, 0.0, 0.0, 0.0, 0.0)]), (0, 1, -0.5)))
    m = [more(a, "M_ToySnow", lid) for a in m]
    log(id, "blocks", len(B), "floor", round(fl, 1), "origin y", round(p.y, 2), "highest over the snow at the line", round(max(float((points(m[0])[:, 1])[np.abs(points(m[0])[:, 0]) < 9].max()), -99), 2))
    return p, m, fl, z0, z1, near, far, rs


def floes(rs, fl, z0, z1, reach, n, up=0.16):
    """broken ice on the water: flat plates with a thick light edge, and a shelf along both banks"""
    out, had = [], []
    for k in range(n * 3):
        if len(out) >= n:
            break
        x, z, r = rs.uniform(-reach, reach) * rs.uniform(0.3, 1), rs.uniform(z0 + 2.4, z1 - 2.4), rs.uniform(0.6, 1.7)
        if k < n * 0.45:
            z, r = (z0 + 1.7 if k % 2 else z1 - 1.7), rs.uniform(1.4, 2.6)
        if any(math.hypot(x - a, z - b) < (r + c) * 1.12 for a, b, c in had):
            continue
        had.append((x, z, r))
        m = 6
        lie = rs.uniform(0, 0.05)
        a = np.sort(np.arange(m) / m * 2 * math.pi + rs.uniform(-0.3, 0.3, m))
        q = np.stack([np.cos(a) * r * rs.uniform(0.75, 1.15, m), np.zeros(m), np.sin(a) * r * rs.uniform(0.6, 1.0, m)], 1)
        side = q / np.linalg.norm(q, axis=1, keepdims=True)
        t = np.array((rs.uniform(-0.05, 0.05), 1, rs.uniform(-0.05, 0.05)))
        o = np.array((x, fl + 0.12 + lie, z))
        V = np.concatenate([o + q - (0, 0.35, 0), o + q + (0, up, 0), o + q * 0.86 + (0, up + 0.09, 0), [o + (0, up + 0.12, 0)]])
        N = np.concatenate([side, side * 0.6 + (0, 0.6, 0), np.repeat(t[None], m, 0), t[None]])
        Cc = np.concatenate([np.repeat(ICE_M[None], m, 0), np.repeat(ICE_T[None], m, 0), np.repeat(M.SNOW[None], m, 0), M.SNOW[None]])
        I = [f for a0 in (0, m) for b in range(m) for f in ((a0 + b, a0 + m + b, a0 + m + (b + 1) % m), (a0 + b, a0 + m + (b + 1) % m, a0 + (b + 1) % m))] + [(2 * m + b, 3 * m, 2 * m + (b + 1) % m) for b in range(m)]
        I = np.array(I)
        f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
        out.append([V, N / np.linalg.norm(N, axis=1, keepdims=True), Cc, I[:, ::-1] if np.einsum("ij,ij->i", f, N[I[:, 0]]).sum() < 0 else I])
    return out


def crevasse():
    def towers_of_ice(rs, p, fl, z0, z1, near, far):
        out = []
        for x, z, h, r in ((-15.5, -1.5, 12.5, 2.1), (13.5, 2.2, 11, 1.9), (27, -1.0, 13, 2.6), (-30, 1.5, 12, 2.6), (3.5, 1.0, 6.0, 1.5), (-6.5, -1.2, 7.0, 1.4)):
            out.append(wedge(rs, x, z, r, fl - 1.5, fl + h, "step" if h > 8 else "point", 5, slope=(1, 6), lean=(rs.uniform(-0.12, 0.12), rs.uniform(-0.05, 0.05)), snow=1.0, edge=0.2))
        return out
    p, m, fl, z0, z1, near, far, rs = chasm("crevasse", True, 5, 44, 0.5, towers_of_ice, 5.6, layers=(-15, 17))
    br = []
    for x0, w, sag in ((-18.5, 2.2, 0.9), (21.0, 2.8, 1.2), (-36, 3.0, 0.8)):           # snow bridges, well beside his flight
        n = 7
        P, Cc = np.empty((n + 1, 7, 3)), np.empty((n + 1, 7, 3))
        for i in range(n + 1):
            u = i / n
            z = z0 - 2.2 + (z1 - z0 + 4.4) * u
            y = float(near(np.array([x0]), np.array([z0 - 2.0]))[0]) * (1 - u) + float(far(np.array([x0]), np.array([z1 + 2.0]))[0]) * u - sag * 4 * u * (1 - u)
            ww = w * (1 - 0.30 * math.sin(math.pi * u)) * (0.9 + 0.2 * rs.uniform())
            th = 1.0 + 1.6 * (2 * u - 1) ** 2
            for j, (a, b, k) in enumerate(((-1.0, -0.35, 0.45), (-0.82, 0.0, 0.0), (0, 0.16, 0.0), (0.82, 0.0, 0.0), (1.0, -0.35, 0.45), (0.55, -1.0, 1.0), (-0.55, -1.0, 1.0))):
                P[i, j] = (x0 + a * ww + 0.8 * math.sin(u * 3 + x0), y + (b if b > -0.9 else -th) + 0.05, z)
                Cc[i, j] = lerp(M.SNOW[None], hexl("#7E9BE0")[None], np.array([k]))[0]
        q = np.concatenate([P, P[:, :1]], 1), np.concatenate([Cc, Cc[:, :1]], 1)
        br.append(sheet(q[0], q[1], lambda P: P - P[:, :-1].mean(1, keepdims=True), close=True))
    save("crevasse", [dict(name="crevasse", mesh=more(m[0], "M_ToySnow", br)), dict(name="crevasse_LOD1", mesh=more(m[1], "M_ToySnow", br))])


def river1():
    p, m, fl, z0, z1, near, far, rs = chasm("river-1", False, 9, 46)
    save("river-1", [dict(name="river-1", mesh=m[0] + [("M_ToyPearl", M.join(floes(rs, 293.02 - p.y, z0, z1, 34, 18)))]), dict(name="river-1_LOD1", mesh=m[1])])


def river2():
    p, m, fl, z0, z1, near, far, rs = chasm("river-2", False, 14, 46, skip=(-FALL["d"] - 6, -FALL["d"] + 6))
    save("river-2", [dict(name="river-2", mesh=m[0] + [("M_ToyPearl", M.join(floes(rs, 269.731 - p.y, z0, z1, 30, 20)))]), dict(name="river-2_LOD1", mesh=m[1])])


# ------------------------------------------------------------------ the frozen waterfall: it comes over the wall he flies at, to the right of his line, where the side lens looks (on his left at d -17 nobody would ever see it); +z looks back at him
FALL = dict(s=455.4, d=13.2)


def icefall():
    p = Place(C, **FALL)
    p.h += math.pi
    fl = 269.731 - p.y
    rim = C.ground(457.4, FALL["d"]) - p.y
    rs, nodes = np.random.RandomState(31), []
    H, y0 = rim - fl + 0.35, fl
    for e, nx, ys in (("", 22, (1.0, 0.97, 0.86, 0.66, 0.44, 0.22, 0.07, -0.05)), ("_LOD1", 10, (1.0, 0.95, 0.5, 0.08, -0.05))):
        r2 = np.random.RandomState(7)
        u = np.linspace(-1, 1, nx + 1)
        P, Cc = np.empty((len(ys), nx + 1, 3)), np.empty((len(ys), nx + 1, 3))
        for i, h in enumerate(ys):
            q = np.arange(nx + 1)
            col = np.where(q % 2 == 0, 0.55, -0.25) * (0.6 + 0.8 * np.abs(noise(u * 9, 0.5, seed=5)))     # columns of ice side by side
            bulge = 0.5 * noise(u * 2.4, h * 2.6, seed=6) + 1.5 * sst(0.30, 0.0, h) ** 1.5 + 0.8 * (1 - (2 * h - 1) ** 2)
            z = col * (0.5 + 0.8 * min(1, 4 * h)) + bulge - 2.6 * sst(0.84, 1.0, h)
            w = 5.2 + 1.2 * sst(0.4, 0.0, h)
            P[i] = np.stack([u * w + 0.25 * noise(u * 5, h * 3, seed=8), np.full(nx + 1, y0 + H * h) - 0.5 * np.abs(noise(u * 4, 2.0, seed=9)) * (h > 0.9), z - 1.4 * np.abs(u) ** 3], 1)
            t = 0.5 + 0.5 * noise(u * 6, h * 5, seed=10)
            Cc[i] = lerp(lerp(np.broadcast_to(ICE_M, (nx + 1, 3)), ICE_T, np.clip(0.25 + 0.6 * h + 0.5 * (t - 0.5) + 0.35 * (q % 2 == 0), 0, 1)), M.SNOW, np.full(nx + 1, 0.85 * (h >= 0.97) + 0.35 * (h < 0.1)))
        V, N, Co, I = sheet(P, Cc, (0, 0.2, 1.0))
        Q, N, I, k = M.normals(V, I, 50)
        m = [[Q, N, Co[k], I]]
        if not e:
            L = [(*(P[i, k] + (0, 0.05, -0.02)), r2.uniform(0.12, 0.22), r2.uniform(1.2, 3.4)) for i, k in {(int(r2.choice((2, 3, 4))), 2 * int(r2.randint(1, nx // 2))) for _ in range(16)}]
            m += cones(L, 4, (ICE_T, ICE_M))
        q = dict(edge=0.20, snow=0.9)
        y2 = [C.ground(457.4, FALL["d"] + v) - p.y for v in (-6.0, 7.4)]                 # x is d here: his right is +x
        B = [wedge(rs, -5.7, -1.2, 1.9, y0 - 1.5, y2[0] - 0.35, "step", 5, slope=(1, 6), cap=(0.10, 0), **q), wedge(rs, 7.4, -1.5, 3.1, y0 - 1.5, y2[1] + 1.2, "step", 5, slope=(2, 8), cap=(0.2, 0), **q), wedge(rs, 1.0, -5.4, 4.4, y0 - 1.5, y0 + H - 0.6, "step", 5, slope=(1, 4), **q),
             wedge(rs, -5.6, 1.4, 1.5, y0 - 1.5, y0 + 3.4, "step", 5, slope=(4, 12), **q), wedge(rs, 6.0, 1.5, 1.7, y0 - 1.5, y0 + 5.4, "step", 5, slope=(4, 12), **q)] if not e else B
        nodes.append(dict(name="ice-fall" + e, mesh=stone.build(B, None, 1, 31, fine=not e, warm=0.35) + [("M_ToyShiny", M.join(m))]))
    log("ice-fall floor", round(fl, 1), "rim", round(rim, 1), "high", round(H, 1))
    save("ice-fall", nodes)


# ------------------------------------------------------------------ the gorge on his right behind the tunnel; +z looks at the run
def gorge():
    p = Place(C, "gorge")
    rs, B = np.random.RandomState(44), []
    gr = lambda s, d: C.ground(s, d) - p.y
    # the broken rim on his side: rock teeth on the edge where the snow falls away
    for s, d, r, h in ((566, 12, 3.2, 1.0), (572, 14.5, 2.6, 0.4), (590, 15, 3.4, 0.8), (597, 12.5, 2.8, 1.2), (604, 13.5, 3.6, 2.0), (558, 14, 3.4, 2.2)):
        q = p.loc(s, d, gr(s, d) + p.y)
        B.append(wedge(rs, q[0], q[2], r, q[1] - 14, q[1] + h, "step", 5, slope=(3, 12), edge=0.24, snow=1.1, small=False))
    # the far wall: big wedges behind the deep
    x = -38.0
    while x < 38:
        w = rs.uniform(8.5, 13)
        x += w / 2
        top = 40 + 14 * noise(x / 13, 2.0, seed=4) + rs.uniform(-6, 6)
        B += spire(rs, x, -22 - 3 * rs.uniform(), w * 0.62, -52, top, 2, (rs.uniform(-0.05, 0.05), 0.04), shrink=0.78, first=0.66, edge=0.42, top="point" if rs.uniform() < 0.6 else "step", snow=1.6)
        B.append(wedge(rs, x + rs.uniform(-3, 3), -13 - 3 * rs.uniform(), w * 0.45, -56, rs.uniform(-30, -8), "step", 5, slope=(4, 14), edge=0.4, snow=1.6, small=True))
        x += w / 2
    g = lambda x, z: np.full(np.shape(x), -50.0)
    m = [stone.build(L, g, 1.0, 44, fine=f, snow_h=0.7) for L, f in ((B, True), (B, False))]
    P = points(m[0])
    log("gorge x", P[:, 0].min().round(0), P[:, 0].max().round(0), "y", P[:, 1].min().round(0), P[:, 1].max().round(0), "origin y", round(p.y, 1), "run", round(C.y(584), 1))
    save("gorge", [dict(name="gorge", mesh=m[0]), dict(name="gorge_LOD1", mesh=m[1])])


# ------------------------------------------------------------------ the tunnel of snow and ice with its three bars
def tunnel():
    p, L, R = Place(C, "tunnel"), C.C["tunnel"], C.jump("q6")["rail"]
    s0, s1, r0, ax, r1 = L["s0"], L["s1"], L["inner"], L["axis"], L["outer"]
    holes = (518.0, 535.0, 551.0)
    rs, m = np.random.RandomState(3), 16
    ss = sorted(set([s0 - 0.6, s0 + 0.8] + [s0 + 3 + i * 3.0 for i in range(19)] + [s1 - 0.8, s1 + 0.6]) | {h + e for h in holes for e in (-2.0, 2.0)})
    ss = [s for i, s in enumerate(ss) if i == 0 or s - ss[i - 1] > 0.7 or s in (s1 + 0.6,)]
    n = len(ss)
    inhole = lambda s, a: any(abs(s - h) < 2.6 for h in holes) and math.cos(a - 0.25) > 0.80
    P, Cc, keep = np.empty((n, m + 1, 3)), np.empty((n, m + 1, 3)), []
    for i, s in enumerate(ss):
        rib = i % 2 == 0                                                              # ribs of ice every few metres: he sees how fast he goes
        for j in range(m + 1):
            a = -math.pi + 2 * math.pi * j / m + 0.0
            q = 0.5 + 0.5 * noise(s * 0.21, math.sin(a) * 1.7 + 3, math.cos(a) * 1.7, seed=4)
            r = r0 + 0.12 + 0.55 * q + (0.0 if rib else 0.34)
            if s < s0 + 1 or s > s1 - 1:
                r = r0 + 0.10 + 0.25 * q
            y = C.y(min(max(s, s0), s1)) + ax + math.cos(a) * r
            P[i, j] = p.loc(s, -math.sin(a) * r, y)
            up = 0.5 + 0.5 * math.cos(a)
            li = max(math.exp(-((s - h) / 5.0) ** 2) for h in list(holes) + [s0 - 2, s1 + 2])     # light falls in at the holes and at both ends
            c = lerp(lerp(hexl("#2B57B4")[None], hexl("#6FB6E6")[None], np.array([0.25 + 0.55 * q])), hexl("#CFECF9")[None], np.array([min(1, li * (0.12 + 0.88 * up ** 1.5) + (0.30 if rib else 0))]))[0]
            Cc[i, j] = c
    V, N, Co, I = sheet(P, Cc, lambda P: P[:, :-1].mean(1, keepdims=True) - P, close=True)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing="ij")
    cell = np.concatenate([np.stack([i.ravel(), j.ravel()], 1)] * 2)
    if len(cell) == len(I):
        ok = np.array([not inhole((ss[a] + ss[a + 1]) / 2, -math.pi + 2 * math.pi * (b + 0.5) / m) for a, b in cell])
        I = I[ok]
    inner = stone.tidy([V, N, Co, I])
    # the snow over it: a long mound that grows out of the hill, open at the holes
    k, so = 10, [s for q, s in enumerate(ss) if q % 2 == 0 or s in (ss[0], ss[-1]) or any(abs(s - h) <= 2.01 for h in holes)]
    P2, C2 = np.empty((len(so), k + 1, 3)), np.empty((len(so), k + 1, 3))
    for i, s in enumerate(so):
        for j in range(k + 1):
            a = math.radians(-118 + 236 * j / k)
            r = r1 + 0.35 * noise(s * 0.17, j * 0.7, seed=12) + (1.6 * (abs(j - k / 2) / (k / 2)) ** 3)
            y = C.y(min(max(s, s0), s1)) + ax + math.cos(a) * (r - 0.4)
            P2[i, j] = p.loc(s, math.sin(a) * r, y)
            C2[i, j] = lerp(M.SNOW[None], M.SNOW_A[None], np.array([0.25 + 0.3 * noise(s * 0.3, j, seed=2)]))[0]
    Vo, No, Coo, Io = sheet(P2, C2, lambda P: P - P.mean(1, keepdims=True))
    i, j = np.meshgrid(np.arange(len(so) - 1), np.arange(k), indexing="ij")
    cell = np.concatenate([np.stack([i.ravel(), j.ravel()], 1)] * 2)
    ok = np.array([not inhole((so[a] + so[a + 1]) / 2, -math.radians(-118 + 236 * (b + 0.5) / k)) for a, b in cell])
    outer = stone.tidy([Vo, No, Coo, Io[ok]])
    # the two mouths: thick broken ice between the ice inside and the snow outside
    rims = []
    for i, i2, sg in ((0, 0, -1), (n - 1, len(so) - 1, 1)):
        A = P[i, :-1]
        a = -math.pi + 2 * math.pi * np.arange(m + 1) / m
        out, out2 = [], []
        for t in a:
            rr = r1 + 0.5 + 0.5 * noise(t * 3, sg * 2.0, seed=6)
            y = C.y(s0 if sg < 0 else s1) + ax
            out.append(p.loc(ss[i] + sg * (0.5 + 0.5 * noise(t * 2, 5.0, seed=9)), -math.sin(t) * (r0 + 1.3), y + math.cos(t) * (r0 + 1.3)))
            out2.append(p.loc(ss[i] - sg * 0.2, -math.sin(t) * rr, y + math.cos(t) * rr))
        G = np.stack([P[i], np.array(out), np.array(out2)])
        K = np.stack([np.repeat(ICE_M[None], m + 1, 0), np.repeat(ICE_T[None], m + 1, 0), np.repeat(M.SNOW[None], m + 1, 0)])
        f = p.loc(ss[i] + sg * 5, 0, C.y(ss[i]) + ax) - p.loc(ss[i], 0, C.y(ss[i]) + ax)
        rims.append(sheet(G, K, f, close=True))
    # holes: the thick edge of the snow, and icicles
    L2 = []
    for h in holes:
        for _ in range(7):
            j = -1 if _ % 2 else 1
            i = min(range(n), key=lambda i: abs(ss[i] - h - j * 2.0))
            while 0 < i + j < n - 1 and inhole((ss[i] + ss[i + j]) / 2, 0.25):
                i += j                                                                 # (the ring where the ice begins again)
            k = m // 2 + int(rs.randint(-1, 3))
            e, u = rs.uniform(0.08, 0.3), rs.uniform(0.1, 0.9)
            q = (P[i, k] * (1 - u) + P[i, k + 1] * u) * (1 - e) + (P[i + j, k] * (1 - u) + P[i + j, k + 1] * u) * e + (0, 0.24, 0)
            L2.append((q[0], q[1], q[2], rs.uniform(0.08, 0.14), rs.uniform(0.5, 1.15)))
    ice = [inner, *rims, *cones(L2, 4, (ICE_T, ICE_M))]
    # the bars: round red steel, as Coder 4's rail runs
    bars = []
    for name, d in zip(("Rail_L", "Rail_M", "Rail_R"), L["bars"]):
        n2, rr = 6, 0.09
        q = np.linspace(R["s0"], R["s1"], n2 + 1)
        yy = R["y0"] + (R["y1"] - R["y0"]) * (q - R["s0"]) / (R["s1"] - R["s0"]) - R.get("sag", 0) * 4 * ((q - R["s0"]) / (R["s1"] - R["s0"])) * (1 - (q - R["s0"]) / (R["s1"] - R["s0"]))
        G = np.empty((n2 + 1, 9, 3))
        for i in range(n2 + 1):
            for j in range(9):
                a = 2 * math.pi * j / 8
                G[i, j] = p.loc(q[i], d + math.sin(a) * rr, yy[i] - rr + math.cos(a) * rr)
        parts = [sheet(G, np.broadcast_to(hexl("#E2402F"), G.shape).copy(), lambda P: P - P[:, :-1].mean(1, keepdims=True), close=True)]
        for s in np.linspace(R["s0"] + 1.0, R["s1"] - 1.0, 5):                           # posts down into the snow
            y1 = R["y0"] + (R["y1"] - R["y0"]) * (s - R["s0"]) / (R["s1"] - R["s0"]) - rr * 1.6
            G = np.empty((2, 7, 3))
            for i, y in enumerate((y1, C.ride(s, d) - 0.5)):
                for j in range(7):
                    a = 2 * math.pi * j / 6
                    G[i, j] = p.loc(s + math.cos(a) * 0.06, d + math.sin(a) * 0.06, y)
            parts.append(sheet(G, np.broadcast_to(hexl("#3A3F55"), G.shape).copy(), lambda P: P - P[:, :-1].mean(1, keepdims=True), close=True))
        for e, s in ((-1, R["s0"]), (1, R["s1"])):                                         # closed ends
            c = p.loc(s, d, (R["y0"] if e < 0 else R["y1"]) - rr)
            ring = np.array([p.loc(s, d + math.sin(2 * math.pi * j / 8) * rr, (R["y0"] if e < 0 else R["y1"]) - rr + math.cos(2 * math.pi * j / 8) * rr) for j in range(8)])
            f = p.loc(s + e, d, 0) - p.loc(s, d, 0)
            I = np.array([(j, (j + 1) % 8, 8) for j in range(8)])
            V = np.concatenate([ring, c[None]])
            if np.cross(V[I[0, 1]] - V[I[0, 0]], V[I[0, 2]] - V[I[0, 0]]) @ f < 0:
                I = I[:, ::-1]
            parts.append([V, np.repeat(f[None], 9, 0), np.repeat(hexl("#E2402F")[None], 9, 0), I])
        bars.append(dict(name=name, mesh=[("M_ToyMetal", M.join(parts))]))
    log("tunnel rings", n, "inner", len(inner[3]), "outer", len(outer[3]), "mouths", sum(len(r[3]) for r in rims), "holes at", holes, "bar", R["y0"], R["y1"])
    save("tunnel", [dict(name="Ice", mesh=[("M_ToyShiny", M.join(ice))]), dict(name="Snow", mesh=[("M_ToySnow", outer)])] + bars)


# ------------------------------------------------------------------ the far mountains all round: sharp ridges in two chains and a deep valley. The points carry no colour but
# what is there: r = in the sun, g = rock, b = haze, a = forest; hp3mountain.js colours that for gold, blue and night
def far():
    from vol import decimate
    rs = np.random.RandomState(17)
    PK = []                                                                          # x, z, top, slope, ribs, seed
    for R, n, h0, h1, k0 in ((540, 13, 80, 170, 0.85), (720, 15, 140, 270, 0.95), (930, 19, 230, 390, 1.0), (1100, 23, 300, 470, 1.05)):
        off = rs.uniform(0, 6.28)
        for i in range(n):
            a = off + (i + rs.uniform(-0.28, 0.28)) / n * 2 * math.pi
            h = h0 + (h1 - h0) * rs.uniform(0, 1) ** 1.2
            ahead = math.cos(a)                                                       # +z: where he rides to. A gap there: the valley he falls into
            if ahead > 0:
                b = abs(math.degrees(math.asin(math.sin(a))))
                h *= {540: 0.22 + 0.78 * float(sst(20, 48, b)), 720: 0.40 + 0.60 * float(sst(9, 30, b)), 930: 0.62 + 0.38 * float(sst(3, 14, b))}.get(R, 1.0)
            PK.append((math.sin(a) * R * rs.uniform(0.94, 1.06), math.cos(a) * R * rs.uniform(0.94, 1.06), h, k0 * rs.uniform(0.9, 1.15), int(rs.randint(6, 9)), i + int(R)))

    def H(x, z):
        r = np.hypot(x, z)
        x0, z0 = x, z
        x, z = x + 26 * noise(x / 190, z / 190, seed=70), z + 26 * noise(x / 190, z / 190, seed=71)
        base = -78 + 12 * noise(x0 / 90, z0 / 90, seed=72) + 40 * sst(600, 1000, r)
        y = base
        for px, pz, top, k, ribs, sd in PK:
            d, a = np.hypot(x - px, z - pz), np.arctan2(z - pz, x - px)
            w = np.sqrt((((a * ribs / 2 / np.pi + 0.30 * noise(d / 110 + sd % 97, a * 0.9, seed=80) + sd * 0.37) % 1) * 2 - 1) ** 2 + 0.002)
            y = smax(y, top - d * k * (0.56 + 0.78 * w ** 0.9 * sst(0, 60, d)) * (1 - 0.22 * sst(70, 300, d)), 3)
        up = sst(15, 110, y - base)
        for lam, amp, sd in ((96, 24, 73), (44, 11, 74)):
            n = noise(x0 / lam + 0.5 * noise(x0 / lam, z0 / lam, seed=sd + 9), z0 / lam, seed=sd)
            y = y + up * amp * ((1 - np.sqrt(n * n + 0.002) * 1.5) - 0.45)
        return y
    nodes, eyes = [], [(0, 55.0, 0), (0, 150.0, 0), (0, 262.0, 0)]
    N8, na = 12, 1080
    rr = np.concatenate([np.linspace(70, 420, 34, endpoint=False), np.linspace(420, 1180, 190)]).astype(np.float32)
    nr = len(rr)
    aa = (np.arange(na) / na * 2 * math.pi).astype(np.float32)
    A, Rr = np.meshgrid(aa, rr, indexing="ij")
    Y = np.concatenate([H(np.sin(A[k:k + 60]) * Rr[k:k + 60], np.cos(A[k:k + 60]) * Rr[k:k + 60]) for k in range(0, na, 60)])
    fine = lambda a: 0.42 + 0.58 * sst(-0.35, 0.86, np.cos(a))                         # the side he rides to gets more triangles: the rest is made smaller while the mesh is thinned, then blown up again
    P = np.stack([np.sin(A) * Rr, Y, np.cos(A) * Rr], -1) * fine(A)[..., None]
    i, j = np.meshgrid(np.arange(na), np.arange(nr - 1), indexing="ij")
    Q = np.stack([(i * nr + j).ravel(), (i * nr + j + 1).ravel(), ((i + 1) % na * nr + j + 1).ravel(), ((i + 1) % na * nr + j).ravel()], 1)
    p, T = decimate(P.reshape(-1, 3), Q, 5600)
    p = (p / fine(np.arctan2(p[:, 0], p[:, 2]))[:, None]).astype(np.float32)
    f = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]])
    T = T[:, ::-1] if f[:, 1].sum() < 0 else T
    # what no eye in the middle can see goes (rays against the thinned mesh itself, so there are no gaps)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(map(float, q)) for q in p], [tuple(map(int, t)) for t in T])
    keep = np.zeros(len(T), bool)
    W3 = [(1 / 3, 1 / 3, 1 / 3)] + [w for a in (0.96, 0.6) for w in ((a, (1 - a) / 2, (1 - a) / 2), ((1 - a) / 2, a, (1 - a) / 2), ((1 - a) / 2, (1 - a) / 2, a))] + [(0.49, 0.49, 0.02), (0.49, 0.02, 0.49), (0.02, 0.49, 0.49)]
    for n, t in enumerate(T):
        for w in W3:
            q = p[t[0]] * w[0] + p[t[1]] * w[1] + p[t[2]] * w[2]
            for e in eyes:
                d = Vector(q.tolist()) - Vector(e)
                hit = tree.ray_cast(Vector(e), d.normalized(), d.length - 1.2)
                if hit[0] is None or hit[2] == n:
                    keep[n] = True
                    break
            if keep[n]:
                break
    log("rays: kept", int(keep.sum()), "of", len(T))
    T = T[keep]
    root = np.arange(len(p))
    for _ in range(60):
        lo = root[T].min(1)
        new = root.copy()
        np.minimum.at(new, T.ravel(), np.repeat(lo, 3))
        if (new == root).all():
            break
        root = new
    u, k, cnt = np.unique(root[T[:, 0]], return_inverse=True, return_counts=True)
    T = T[cnt[k] > 8]
    V0, N0, I0, _ = M.normals(p, T, 30)
    sec = np.round(np.arctan2(p[T].mean(1)[:, 0], p[T].mean(1)[:, 2]) / (2 * math.pi / N8)).astype(int) % N8
    sec[np.hypot(p[T][:, :, 0], p[T][:, :, 2]).min(1) < 400] = N8                      # (the floor of the valley is a piece of its own, so the lens can leave out the mountains it does not see)
    sun = np.array((0.86, 0.34, 0.42)) / np.linalg.norm((0.86, 0.34, 0.42))
    tot = 0
    for q in range(N8 + 1):
        I = I0[sec == q]
        u, k = np.unique(I, return_inverse=True)
        V, N, I = V0[u], N0[u], k.reshape(-1, 3)
        r = np.hypot(V[:, 0], V[:, 2])
        nl = N @ sun
        lit = sst(-0.05, 0.42, nl)
        hgt = V[:, 1] + 40
        rock = sst(0.80, 0.62, N[:, 1] + 0.08 * noise(V[:, 0] / 40, V[:, 1] / 30, V[:, 2] / 40, seed=90)) * sst(35, 90, hgt) * (0.55 + 0.45 * (1 - lit))
        wood = sst(105, 60, hgt + 26 * noise(V[:, 0] / 60, V[:, 2] / 60, seed=91)) * sst(-0.35, 0.1, noise(V[:, 0] / 52, V[:, 2] / 52, seed=92) + 0.35)
        haze = np.clip(0.04 + 0.74 * sst(330, 1160, r) + 0.42 * sst(190, -10, hgt) * sst(260, 760, r), 0, 0.94)
        nodes.append(dict(name="Far_%d" % q, mesh=[("M_Far", [V, N, np.stack([lit, rock, haze, wood], 1), I])]))
        tot += len(I)
    log("far mountains", tot, "tops", [round(k[2]) for k in PK][:8])
    write_glb(os.path.join(OUT, "far.glb"), nodes, {"M_Far": {}})


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for job in JOBS:
        globals()[job]()
        log(job, "done")
