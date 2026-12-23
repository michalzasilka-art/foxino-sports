"""The breaking face for ULTRA: the same plates at the same places as today (pieces.slabs), but broken like real wind slab: a rolled lip, layers in the break, a weak layer that lies back, chips, blocks that burst out with them, finer cracks and crumbs."""
import math
import numpy as np
import pieces as P0
import stone
import mt_lib as M
from vol import sst
from mt_lib import hexl, lerp

C, world, weave, voronoi, log = P0.C, P0.world, P0.weave, P0.voronoi, P0.log
DEEP, MID, HI, ICE = hexl("#2A43A2"), hexl("#5C79DA"), hexl("#C3D1F8"), hexl("#8DB4F2")
S0, S1, W, K = 27.0, 108.0, 15.6, 1.4


def weld(V, F, col, limit=34):
    """points + faces + a colour for each point -> split normals"""
    V, F = np.asarray(V, float), np.asarray(F)
    P, N, I, src = M.normals(V, F, limit)
    return [P, N, np.asarray(col)[src], I]


def ring_faces(n0, n1, m):
    return [f for b in range(m) for f in ((n0 + b, n0 + (b + 1) % m, n1 + (b + 1) % m), (n0 + b, n1 + (b + 1) % m, n1 + b))]


def outward(V, F, mid):
    V, F = np.asarray(V), np.array(F)
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if (np.einsum("ij,ij->i", f, V[F].mean(1) - mid) < 0).mean() > 0.5:
        F = F[:, ::-1]
    return F


def broken(p, q, n):
    """the same break seen from both plates: n points between two corners"""
    flip = tuple(p) > tuple(q)
    a, b = (q, p) if flip else (p, q)
    r = np.random.RandomState(int(abs(a @ (13.1, 7.7) + b @ (3.1, 17.7)) * 1000) % 99991)
    nn = np.array((b[1] - a[1], a[0] - b[0]))
    t = (np.arange(1, n + 1) + r.uniform(-0.24, 0.24, n)) / (n + 1)
    L = [a + (b - a) * u + nn * r.uniform(-0.105, 0.105) for u in t]
    return L[::-1] if flip else L


def block(rs, c, r, up, n=5, low=False):
    """a small broken block of snow, 16 to 20 triangles"""
    a = np.sort(rs.uniform(0, 2 * math.pi, n) * 0.35 + np.arange(n) / n * 2 * math.pi)
    e = stone.unit(np.cross(up, (0.3, 0.1, 1.0))) if hasattr(stone, "unit") else np.cross(up, (0.3, 0.1, 1.0)) / np.linalg.norm(np.cross(up, (0.3, 0.1, 1.0)))
    f = np.cross(e, up)
    h = r * rs.uniform(0.7, 1.3)
    R = [c + r * (e * math.cos(t) + f * math.sin(t)) * rs.uniform(0.75, 1.15) + up * (rs.uniform(-0.12, 0.12) * r + y) for y, s in ((-0.45 * h, 1), (0.35 * h, 1)) for t in a]
    T = [c + (R[n + i] - c) * (0.72, 0.72, 0.72) + up * 0.30 * h for i in range(n)]
    V = np.array(R + T + [c + up * 0.62 * h, c - up * 0.6 * h])
    if low:                                                                             # a crumb that lies on the snow: no underside, a plain top
        V = V[:2 * n]
        F = ring_faces(0, n, n) + [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        return weld(V, outward(V, F, c - up * h), np.concatenate([np.repeat(lerp(MID[None], HI[None], np.array([0.3])), n, 0), np.repeat(M.SNOW[None], n, 0)]), 30)
    F = ring_faces(0, n, n) + ring_faces(n, 2 * n, n) + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)] + [(i, 3 * n + 1, (i + 1) % n) for i in range(n)]
    col = np.concatenate([np.repeat(lerp(DEEP[None], MID[None], np.array([0.7])), n, 0), np.repeat(HI[None], n, 0), np.repeat(M.SNOW[None], n + 1, 0), DEEP[None]])
    return weld(V, outward(V, F, c), col, 40)


