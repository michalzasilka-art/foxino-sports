"""Foxino's extra pieces on the board: open freestyle helmet (covers the goggles that are part of his shipped head), race goggles in front of the eyes, knee guards. The body itself stays byte for byte.
Everything is measured on the real head: rays from inside find the outermost skin, the shell lies over it. Pieces are rigid on one bone, places in the frame of the rest pose.
gear(fox) -> [(bone, Part)]; the lens is the Part with mat 'M_ToyGlass' (see-through)."""
from hr_pose import *
import hr_look as K
from hr_board import Part, C
COL = dict(shell='3A2392', shell2='FF7A1F', trim='1B1740', frame='1B1740', strap='FF7A1F', lens='FF9A2E', pad='241C5C', pad2='FF7A1F')
MID = np.array([0, .80, -.035])


def rays(V, F, o, d):
    """farthest hit of rays from o (one place or one per ray) in the directions d"""
    A, B, C_ = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e1, e2 = B - A, C_ - A; out = np.zeros(len(d)); o = np.broadcast_to(o, d.shape)
    for n, (p0, w) in enumerate(zip(o, d)): p = np.cross(w, e2); det = (e1 * p).sum(1); ok = np.abs(det) > 1e-14; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); t = p0 - A; u = (t * p).sum(1) * inv; q = np.cross(t, e1); v = (q @ w) * inv; k = (e2 * q).sum(1) * inv; h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (k > 0); out[n] = k[h].max() if h.any() else 0
    return out


def smooth_normals(V, F, sharp=None):
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); key = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel(); N = np.zeros((key.max() + 1, 3))
    for j in range(3): np.add.at(N, key[F[:, j]], g)
    N = N[key]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def split_x(V, N, F, cuts, tag):
    """cuts triangles at the planes n . p = d (cuts = [(n, d)]); tag(centre) -> colour per piece"""
    P, Q, T, Cc = [], [], [], []
    for f in F:
        polys = [np.hstack([V[f], N[f]])]
        for n_, d_ in cuts:
            nxt = []
            for p in polys:
                s = p[:, :3] @ n_ - d_
                for sg in (1, -1):
                    q = []
                    for i in range(len(p)):
                        a, b, sa, sb = p[i], p[(i + 1) % len(p)], s[i] * sg, s[(i + 1) % len(p)] * sg
                        if sa >= -1e-9: q.append(a)
                        if (sa > 1e-9 and sb < -1e-9) or (sa < -1e-9 and sb > 1e-9): q.append(a + (b - a) * (sa / (sa - sb)))
                    if len(q) > 2 and np.linalg.norm(np.cross(np.array(q)[1, :3] - np.array(q)[0, :3], np.array(q)[2, :3] - np.array(q)[0, :3])) > 1e-9: nxt.append(np.array(q))
            polys = nxt or polys
        for p in polys: b = len(P); P += list(p[:, :3]); Q += list(p[:, 3:]); T += [(b, b + i, b + i + 1) for i in range(1, len(p) - 1)]; Cc += [tag(p[:, :3].mean(0))] * len(p)
    N = np.array(Q); return np.array(P), N / np.linalg.norm(N, axis=1, keepdims=True), np.array(T), np.array(Cc)


def quads(a, b, n, close=True): return [t for i in range(n if close else n - 1) for t in ((a + i, a + (i + 1) % n, b + (i + 1) % n), (a + i, b + (i + 1) % n, b + i))]
def outward(V, F, c): g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m = ((V[F].mean(1) - c) * g).sum(1) < 0; return np.where(m[:, None], F[:, ::-1], F)

def whole(V, F, c): g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return F[:, ::-1] if ((V[F].mean(1) - c) * g).sum() < 0 else F      # the whole band turned at once: neighbours always agree


