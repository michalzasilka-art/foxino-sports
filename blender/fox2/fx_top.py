"""what sits on his head: the headband of the poster (white, two stripes; under the curl, in front of the ears' roots, round the back) and soft tufts at nape and crown.
Head coordinates: joint of the Head bone = 0, his height = 1, size of the podium head (fx_build scales it)."""
from fx_lib import *
PATH = [(0, .1700), (18, .1690), (36, .1655), (50, .1530), (64, .1300), (78, .1085), (92, .0915), (110, .0850), (140, .0860), (180, .0900)]; ZC = -.010
def skin_mask(V, F, uv, tex):
    """faces that are skin: not the curl"""
    c = uv.mean(1); q = tex[(c[:, 1] * 1024).astype(int) % 1024, (c[:, 0] * 1024).astype(int) % 1024].astype(float); m = V[F].mean(1); hair = (q[:, 0] > 170) & (q[:, 2] < 110) & (m[:, 1] > .160) & ~((abs(m[:, 0]) > .075) & (m[:, 2] < .042)); return ~hair
def cast(V, F, o, d):
    """first way out of the skin from o along d (many rays at once)"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e1, e2 = b - a, c - a; out = np.full(len(o), np.nan); fi = np.zeros(len(o), int)
    for i in range(len(o)):
        h = np.cross(d[i], e2); k = (e1 * h).sum(1); ok = abs(k) > 1e-12; k = np.where(ok, k, 1); s = o[i] - a; u = (s * h).sum(1) / k; q = np.cross(s, e1); v = (q @ d[i]) / k; t = (e2 * q).sum(1) / k; m = ok & (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (t > .03) & (k < 0)
        if m.any(): j = np.nonzero(m)[0]; j = j[np.argmin(t[j])]; out[i] = t[j]; fi[i] = j
    return out, fi
def headband(V, F, skin, n=34):
    if LOW[0]: n = 20
    F = F[skin]; th = np.linspace(0, 360, n, endpoint=False); fold = np.minimum(th, 360 - th); X = np.array(PATH, float); yy = np.interp(fold, X[:, 0], X[:, 1])
    for _ in range(2): yy = yy * .5 + (np.roll(yy, 1) + np.roll(yy, -1)) * .25
    R0 = .12; tx = np.radians(360 / n) * R0 * 2; ty = np.roll(yy, -1) - np.roll(yy, 1); l = np.hypot(tx, ty); px_, py = -ty / l, tx / l          # the band's width stands across its way
    prof = [(-.0122, -.0040, ''), (-.0122, .0036, 'band'), (-.0088, .0052, 'band'), (-.0044, .0058, 'bstripe'), (.0044, .0058, 'band'), (.0088, .0052, 'bstripe'), (.0122, .0036, 'band'), (.0122, -.0040, 'band')]
    if LOW[0]: prof = [(-.0122, -.0040, ''), (-.0088, .0050, 'band'), (-.0044, .0056, 'bstripe'), (.0044, .0056, 'band'), (.0088, .0050, 'bstripe'), (.0122, -.0040, 'band')]
    rows = {}
    for v in sorted({q[0] for q in prof}):
        t = np.radians(th) + px_ * v / R0; y = yy + py * v; d = np.stack([np.sin(t), 0 * t, np.cos(t)], 1); o = np.stack([0 * t, y, 0 * t + ZC], 1); r, _ = cast(V, F, o, d); bad = np.isnan(r)
        if bad.any(): r[bad] = np.interp(th[bad], th[~bad], r[~bad], period=360)
        rows[v] = (o, d, r)
    big = np.max([q[2] for q in rows.values()], 0); P, T, p = [], [], []
    for v, h, _ in prof:
        o, d, r = rows[v]; m = np.maximum(r, r * .55 + big * .45); m = np.maximum(m, (np.roll(m, 1) + np.roll(m, -1)) / 2); s = m
        for _ in range(2): s = s * .5 + (np.roll(s, 1) + np.roll(s, -1)) * .25
        s = np.maximum(s, m); P.append(o + d * (s + h)[:, None])
    P = np.concatenate(P)
    for k in range(len(prof) - 1):
        for i in range(n): a, b = k * n + i, k * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]; p += [prof[k + 1][2]] * 2
    T = np.array(T); return Mesh(P, normals(P, T), T, p)
LOCKS = [  # root (angle from the front, height), way of the tip along the skull (right, up), length, width, how far the tip stands off
    ((180, .030), (0., -1.), .088, .078, .040), ((150, .034), (.45, -1.), .080, .070, .036), ((-150, .034), (-.45, -1.), .080, .070, .036), ((168, .150), (.25, 1.), .084, .066, .050), ((-160, .138), (-.55, .85), .074, .060, .044)]
PR = [(0., .62, .30), (.22, 1.0, .75), (.48, .90, .95), (.74, .55, .70)]          # place, width, thickness: the outer side starts level with the fur and leaves it slowly
def tufts(V, F, uv, skin, n=7):
    PROF = PR[::2] if LOW[0] else PR; rows = len(PROF); n = 5 if LOW[0] else n
    """soft tufts: broad root under the skin, one clean point; the root takes the skull's shading, so no edge shows"""
    Fs = np.nonzero(skin)[0]; N = normals(V, F); P, T, U, NN = [], [], [], []
    def out(o, d): r, f = cast(V, F[Fs], o[None], d[None]); f = Fs[f[0]]; return r[0], f
    for (an, y), (rx, ry), L, w, off in LOCKS:
        a = np.radians(an); d = np.array([np.sin(a), 0, np.cos(a)]); o = np.array([0, y, ZC]); r, f = out(o, d); nn = unit(np.cross(V[F[f, 1]] - V[F[f, 0]], V[F[f, 2]] - V[F[f, 0]])); p0 = o + d * r; g = unit(np.array([np.cos(a), 0, -np.sin(a)]) * rx + np.array([0, ry, 0])); g = unit(g - nn * (g @ nn)); b = np.cross(g, nn); k0 = len(P); S, M = [], []
        for s in [q[0] for q in PROF] + [1.]:
            c = p0 + g * L * s; oo = np.array([0, np.clip(c[1], -.03, .19), ZC]); dd = c - oo; ln = np.linalg.norm(dd); r2, f2 = out(oo, dd / ln); q = oo + dd / ln * r2 if r2 == r2 else c
            if (q - c) @ nn < -.012: q = c - nn * .012
            S.append(q + nn * off * s ** 1.8); M.append(unit(np.cross(V[F[f2, 1]] - V[F[f2, 0]], V[F[f2, 2]] - V[F[f2, 0]])) if r2 == r2 else nn); U.append(uv[f].mean(0))
        S = np.array(S); q = []
        for i, (s, ww, tt) in enumerate(PROF):
            t = unit(S[i + 1] - S[max(i - 1, 0)]); m = unit(np.cross(b, t)); m = m * np.sign(m @ nn); h = w * .30 * tt
            for j in range(n): z = 2 * np.pi * j / n; P.append(S[i] - m * h + b * np.cos(z) * w / 2 * ww + m * np.sin(z) * h); q.append((M[i], max(0., 1 - s * 1.7)))
        P.append(S[-1]); q.append((nn, 0)); e = len(P) - 1; t = []
        for i in range(rows - 1):
            for j in range(n): x, z = k0 + i * n + j, k0 + i * n + (j + 1) % n; t += [(x, z, z + n), (x, z + n, x + n)]
        t += [(k0 + (rows - 1) * n + j, k0 + (rows - 1) * n + (j + 1) % n, e) for j in range(n)]; t = np.array(t); PP = np.array(P); c = PP[k0 + n:k0 + 2 * n].mean(0); f8 = PP[t[2 * n]]
        if np.cross(f8[1] - f8[0], f8[2] - f8[0]) @ (f8[0] - c) < 0: t = t[:, ::-1]
        T += t.tolist(); NN.append((k0, e, np.array(U[-rows - 1:]), q))
    P = np.array(P); T = np.array(T); Np = normals(P, T); uvp = np.zeros((len(P), 2))
    for k0, e, u, q in NN:
        for i in range(rows): uvp[k0 + i * n:k0 + (i + 1) * n] = u[i]
        uvp[e] = u[rows - 1]
        for i, (m, k) in enumerate(q): Np[k0 + i] = unit(Np[k0 + i] * (1 - k) + m * k)
    return Mesh(P, Np, T, ['head'] * len(T)), uvp[T]