def slabs(save):
    rs, S, a, k = np.random.RandomState(11), [], S0 * K - 3, 0
    while a < S1 * K + 3:                                                              # (the same seeds as today: the same plates)
        for b in (-14.2, -10.6, -7.4, -4.4, -1.5, 1.5, 4.4, 7.4, 10.6, 14.2):
            if abs(b) > 14 and k % 2:
                continue
            S.append((a + rs.uniform(-1.3, 1.3), b + (0.8 if k % 2 else -0.8) + rs.uniform(-0.8, 0.8)))
        a += 4.4
        k += 1
    S = np.array(S)
    cells = voronoi(S, (S0 * K, S1 * K, -W, W))
    o = world(66, 0, on=lambda s, d: C.y(s))
    ride = lambda s, d: max(C.ground(s, d), C.ride(s, d)) if abs(d) <= C.hw(s) else C.ground(s, d)
    P3 = lambda q, up=0.0: world(q[0] / K, q[1], up, ride) - o
    PI, PO, B, num = [], [], [], [0, 0, 0]
    r2 = np.random.RandomState(77)
    for i, (P, _) in enumerate(cells):
        s, d = S[i][0] / K, S[i][1]
        if len(P) < 3 or not (S0 + 0.5 < s < S1 - 0.5):
            continue
        h = max(C.half_all(q) for q in (s - 2, s, s + 2))
        outer0 = np.abs(P[:, 1]).min() > h - 1.2
        L = []
        for a in range(len(P)):
            p, q = P[a], P[(a + 1) % len(P)]
            w = np.linalg.norm(p - q)
            L += [p] + broken(p, q, int(np.clip(round(w / 1.25) - 1, 0, 3)))
        L = np.array([q for a, q in enumerate(L) if np.linalg.norm(q - L[a - 1]) > 0.42])
        c, m = L.mean(0), len(L)
        r = np.linalg.norm(L - c, axis=1, keepdims=True)
        if m < 4 or r.min() < 0.8:
            continue
        outer = np.abs(L[:, 1]).min() > h - 0.6
        inset = lambda w: c + (L - c) * (1 - np.minimum(w / r, 0.92))
        ctr = P3(c)
        nn = np.cross(P3(c + (1, 0)) - P3(c - (1, 0)), P3(c + (0, 1)) - P3(c - (0, 1)))
        nn *= np.sign(nn[1]) / np.linalg.norm(nn)
        # ---- the plate: rings from the middle of the top over the rolled lip down the break
        th = 1.9 if outer else 1.35
        jag, low = r2.uniform(-0.06, 0.07, (m, 1)), r2.uniform(-0.10, 0.16, (m, 1))
        nick = np.zeros((m, 1))                                                           # one or two corners broke away
        for q in r2.permutation(m)[:r2.randint(1, 4)]:
            nick[q] = r2.uniform(0.16, 0.42)
        lay = r2.uniform(-0.03, 0.03, 3)
        T = [(0.95 + 0.5 * nick, -0.05, M.SNOW), (0.40 + nick, 0.0, M.SNOW), (0.235 + nick, 0.055, M.SNOW), (0.16 + nick * 0.95, 0.17, HI), (0.175 + nick * 0.85, 0.42 + lay[0], lerp(MID[None], HI[None], np.array([0.45]))[0]),
             (0.30 + nick * 0.6, 0.49 + lay[0], DEEP), (0.19 + nick * 0.5 + low * 0.6, 0.60 + lay[1], ICE), (0.24 + low + nick * 0.3, 0.98 + lay[2], MID), (0.40 + low * 1.6, th + low * 2.2, DEEP)]
        if not outer:
            T = T[1:2] + T[3:5] + T[5:7] + T[8:]
        V, Co = [], []
        for ins, dn, col in T:
            p = np.array([P3(u) for u in inset(ins + jag * (0.4 if np.max(dn) <= 0 else 1))]) - nn * dn - ctr
            V.append(p)
            Co.append(np.repeat(col[None], m, 0) * (1 + 0.10 * r2.uniform(-1, 1, (m, 1)) * (np.min(dn) > 0.1)))
        n = len(T)
        V.append(nn[None] * 0.05), Co.append(M.SNOW[None])
        F = [f for u in range(n - 1) for f in ring_faces(u * m, (u + 1) * m, m)] + [((b + 1) % m, b, n * m) for b in range(m)]
        if outer:                                                                         # (it may stand up steeply: its underside is closed)
            V.append(-nn[None] * (th * 1.02)), Co.append(DEEP[None] * 0.8)
            F += [((n - 1) * m + b, (n - 1) * m + (b + 1) % m, n * m + 1) for b in range(m)]
        V = np.concatenate(V)
        x = weld(V, outward(V, F, -nn * th * 0.5), np.concatenate(Co), 33)
        x[0] = x[0] + ctr
        (PO if outer else PI).append(stone.tidy(x))
        # ---- blocks that burst out with it: in the crack, beside the run
        for q in range(m):
            if abs(L[q][1]) < h - 0.4 or r2.uniform() > 0.13:
                continue
            u = r2.uniform(0.16, 0.42)
            PO.append(stone.tidy(block(r2, P3(L[q] + r2.uniform(-0.2, 0.2, 2)) + nn * (0.04 - 0.35 * u), u, nn)))
            num[0] += 1
        # ---- its dark line on the snow: deep in the middle, light at its broken rim, a low rolled lip
        up = 0.045 + 0.004 * (i % 4)
        g = np.array([[0.05 + 0.40 * (abs(math.sin(q @ (12.9, 78.2)) * 43758.5) % 1.0) ** 1.8] for q in L])
        wide = r2.uniform(0.35, 0.55)
        R = [(-0.012, up, DEEP * 0.85), (g, up + 0.004, lerp(MID[None], ICE[None], np.array([0.5]))[0])]
        V, Nn, Cc = [np.array([P3(u, y) for u in inset(w)]) for w, y, _ in R], [np.repeat(nn[None], m, 0)] * 2, [np.repeat(q[None], m, 0) for _, _, q in R]
        F = ring_faces(0, m, m)
        if not outer:
            for w, y in ((g + 0.01, up + 0.008), (g + 0.08, up + 0.032), (g + wide, -0.03)):
                V.append(np.array([P3(u, y) for u in inset(w)])), Nn.append(np.repeat(nn[None], m, 0)), Cc.append(np.repeat(M.SNOW[None], m, 0))
            F += ring_faces(2 * m, 3 * m, m) + ring_faces(3 * m, 4 * m, m)
        q0 = sum(len(v) for v in V)
        for q in r2.permutation(m)[:2 if m > 7 else 1]:                                   # hair cracks that run into the plate
            far = c + (L[q] - c) * r2.uniform(0.25, 0.60) + r2.uniform(-0.5, 0.5, 2)
            p0 = inset(g)[q]
            z = far - p0
            w = np.array((-z[1], z[0])) / (np.linalg.norm(z) + 1e-6)
            mid_ = p0 + z * r2.uniform(0.4, 0.6) + w * r2.uniform(-0.25, 0.25)
            V.append(np.array([P3(u, up + 0.002) for u in (p0 - w * 0.075, p0 + w * 0.075, mid_ - w * 0.035, mid_ + w * 0.035, far)]))
            Nn.append(np.repeat(nn[None], 5, 0)), Cc.append(np.repeat(lerp(DEEP[None], MID[None], np.array([0.35])), 5, 0))
            F += [(q0, q0 + 1, q0 + 3), (q0, q0 + 3, q0 + 2), (q0 + 2, q0 + 3, q0 + 4)]
            q0 += 5
        V, F = np.concatenate(V), np.array(F)
        f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        F[f @ nn < 0] = F[f @ nn < 0][:, ::-1]
        parts = [[V, np.concatenate(Nn), np.concatenate(Cc), F]]
        for q in range(m):                                                               # crumbs beside the crack, never on somebody's line
            e = L[q] + r2.uniform(-0.6, 0.6, 2)
            if r2.uniform() < 0.20 and abs(e[1] - weave(e[0] / K)) > 3.4 and abs(e[1]) > 3.6:
                u = r2.uniform(0.06, 0.15)
                parts.append(block(r2, P3(e, 0.3 * u), u, nn, 4, True))
                num[1] += 1
        B.append((S[i][0], stone.tidy(M.join(parts))))
    B.sort(key=lambda b: b[0])
    nodes = [dict(name="Plates_" + w, mesh=[("M_ToySnow", [np.asarray(x) for x in M.join(L)])]) for w, L in (("I", PI), ("O", PO))]
    nodes.append(dict(name="Cracks", mesh=[("M_ToySnow", [np.asarray(x) for x in M.join([b for _, b in B])])]))
    log("plates", len(PI), len(PO) - num[0], "blocks", num[0], "crumbs", num[1], "triangles", [len(q["mesh"][0][1][3]) for q in nodes])
    save("slabs", nodes)