def helmet(V, F, nc=18, nr=6):
    hd = F[V[F][:, :, 1].min(1) > .60]; ear = (np.abs(V[hd][:, :, 0]).min(1) > .068) & (V[hd][:, :, 1].max(1) > .845); hd = hd[~ear]; az = np.arange(nc) * 2 * np.pi / nc
    rim = lambda a: np.interp(np.degrees(np.abs((a + np.pi) % (2 * np.pi) - np.pi)), [0, 30, 52, 72, 92, 115, 140, 180], [.806, .803, .795, .772, .748, .722, .700, .692])
    gaz, gel = np.meshgrid(np.radians(np.arange(0, 360, 7.5)), np.radians(np.arange(-45, 91, 7.5)), indexing='ij'); d = np.stack([np.sin(gaz) * np.cos(gel), np.sin(gel), np.cos(gaz) * np.cos(gel)], -1); M = rays(V, hd, MID, d.reshape(-1, 3)).reshape(gaz.shape); M[:, -1] = M[:, -1].max(); side = np.abs(np.sin(gaz)) > .5; raw = np.where(M < .06, .118, M)
    raw = np.where((gel < np.radians(-12)) & (np.cos(gaz) > .3), .13, raw)                              # (not the muzzle)
    G = raw.copy()
    for _ in range(6):                                                                   # a tight, smooth shell: never under the skin, no dents
        Z = np.maximum(G, raw); Z = (np.roll(Z, 1, 0) + 2 * Z + np.roll(Z, -1, 0)) / 4; Y = np.pad(Z, ((0, 0), (1, 1)), 'edge'); G = (Y[:, :-2] + 2 * Y[:, 1:-1] + Y[:, 2:]) / 4
    G = (G + np.roll(G[::-1], 1, 0)) / 2; top = np.roll(raw[::-1], 1, 0); need = np.maximum(raw, top); need = np.maximum.reduce([need, np.roll(need, 1, 0), np.roll(need, -1, 0)]); Y = np.pad(need, ((0, 0), (1, 1)), 'edge'); need = np.maximum.reduce([Y[:, :-2], Y[:, 1:-1], Y[:, 2:]])
    for _ in range(3): need = (np.roll(need, 1, 0) + 2 * need + np.roll(need, -1, 0)) / 4; Y = np.pad(need, ((0, 0), (1, 1)), 'edge'); need = (Y[:, :-2] + 2 * Y[:, 1:-1] + Y[:, 2:]) / 4
    G = np.maximum(G + .008, need + .004)
    def rad(a, e): x = (a % (2 * np.pi)) / np.radians(7.5); y = np.clip((e + np.radians(45)) / np.radians(7.5), 0, G.shape[1] - 1.001); i, j = int(x) % 48, int(y); u, v = x - int(x), y - j; k = (i + 1) % 48; return (G[i, j] * (1 - u) + G[k, j] * u) * (1 - v) + (G[i, j + 1] * (1 - u) + G[k, j + 1] * u) * v
    # columns: a pair runs over the crown from front to back (the stripe), the others spread evenly between them; no pole, so no pinch and no cuts
    P = []; half_n = nc // 2; W0, W1 = .034, .012
    for i in range(nr):
        el0 = (i + 1) / nr; cols = []
        for j in range(nc):
            sd = 1 if j < half_n else -1; k = j if j < half_n else nc - 1 - j; q0 = .13 * np.sin(np.pi / 2 * min(1, el0 ** .94 * 1.15)); a0 = np.arcsin(np.clip((W0 - .006 * (1 - el0)) / q0, 0, .9)); a1 = np.pi - np.arcsin(np.clip(W1 / q0, 0, .9)); cols.append(sd * (a0 + (a1 - a0) * k / (half_n - 1)))
        for a in cols:
            e0 = 0.
            for _ in range(8): e0 = np.arcsin(np.clip((rim(a) - MID[1]) / rad(a, e0), -1, 1))
            e = np.pi / 2 + (e0 - np.pi / 2) * el0 ** .94; q = rad(a, e); P.append(MID + q * np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]))
    P = np.array(P); F_ = [(0, nc - 1, half_n), (0, half_n, half_n - 1)] + [(0, i, i + 1) for i in range(1, half_n - 1)] + [(nc - 1, nc - 1 - i, nc - 2 - i) for i in range(1, half_n - 1)]
    for i in range(nr - 1): F_ += quads(i * nc, (i + 1) * nc, nc)
    F_ = outward(P, np.array(F_), MID); skin = np.unique(V[hd].reshape(-1, 3), axis=0); skin = skin[skin[:, 1] > np.array([rim(np.arctan2(*(v - MID)[[0, 2]])) for v in skin]) - .004]; skin = skin[(skin[:, 2] > .012) | ((np.linalg.norm(skin - MID, axis=1) < .150) & (skin[:, 1] > .735))]; skin = np.vstack([skin, skin * [-1, 1, 1]]); dv = skin - MID; ln = np.linalg.norm(dv, axis=1); dv = dv / ln[:, None]; u = (P - MID); u /= np.linalg.norm(u, axis=1, keepdims=True); 
    for _ in range(12):                                                                  # what still looks out pushes the shell away, softly and on both sides
        t = rays(P, F_, MID, dv); gap = ln + .005 - t; gap[t <= 0] = 0; bad = gap > 0
        if not bad.any(): break
        near = (u @ dv[bad].T); amt = (np.exp(-(1 - near) / .030) * gap[bad]).max(1); P = P + u * (amt * 1.05)[:, None]; q_ = np.linalg.norm(P - MID, axis=1); w_ = np.exp(-(1 - np.clip(u @ u.T, -1, 1)) / .012); P = MID + u * (.5 * q_ + .5 * (w_ @ q_) / w_.sum(1))[:, None]
    # small islands of the old gear and hair that still look out (not the ears): push the shell over them too
    allh = F[V[F][:, :, 1].min(1) > .60]; uq, iv = np.unique(np.round(V[allh].reshape(-1, 3), 5), axis=0, return_inverse=True); tri = iv.reshape(-1, 3); dq = uq - MID; lq = np.linalg.norm(dq, axis=1); dq = dq / lq[:, None]; rimy = np.array([rim(np.arctan2(v[0], v[2])) for v in dq])
    for _ in range(14):
        t = rays(P, F_, MID, dq); gap = np.where((t > 0) & (uq[:, 1] > rimy - .008), lq + .003 - t, 0); out_ = gap > 0; lab = np.arange(len(uq)); E_ = tri[out_[tri].sum(1) >= 1]
        while True:
            m_ = lab.copy(); q_ = np.where(out_[E_], lab[E_], 1 << 30).min(1)
            for c_ in range(3): np.minimum.at(m_, E_[:, c_][out_[E_[:, c_]]], q_[out_[E_[:, c_]]])
            if (m_ == lab).all(): break
            lab = m_
        big = {l for l in np.unique(lab[out_]) if gap[lab == l].max() > .022}; bad = out_ & ~np.isin(lab, list(big))
        if not bad.any(): break
        near = u @ dq[bad].T; P = P + u * ((np.exp(-(1 - near) / .012) * (gap[bad] + .001)).max(1))[:, None]
    s_bad = int(bad.sum())
    if s_bad: print('helmet: still looking out', s_bad, np.round(uq[bad][:6], 3))
    SF = F_.copy(); N = smooth_normals(P, F_); c1, c2 = C(COL['shell']), C(COL['shell2']); mid2 = {0, nc - 1}; st = lambda f: all((v % nc) in mid2 for v in f) or set(f) <= {0, nc - 1, half_n, half_n - 1}; vv, nn, ff, cc = [], [], [], []
    for tag, c in ((True, c2), (False, c1)): g_ = np.array([f for f in F_ if st(set(int(x) for x in f)) == tag]); u_, inv_ = np.unique(g_, return_inverse=True); ff.append(inv_.reshape(-1, 3) + sum(map(len, vv))); vv.append(P[u_]); nn.append(N[u_]); cc.append(np.tile(c, (len(u_), 1)))
    parts = [Part('shell', np.vstack(vv), np.vstack(nn), np.vstack(ff), np.vstack(cc), 'M_ToyShiny', 'Head', .38)]
    # the rim: a thick rubber edge that closes the shell towards the head
    R = P[(nr - 1) * nc:nr * nc]; out = (R - MID) * [1, 0, 1]; out /= np.linalg.norm(out, axis=1, keepdims=True); rings = [R, R + out * .003 - [0, .010, 0], R - out * .018 - [0, .010, 0]]; W = np.vstack(rings); F_ = np.array(sum((quads(i * nc, (i + 1) * nc, nc) for i in range(2)), [])); F_ = whole(W, F_, W.mean(0) + [0, .02, 0]); parts.append(Part('rim', W, smooth_normals(W, F_), F_, np.tile(C(COL['trim']), (len(W), 1)), 'M_Toy', 'Head', .25)); return parts, lambda a, e: max(rays(P, SF, MID, np.array([[np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]]))[0], rad(a, e) * .9)


