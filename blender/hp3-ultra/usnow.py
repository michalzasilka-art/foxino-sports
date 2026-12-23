"""Snow the wind has made, for ULTRA: the cornice, the two blades (fin_a, fin_b) and the packed foot of the rock teeth. The same outline as today (pieces.py), finer, with a rolled rim, layers in the broken wall, grooves and drips."""
import math
import numpy as np
import pieces as P0
import mt_lib as M
import stone
import urock
from vol import noise, sst, decimate
from mt_lib import hexl, lerp

C, sheet = P0.C, P0.sheet


def curve(A, n, pull=0.42):
    """A (k, ..., 3): points along the first axis -> n points on a soft line through them, spread evenly over the pieces"""
    k = len(A)
    B = np.concatenate([A[:1] * 2 - A[1:2], A, A[-1:] * 2 - A[-2:-1]])
    out = []
    for u in np.linspace(0, k - 1, n):
        i = min(int(u), k - 2)
        t = u - i
        a, b, m0, m1 = B[i + 1], B[i + 2], (B[i + 2] - B[i]) * pull, (B[i + 3] - B[i + 1]) * pull
        out.append((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * m1)
    return np.array(out)


def thin(m, tris, limit=40):
    """sheet -> fewer triangles where it is flat, its colours kept"""
    P, N, Cc, I = m
    Q, T = decimate(np.asarray(P, np.float32), np.asarray(I), tris)
    T = np.asarray(T)
    near = np.empty(len(Q), int)
    for a in range(0, len(Q), 500):
        near[a:a + 500] = ((Q[a:a + 500, None] - P[None]) ** 2).sum(2).argmin(1)
    f = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
    if (np.einsum("ij,ij->i", f, N[near][T].mean(1)) < 0).mean() > 0.5:
        T = T[:, ::-1]
    V, Nn, J, src = M.normals(Q, T, limit)
    return stone.tidy([V, Nn, Cc[near][src], J])


def cornice(save):
    P0.cornice()                                                                       # (recorded: today's, for the light step)
    p = M.Place(C, "cornice")
    up, down = p.patch(8, 13.98, -16, 16, 0.5, 0.5), p.patch(14.5, 20, -16, 16, 0.5, 0.5)
    nodes, l1 = [], lambda a, b, k: a * (1 - k) + b * k
    for e, nd, nr, tris in (("", 150, 34, 4200), ("_LOD1", 60, 20, 1100)):
        x = np.linspace(13.4, -13.4, nd + 1)
        lip = 1.15 + 0.55 * noise(x / 3.7, 1.3, seed=3) + 0.28 * noise(x / 1.3, 4.1, seed=4)
        lip = lip * (1 - 0.72 * np.exp(-((x + 6.2) / 1.3) ** 2)) * (1 - 0.6 * np.exp(-((x - 9.0) / 0.9) ** 2)) * (1 - sst(9.5, 13.4, np.abs(x))) + 0.42
        lip = lip - 0.10 * np.abs(noise(x / 0.55, 7.7, seed=21)) - 0.16 * sst(0.45, 0.75, noise(x / 0.8, 2.7, seed=22))      # small bites in its rim
        top, bot = up(x, np.full_like(x, -0.1)), down(x, np.full_like(x, 0.7))
        H, thick = top - bot, 0.42 + 0.18 * noise(x / 2.4, 9.0, seed=6)
        gone = 1 - sst(0, 0.7, np.abs(x) - 2.35 - 0.45 * (noise(x / 0.9, 2.2, seed=12) * 0.5 + 0.5))
        gap = {1: (-0.02, 0.10), 2: (0.10, 0.93), 3: (0.55, 0.97), 4: (0.84, 1.08), 5: (0.76, 1.30), 6: (0.72, 1.46), 7: (0.66, 1.64)}
        prof = [(-1.4, -0.07 / 3.2), (0.05, 0), ("lip", 0), ("lip", 0), ("lip", 0), ("lip", 0), (0.95, 0), (0.62, 0.40), (0.66, 0.58), (0.78, 0.80), (1.5, 1.06)]
        P = np.empty((len(prof), nd + 1, 3))
        for i, (z, h) in enumerate(prof):
            z = {2: 0.55 * lip, 3: 0.93 * lip + 0.02, 4: lip + 0.05, 5: 0.80 * lip}[i] if z == "lip" else np.full_like(x, z)
            y = top - (0.07, 0.004)[i] if i < 2 else top - 0.10 - 0.06 * lip if i == 2 else top - 0.16 - 0.10 * lip if i == 3 else top - 0.12 * lip - thick * 0.62 if i == 4 else top - 0.12 * lip - thick * 1.05 if i == 5 else top - thick - 0.42 if i == 6 else top - H * h
            if i >= 6:
                z = z + 0.16 * noise(x / 1.6, i * 3.3, seed=8) * (i < 10)
            if i == 10:
                y = down(x, z) - 0.25
            if i == 9:
                y = down(x, z) + 0.35
            if i in gap:
                z, y = l1(z, gap[i][0], gone), l1(y, top - gap[i][1] - (0.05 * noise(x / 0.8, i * 1.7, seed=13) if i > 1 else 0), gone)
            P[i] = np.stack([x, y, z], 1)
        P = curve(P, nr, 0.30)
        r = np.linspace(0, len(prof) - 1, nr)[:, None]
        X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
        dep = top[None] - Y                                                            # metres under the edge
        wall = sst(4.6, 5.8, r) * (1 - sst(9.0, 9.8, r))
        # the layers of the winter: hard ones stand out, soft ones lie back; upright breaks run through them
        s = dep + 0.10 * noise(X / 3.0, 1.0, seed=31)
        beds = np.cumsum((0.30, 0.17, 0.52, 0.10, 0.36, 0.22, 0.66, 0.12, 0.40, 0.30, 0.55, 0.15, 0.6, 0.4))
        soft = np.array((0, 1, 0.15, 1, 0.3, 0.75, 0, 1, 0.4, 0.1, 0.8, 0.2, 1, 0, 0.3))
        b = np.searchsorted(beds, s.ravel()).reshape(s.shape)
        near = np.min(np.abs(s[..., None] - beds), 2)                                    # (soft shoulders between two beds)
        lay = 1 - (soft[b] * sst(0.0, 0.07, near) + 0.4 * (1 - sst(0.0, 0.07, near)))
        w = X * 0.85 + 0.9 * noise(X / 1.1, Y / 1.3, seed=32)
        fac = np.abs((w % 1.0) - 0.5) * 2 * (0.4 + 0.6 * np.abs(noise(np.floor(w) * 1.7, np.floor(s * 1.5) * 2.3, seed=33)))
        P[..., 2] -= np.minimum(wall * (0.085 * sst(0.45, 0.85, 1 - lay) + 0.24 * fac), 0.33 - 0.21 * sst(5.9, 6.7, r))      # (lower down the dark cut of the hill is close behind it)
        rim = sst(1.6, 2.4, r) * (1 - sst(4.2, 5.2, r))
        P[..., 1] -= rim * 0.035 * np.abs(noise(X / 0.30, Z / 0.30, seed=34)) * (1 - gone[None])
        k = np.interp(np.linspace(0, len(prof) - 1, nr), np.arange(len(prof)), (0.0, 0.0, 0.0, 0.06, 0.30, 0.85, 1.0, 0.70, 0.5, 0.32, 0.1))[:, None] * (0.9 + 0.2 * noise(X / 2, r, seed=9))
        k = np.clip(k + wall * 0.35 * (0.5 - lay), 0, 1.15)
        Cc = lerp(np.broadcast_to(M.SNOW, (nr * (nd + 1), 3)), hexl("#8FA6DC"), k.ravel())
        Cc = lerp(Cc, hexl("#5F7FD6"), np.clip(wall * sst(0.6, 0.95, 1 - lay) * 0.55, 0, 1).ravel()).reshape(nr, nd + 1, 3)
        m = [thin(sheet(P, Cc, (0, 0.6, 1.0)), tris, 46)]
        if not e:
            rs = np.random.RandomState(4)
            i5 = int(round(5 / (len(prof) - 1) * (nr - 1)))
            at = np.concatenate([(-10.4, -9.9, -8.7, -3.9, -3.2, -2.9, -1.2, 0.6, 1.0, 2.4, 3.9, 4.3, 5.8, 6.9, 7.3, 10.3), rs.uniform(-11, 11, 14)])
            L = [(q, float(np.interp(q, x[::-1], P[i5, ::-1, 1])) + 0.10, float(np.interp(q, x[::-1], P[i5, ::-1, 2])) - 0.06, rs.uniform(0.045, 0.10), rs.uniform(0.3, 1.0)) for q in at + rs.uniform(-0.1, 0.1, len(at)) if not (1.2 < abs(q) < 1.9)]
            m += urock.icicles(rs, L)
        nodes.append(dict(name="cornice" + e, mesh=[("M_ToySnow", stone.tidy(M.join(m)))]))
    save("cornice", nodes)


def fins():
    """fin_a, fin_b: the crest hangs over to -x, long along the way he rides"""
    out = []
    for name, seed, ln, h in (("fin_a", 5, 3.6, 0.72), ("fin_b", 6, 2.5, 1.02)):
        for e, n, k in (("", 40, 26), ("_LOD1", 16, 13)):
            u = np.linspace(0, 1, n + 1)
            H = h * np.sin(math.pi * u ** 0.62) ** 0.8 * (1 + 0.20 * noise(u * 5, 0.3, seed=seed)) * (1 - 0.07 * np.abs(noise(u * 17, 1.0, seed=seed + 5)))
            z, w = (u - 0.42) * ln, 0.55 + 0.75 * H
            X = np.stack([1.15 * w, 0.62 * w, 0.10 * w - 0.06, -0.24 * w, -0.265 * w, -0.19 * w, 0.02 * w, -0.40 * w])
            Y = np.stack([np.full(n + 1, -0.12), 0.42 * H, 0.92 * H, H, 0.94 * H, 0.80 * H, 0.30 * H, np.full(n + 1, -0.12)])
            P = curve(np.stack([X, Y, np.repeat(z[None], 8, 0) + 0.25 * Y], 2), k, 0.34)
            r = np.linspace(0, 7, k)[:, None]
            y = P[..., 1] / (H[None] + 1e-6)
            back, under = 1 - sst(2.2, 3.0, r), sst(4.4, 5.2, r) * (1 - sst(6.3, 7.0, r))
            rip = np.abs(np.sin(P[..., 2] * 5.2 + 3.0 * P[..., 1] + 1.3 * noise(P[..., 2] / 0.5, P[..., 1] / 0.4, seed=seed + 9)))      # ripples across its back
            lay = 0.5 + 0.5 * np.sin(y * 21 + 1.2 * noise(P[..., 2] / 0.8, 0.5, seed=seed + 11))                                       # thin layers where the wind has cut it
            P[..., 1] -= back * sst(0.4, 1.2, r) * 0.035 * (1 - rip)
            P[..., 0] += under * 0.05 * w[None] * lay
            c = [M.SNOW, M.SNOW, M.SNOW, M.SNOW, lerp(M.SNOW[None], hexl("#8FA6EC")[None], np.array([0.35]))[0], hexl("#8FA6EC"), hexl("#6F8AE0"), hexl("#C4D2F8")]
            Cc = np.stack([np.stack([np.interp(r[:, 0], np.arange(8), [q[a] for q in c]) for a in range(3)], 1)] * (n + 1), 1)
            Cc = Cc * (1 - 0.16 * under * lay)[..., None]
            m = thin(sheet(P, Cc, lambda P: P - np.stack([0.15 * w, 0.35 * H, z], 1)[None]), 640 if not e else 190, 48)
            out.append(dict(name=name + e, mesh=[("M_ToySnow", m)]))
    return out


def skirt(seed, fine=True):
    """the snow the wind has packed against a tooth: runs out into the slope"""
    n = 26 if fine else 12
    a = np.arange(n + 1) / n * 2 * math.pi
    far = 1.0 + 0.35 * noise(np.cos(a) * 1.4 + seed, np.sin(a) * 1.4, seed=seed)
    A = np.stack([np.stack([np.cos(a) * q * k, np.full(n + 1, y), np.sin(a) * q * k2 + z], 1) for q, k, k2, y, z in ((0.36, 0.85, 1.35, 0.30, 0.0), (0.52, 0.85, 1.35, 0.27, 0.02), (0.95 * far, 0.8, 1.35, 0.10, 0.10), (1.45 * far, 0.8, 1.45, -0.14, 0.25))])
    k = 7 if fine else 4
    P = curve(A, k, 0.3)
    P[..., 1] += 0.03 * noise(P[..., 0] / 0.3, P[..., 2] / 0.3, seed=seed + 2) * np.linspace(1, 0, k)[:, None]
    c = np.stack([lerp(hexl("#A9BCF0")[None], M.SNOW[None], np.array([q]))[0] for q in np.clip(np.linspace(0, 2.2, k), 0, 1)])
    return sheet(P, np.repeat(c[:, None], n + 1, 1), (0, 1, 0), close=True)
