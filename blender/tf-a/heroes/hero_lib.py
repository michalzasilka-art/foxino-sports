"""Tools of the fine heroes (numpy only): every surface is a function, so its light comes from the form itself and not from its few corners.
Units of sports/models/rob2: +y up, he looks to +z, L = his left = +x."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from bip_lib import Mesh, join, unit, rot, A, X3, Y3, Z3, tube as rod, shade
PI, S, C, rad = np.pi, np.sin, np.cos, np.radians
pw = lambda v, e: np.sign(v) * np.abs(v) ** e


def curve(K, m=24):
    """a smooth line through the points K (centripetal, no overshoot at narrow places), m pieces between two of them"""
    K = np.asarray(K, float); P = np.vstack([2 * K[0] - K[1], K, 2 * K[-1] - K[-2]]); t = np.linspace(0, 1, m + 1)[:-1, None]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; a, b, c = [max(np.linalg.norm(q), 1e-9) ** .5 for q in (p1 - p0, p2 - p1, p3 - p2)]; m1 = (p2 - p1) + b * ((p1 - p0) / a - (p2 - p0) / (a + b)); m2 = (p2 - p1) + b * ((p3 - p2) / c - (p3 - p1) / (b + c))
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * p1 + (t ** 3 - 2 * t ** 2 + t) * m1 + (3 * t ** 2 - 2 * t ** 3) * p2 + (t ** 3 - t ** 2) * m2)
    return np.vstack(out + [K[-1:]])
def pick(L, n):
    """L = dense lines; the n pieces in all that keep their form best -> the chosen places of every line"""
    I = [[0, len(d) - 1] for d in L]
    while sum(len(i) - 1 for i in I) < n:
        best = (0, None, None)
        for k, d in enumerate(L):
            for a, b in zip(I[k], I[k][1:]):
                if b - a < 2: continue
                q = d[a + 1:b] - d[a]; e = d[b] - d[a]; l = np.linalg.norm(e); h = np.abs(q[:, 0] * e[1] - q[:, 1] * e[0]) / l if l > 1e-9 else np.linalg.norm(q, axis=1); j = int(np.argmax(h))
                if h[j] > best[0]: best = (h[j], k, a + 1 + j)
        if best[1] is None: break
        I[best[1]] = sorted(I[best[1]] + [best[2]])
    return I


def sheet(f, a, segs, closed=True):
    """f(a, q) = points (n, 3) for all angles a at the place q; segs = [(material, places, ways along)]. Normals by small steps on the form"""
    out = []; sg = None
    for mat, Q, T in segs:
        P, N = [], []; h = 1e-3
        for q, t in zip(Q, T):
            p = f(a, q); g = lambda q: np.cross(f(a + h, q) - f(a - h, q), f(a, q + t * h) - f(a, q - t * h))
            if np.ptp(p, axis=0).max() < 1e-6: n = unit((unit(g(q + t * .02)) if np.ptp(f(a, q + t * .02), axis=0).max() > np.ptp(f(a, q - t * .02), axis=0).max() * .999 else unit(g(q - t * .02))).mean(0))[None]; p = p[:1]
            else: n = unit(g(q))
            P.append(p); N.append(n)
        n = len(a); V, M, F, at = np.vstack(P), np.vstack(N), [], np.cumsum([0] + [len(p) for p in P])
        for i in range(len(P) - 1):
            x, y = P[i], P[i + 1]
            for j in range(n if closed else n - 1):
                k = (j + 1) % n
                if len(x) == 1: F.append((at[i], at[i + 1] + k, at[i + 1] + j)); continue
                if len(y) == 1: F.append((at[i] + j, at[i] + k, at[i + 1])); continue
                q = at[i] + j, at[i] + k, at[i + 1] + k, at[i + 1] + j; d, e = np.linalg.norm(x[k] - y[j]), np.linalg.norm(x[j] - y[k]); F += [(q[0], q[1], q[3]), (q[1], q[2], q[3])] if d < e - 1e-7 or (abs(d - e) <= 1e-7 and j * 2 < n) else [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        out.append((Mesh(V, M, F, mat), T))
    return join([m for m, _ in out])
def right(m, out):
    """faces and their light look the same way, and that way is outward: out(points) = roughly the way out"""
    m = m.clean(); g = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]]); c = m.V[m.F].mean(1); o = out(c)
    if (g * o).sum() < 0: m.F = m.F[:, ::-1]; g = -g
    n = m.N[m.F].mean(1)
    if (n * g).sum() < 0: m.N = -m.N
    return m


def profile(K, bands=(), rows=6, lod=0, mats="shell"):
    """a turned form as pieces: K = its line [(radius, height)] (or several lines [(material, K), …]), bands = [(height, width, how far it stands out)] = lines of light that are PART of the skin (nothing lies on top of anything)"""
    L = K if isinstance(K[0][0], str) else [(mats, K)]; cut, line = [], []
    for mat, k in L:
        D = curve(k); at = 0
        for y, w, b in bands:
            i, j = [next((q for q in range(at, len(D) - 1) if (D[q, 1] - v) * (D[q + 1, 1] - v) <= 0), None) for v in (y - w / 2, y + w / 2)]
            if i is None or j is None or j <= i: continue
            cut.append((mat, D[at:i + 1])); t = unit(D[j] - D[i]); n = A(t[1], -t[0]) * b; p, q = D[i], D[j]; cut.append(("line", np.array([p, p + n + (q - p) * .22, q + n - (q - p) * .22, q] if lod == 0 else [p, (p + q) / 2 + n, q] if lod == 1 else [p, q]))); at = j
        cut.append((mat, D[at:]))
    big = [d for m, d in cut if m != "line"]; I = iter(pick(big, rows)); segs = []
    for m, d in cut:
        if m == "line": segs.append((m, d, np.gradient(d, axis=0) if len(d) > 2 else np.array([d[1] - d[0]] * 2)))
        else: i = next(I); segs.append((m, d[i], np.gradient(d, axis=0)[i]))
    return segs
def turned(segs, n, at=(0, 0, 0), k=(1, 1, 1), e=2.0, warp=None, R=None, phase=0.0):
    """e = 2 round, 3 = a soft box; warp = a function that bends the finished form"""
    def f(a, q):
        s, c = S(a), C(a); g = (np.abs(s) ** e + np.abs(c) ** e) ** (-1 / e); p = np.stack([q[0] * s * g * k[0], np.full(len(a), q[1] * k[1]), q[0] * c * g * k[2]], 1)
        p = warp(p) if warp else p; return (p @ R.T if R is not None else p) + np.asarray(at, float)
    m = sheet(f, (np.arange(n) + phase) * 2 * PI / n, segs); D = np.vstack([np.asarray(s[1]) for s in segs]); mid = f(np.arange(8) * PI / 4, A(0, D[:, 1].mean())).mean(0); return right(m, lambda c: c - mid)


def rays(n=36): q = np.arange(n) + .5; r, f = np.sqrt(q / n), q * 2.39996; return np.c_[r * np.cos(f), r * np.sin(f), np.sqrt(1 - q / n)]
def shadow(V, N, T, far=.13, n=36):
    """how open the sky is over every point: 1 = free"""
    a, b, c = T; e1, e2 = b - a, c - a; out = np.ones(len(V)); t1 = unit(np.cross(N, np.where(abs(N[:, 1:2]) < .9, Y3, X3))); t2 = np.cross(N, t1); O = V + N * .003; mid = (a + b + c) / 3; rad_ = np.sqrt(((np.stack([a, b, c]) - mid) ** 2).sum(2)).max(0)
    for k in range(0, len(V), 24):
        s = slice(k, k + 24); o = O[s]; m = o.mean(0); w = np.linalg.norm(o - m, axis=1).max(); near = np.linalg.norm(mid - m, axis=1) < far + w + rad_
        if not near.any(): continue
        E1, E2, P = e1[near], e2[near], a[near]; h_ = np.zeros((len(o), n))
        for j, q in enumerate(rays(n)):
            d = q[0] * t1[s] + q[1] * t2[s] + q[2] * N[s]; h = np.cross(d[:, None], E2[None]); det = (E1[None] * h).sum(2); det = np.where(abs(det) < 1e-14, 1e-14, det); z = o[:, None] - P[None]; u = (z * h).sum(2) / det; x = np.cross(z, E1[None]); v = (x * d[:, None]).sum(2) / det; t = (E2[None] * x).sum(2) / det
            ok = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 1e-6) & (t < far); h_[:, j] = np.where(ok, 1 - t / far, 0).max(1)
        out[s] = 1 - h_.mean(1)
    return out