EDGE = [(0, .036), (28, .045), (49, .046), (62, .032), (66, .003), (57, -.032), (36, -.046), (17, -.040), (0, -.012)]      # half of the outline round the eyes: angle, height over the middle; the other half is its mirror
def goggles(V, F, helm, y0=.7545, width=.0125):
    hd = F[V[F][:, :, 1].min(1) > .60]; at = lambda a, y, q: np.array([np.sin(np.radians(a)) * q, y, MID[2] + np.cos(np.radians(a)) * q]); hor = lambda a, y: rays(V, hd, np.array([0, y, MID[2]]), np.array([[np.sin(np.radians(a)), 0, np.cos(np.radians(a))]]))[0]
    ang = np.arange(-75, 76, 5.); H = np.array([[hor(a, y0 + h) for h in np.linspace(-.036, .036, 7)] for a in ang]); H[np.abs(ang) < 16] = H[np.abs(ang) < 16][:, 3:].max(1)[:, None]; m = H.max(1); m = np.maximum(m, m[::-1]); m = np.array([m[max(i - 1, 0):i + 2].max() for i in range(len(m))]); m = np.convolve(np.pad(m, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid'); pane = lambda a: np.interp(a, ang, m) + .008
    O = EDGE + [(-a, h) for a, h in EDGE[-2:0:-1]]; n = len(O); inn = []; k = np.pi / 180 * .14
    for i, (a, h) in enumerate(O): p, s, t = (np.array([x * k, y]) for x, y in (O[i - 1], O[i], O[(i + 1) % n])); d = t - p; d /= np.linalg.norm(d); s = s + np.array([d[1], -d[0]]) * width; inn.append((s[0] / k, s[1]))
    A = np.array([at(a, y0 + h, pane(a) + .004) for a, h in O]); M = np.array([at(a, y0 + h, pane(a) + .010) for a, h in [((x + 2 * u) / 3, (y + 2 * v) / 3) for (x, y), (u, v) in zip(inn, O)]]); B = np.array([at(a, y0 + h, pane(a) + .004) for a, h in inn]); S = np.array([at(a, y0 + h, max(min(hor(a, y0 + h) - .006, pane(a) - .004), .06)) for a, h in O]); I = np.array([at(a, y0 + h, max(min(hor(a, y0 + h) - .004, pane(a) - .004), .06)) for a, h in inn]); W = np.vstack([S, A, B, I]); F_ = np.array(quads(0, n, n) + quads(n, 2 * n, n)); Fi = np.array(quads(2 * n, 3 * n, n)); g = np.cross(W[F_[:, 1]] - W[F_[:, 0]], W[F_[:, 2]] - W[F_[:, 0]])
    mid = at(0, y0, 0) + [0, 0, .05]; m0 = F_.min(1) >= n; fl = np.where(m0, (g * (W[F_].mean(1) - np.array([0, y0, MID[2]]))).sum(1) < 0, (g * (W[F_].mean(1) - (W[F_].mean(1) * 0 + S.mean(0)))).sum(1) < 0); F_ = np.where(fl[:, None], F_[:, ::-1], F_); gi = np.cross(W[Fi[:, 1]] - W[Fi[:, 0]], W[Fi[:, 2]] - W[Fi[:, 0]]); Fi = np.where(((gi * (W[Fi].mean(1) - W[2 * n:].mean(0))).sum(1) > 0)[:, None], Fi[:, ::-1], Fi); F_ = np.vstack([F_, Fi]); parts = [Part('frame', W, smooth_normals(W, F_), F_, np.tile(C(COL['frame']), (len(W), 1)), 'M_Toy', 'Head', .3)]
    kt_ = int(np.argmax([a for a, h in EDGE])); T_ = np.array(sorted([inn[i] for i in range(kt_ + 1)] + [inn[i] for i in range(n - kt_, n)])); B_ = np.array(sorted([inn[i] for i in range(kt_, len(EDGE))] + [inn[i] for i in range(len(EDGE), n - kt_ + 1)])); cols = np.linspace(max(T_[0, 0], B_[0, 0]), min(T_[-1, 0], B_[-1, 0]), 9); L = []
    for c in cols: L += [at(c, y0 + np.interp(c, *T_.T), pane(c) + .003), at(c, y0 + np.interp(c, *B_.T), pane(c) + .003)]
    L = np.array(L); F_ = np.array([t for i in range(8) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]); F_ = whole(L, F_[np.linalg.norm(np.cross(L[F_[:, 1]] - L[F_[:, 0]], L[F_[:, 2]] - L[F_[:, 0]]), axis=1) > 1e-7], np.array([0, y0, MID[2]])); parts.append(Part('pane', L, smooth_normals(L, F_), F_, np.tile(C(COL['lens']), (len(L), 1)), 'M_ToyGlass', 'Head', .9))
    # the strap goes round the OUTSIDE of the helmet
    S_ = np.linspace(66, 294, 15); hh = .017; ys = lambda a: y0 + .010 + .030 * np.sin(np.pi * (a - 66) / 228); W = []
    for a in S_:
        for h, o in ((-hh, .0035), (0, .0115), (hh, .0035)):
            y = ys(a) + h; e = np.arcsin(np.clip((y - MID[1]) / .15, -1, 1)); q = helm(np.radians(a), e); t = np.clip(min(a - 66, 294 - a) / 16, 0, 1); q = q * np.cos(e) * t + (pane(66) - .006) * (1 - t) if t < 1 else q * np.cos(e); W.append(at(a, y, q + o))
    W = np.array(W); F_ = outward(W, np.array([t for i in range(14) for j in range(2) for t in ((3 * i + j, 3 * i + j + 1, 3 * i + j + 4), (3 * i + j, 3 * i + j + 4, 3 * i + j + 3))]), MID); N = smooth_normals(W, F_); parts.append(Part('strap', W, N, F_, np.tile(C(COL['strap']), (len(W), 1)), 'M_Toy', 'Head', .12)); return parts


def knee(side, P0):
    """a hard cap in front of the knee, fixed to the thigh; also covers the four small buckles that hang on the thigh bone in the shipped file"""
    sg = 1 if side == 'Left' else -1; j = P0; c = j + [sg * .020, -.030, .034]; nu, nv = 8, 3; W, Cc = [], []; ex = unit([1, 0, -sg * .35]); ez = unit([sg * .35, .10, 1]); ey = np.cross(ez, ex); a, b, h = .050, .058, .034
    for i in range(nv + 1):
        t = np.pi / 2 * i / nv; q, z = np.sin(t) ** .85, np.cos(t) ** .9
        for u in np.arange(nu) * 2 * np.pi / nu: W.append(c + ex * a * q * np.cos(u) + ey * b * q * np.sin(u) + ez * (h * z - .012)); Cc.append(C(COL['pad2'] if i < 1 else COL['pad']))
    W = np.array(W); F_ = np.array(sum((quads(i * nu, (i + 1) * nu, nu) for i in range(nv)), [])); g = np.cross(W[F_[:, 1]] - W[F_[:, 0]], W[F_[:, 2]] - W[F_[:, 0]]); F_ = F_[np.linalg.norm(g, axis=1) > 1e-9]; F_ = outward(W, F_, c - ez * .05); N = smooth_normals(W, F_); P, Q, T, K_ = [], [], [], []
    for f in F_: b_ = len(P); P += list(W[f]); Q += list(N[f]); T.append((b_, b_ + 1, b_ + 2)); K_ += [C(COL['pad2'] if max(f) < 2 * nu else COL['pad'])] * 3
    return Part('knee' + side[0], P, Q, T, K_, 'M_Toy', side + 'UpLeg', .3)


def gear(fox):
    r = fox.r; V, N, F = next((V, N, F) for i, k, V, N, F in r.skin(r.T0, r.R0) if i == fox.body); h, rad = helmet(V, F); out = [('Head', p) for p in h] + [('Head', p) for p in goggles(V, F, rad)]
    for side in ('Left', 'Right'): out.append((side + 'UpLeg', knee(side, fox.p.P0[r.ix[side + 'Leg']])))
    return out
