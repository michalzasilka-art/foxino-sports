"""ULTRA rivals, what they carry: goggles with a round lens and a strap, a soft neck tube (Bruno, Holly), high snow shafts with a cuff and a buckle (Bruno, Holly), bindings with two straps, the board.
Places, sizes and colours are those of today's riders (blender/hp3-riders/hr_rival.py and hr_board.py), so that nobody sees the change to the light model in the distance.
gear(who, V, F, r) -> [(Mesh, bone, {part: (colour, shiny)})] in the rest pose of the rider file (board: frame of the joint Board, that is the same)"""
import numpy as np, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'hp3-riders')]
from ru_lib import *
import hr_board as BD, hr_rival as HV
from hr_rig import qrot, qmul, qinv
from hr_gear import rays
NAVY, DARK = '1B1740', '23273A'
MORE = dict(rob=dict(acc='2E9BE0', acc2='FFB42E', lens2='FFE07A', lens0='E8751A', strap2='FFB42E', line='F4F7FF', stripe='FFB42E'), bear=dict(acc='FFC928', acc2='3FA84E', lens2='FFE27A', lens0='F08A1C', strap2='2B3A2E', line='F4F7FF', stripe='F07B22'), hare=dict(acc='FF5FA2', acc2='3BB4F2', lens2='FFC2DE', lens0='E8408F', strap2='F4F7FF', line='F4F7FF', stripe='3BB4F2'))
circ = lambda n: 2 * np.pi * np.arange(n) / n


def goggles(who, V, F, P0, nk):
    y0, hh, A0, lens, frame, strap = HV.EYES[who]; M = MORE[who]; hd = F[V[F][:, :, 1].min(1) > y0 - .16]; mz = P0['Head'][2]; O_ = lambda y: np.array([0, y, mz]); dr = lambda a: np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); hor = lambda a, y: max(0, rays(V, hd, O_(y), np.array([dr(a)]))[0])
    ang = np.linspace(-A0 - 4, A0 + 4, 23); m = np.array([max(hor(a, y0 + h) for h in np.linspace(-hh * (0 if abs(a) < 24 else 1), hh, 5)) for a in ang]); m = np.maximum(m, m[::-1])
    for _ in range(3): m = np.maximum(m, np.convolve(np.pad(m, 1, 'edge'), [.25, .5, .25], 'valid'))
    for _ in range(3): m = np.convolve(np.pad(m, 1, 'edge'), [.25, .5, .25], 'valid')
    R_ = lambda a: np.interp(a, ang, m); at = lambda a, y, d: np.array([dr(x) * (R_(x) + e) + [0, yy, mz] for x, yy, e in np.broadcast(a, y, d)])
    n = 40; t = circ(n); ex = 2 / 3.6; u = np.sign(np.cos(t)) * abs(np.cos(t)) ** ex; v = np.sign(np.sin(t)) * abs(np.sin(t)) ** ex; H = hh * 1.05; aw = A0 * np.pi / 180 * R_(0) * 1.02; k = 180 / np.pi / R_(0)
    notch = 0 if who == 'rob' else .30          # room for the nose
    def ring(ins, d, squeeze=None):
        w, h = aw - ins, H - ins; x, y = u * w, v * h; low = np.clip(-v, 0, 1); y = y + notch * hh * np.exp(-(x / (.20 * aw)) ** 2) * low; e = 1 - .16 * (abs(x) / aw) ** 3; y = y * e
        if squeeze is not None: x, y = x * squeeze[0], y * squeeze[1] + (.10 * notch * hh if notch else 0) * (1 - squeeze[1])
        return at(x * k, y0 + y, d)
    fr = loft([ring(.004, -.020), ring(.0002, -.004), ring(0, .0060), ring(.0022, .0100), ring(.0062, .0112), ring(.0088, .0088)], ['goggle', 'goggle', 'rim', 'rim', 'goggle']); le = loft([ring(.0084, .0090), ring(.0150, .0118), ring(.0150, .0138, (.93, .45)), ring(.0150, .0142, (.88, 0))], 'lens'); L = [(fr, 'Head'), (le, 'Head')]
    for q in (fr, le): outw(q, np.array([0, y0, mz]))
    # the strap: round the head just under helmet and ears, over the hollows
    st = np.radians(np.linspace(A0 - 5, 360 - A0 + 5, 25)); y = y0; q = np.array([max(hor(np.degrees(a), y + h) for h in (-.016, -.006, .006, .016)) for a in st]); q = np.minimum(q, q[::-1])          # (the plait at Holly's right side does not count)
    for _ in range(14): w = q.copy(); w[1:-1] = np.maximum(w[1:-1], (q[:-2] + q[2:]) / 2 * .999); q = w
    q = q + .0045; q[0] = q[-1] = R_(A0 - 5) + .0015; q[1] = max(q[1], (q[0] + q[2]) / 2); q[-2] = max(q[-2], (q[-1] + q[-3]) / 2); P = np.stack([np.sin(st) * q, np.full(len(st), y), mz + np.cos(st) * q], 1); d = np.gradient(P, axis=0); N = unit(np.cross(Y3, d)); N *= np.sign((N * (P - [0, y, mz])).sum(1))[:, None]
    L.append((ribbon(P, N, Y3, .0155, [(-1, -.004), (-1, .0022), (-.84, .0036), (.84, .0036), (1, .0022), (1, -.004)], 'strapg', caps=False), 'Head')); L.append((ribbon(P, N, Y3, .0052, [(-1, .0034), (-.7, .0046), (.7, .0046), (1, .0034)], 'stripeg', caps=False), 'Head'))
    for i in (2, -3): t_ = unit(P[i + 1] - P[i - 1]); L.append((box(P[i] + N[i] * .0040, (t_, Y3, N[i]), (.0068, .0192, .0040), .0016, 'goggle'), 'Head'))
    lo, hi = y0 - H, y0 + H
    def shade(p): f = np.clip((p[:, 1] - lo) / (hi - lo), 0, 1); c = hx(M['lens0']) * (1 - ss(0, .55, f))[:, None] + hx(lens) * ss(0, .55, f)[:, None]; c = c * (1 - ss(.5, 1, f))[:, None] + hx(M['lens2']) * ss(.5, 1, f)[:, None]; s = p[:, 0] * .9 + (p[:, 1] - y0) * .9; g = (ss(.030, .040, s) * ss(.062, .052, s) + ss(.069, .074, s) * ss(.084, .079, s)); return c * (1 - .38 * g[:, None]) + hx('FFFFFF') * .38 * g[:, None]
    return L, dict(goggle=(frame, 1), rim=(frame if who != 'rob' else '2A2560', 1), lens=(shade, 1), strapg=(strap, 0), stripeg=(M['strap2'], 0))


def outw(m, c):
    """faces and normals look away from c"""
    g = np.cross(m.v[m.t[:, 1]] - m.v[m.t[:, 0]], m.v[m.t[:, 2]] - m.v[m.t[:, 0]])
    if (g * (m.v[m.t].mean(1) - c)).sum() < 0: m.t = m.t[:, ::-1]; m.n = -m.n
    return m
hx = lambda h: BD.C(h)


def tube(who, V, F, P0):
    if not HV.WARM[who]: return [], {}
    c, off = HV.WARM[who]; nk = P0['Neck']; yy = nk[1]; n = 26; az = np.arange(n) * 360. / n; tr = F[(V[F][:, :, 1].max(1) > yy - .06) & (V[F][:, :, 1].min(1) < yy + .07)]; dr = lambda a: np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))]); raw = {}
    def rad(y):
        if y not in raw:
            q = np.array([min(max(0, rays(V, tr, np.array([nk[0], y, nk[2]]), np.array([dr(a)]))[0]), .115) for a in az])
            for _ in range(2): q = np.maximum(q, q * .5 + (np.roll(q, 1) + np.roll(q, -1)) * .25)
            raw[y] = q
        return raw[y]
    prof = [(-.0235, .000, 0), (-.0220, off + .0060, .3), (-.0140, off + .0125, 1), (-.0040, off + .0105, -1), (.0050, off + .0140, .8), (.0165, off + .0125, .3), (.0260, off + .0060, 0), (.0275, -.004, 0)]; base = np.max([rad(yy + d) for d in (-.012, .0, .014)], 0) * .5 + rad(yy + .0) * .5
    rows = [np.array([[nk[0], yy + dy - .012 * np.cos(np.radians(a)) + .0022 * w * np.sin(np.radians(a * 2 + 40)), nk[2]] + dr(a) * (max(base[i], rad(yy + round(dy * 200) / 200)[i] * .98) + o + .0016 * w * np.sin(np.radians(a * 5 + 90 * j))) for i, a in enumerate(az)]) for j, (dy, o, w) in enumerate(prof)]
    m = loft(rows, 'warm'); outw(m, m.v.mean(0)); return [(m, ('Neck', 'Spine2', lambda v: .55 * (1 - ss(yy - .030, yy + .020, v[:, 1]))))], dict(warm=(c, 0))


def shafts(who, V, F, P0):
    if not HV.CUFF[who]: return [], {}
    c, c2 = HV.CUFF[who]; L = []
    for side, sg in (('Left', 1), ('Right', -1)):
        a, kn = P0[side + 'Foot'], P0[side + 'Leg']; d = kn - a; n = 14; mid = V[F].mean(1); tr = F[(np.abs(mid[:, 0] - a[0]) < .08) & (mid[:, 1] < kn[1] + .03)]; t = circ(n); D = np.stack([np.sin(t), 0 * t, np.cos(t)], 1)
        def q(u): r = np.minimum([max(0, rays(V, tr, a + d * u, D[i:i + 1])[0]) for i in range(n)], .060); r = np.maximum(r, r.mean() * .92); return r * .4 + (np.roll(r, 1) + np.roll(r, -1)) * .3
        rad = {u: q(u) for u in (-.12, .05, .30, .62)}; I = lambda u: np.array([np.interp(u, sorted(rad), [rad[k][i] for k in sorted(rad)]) for i in range(n)])
        ln = np.linalg.norm(d); prof = [(-.15, .0020, 0), (-.10, .0085, 0), (.03, .0118, 1), (.20, .0112, -1), (.38, .0125, .5), (.55, .0128, 0)]; rows = [a + d * u + D * (I(u) + o + .0009 * w * np.sin(t * 4 + 2 * j))[:, None] for j, (u, o, w) in enumerate(prof)]; R = I(.62)
        cuff = [a + d * u + D * (R + o)[:, None] for u, o in ((.55, .0100), (.560, .0168), (.64, .0180), (.710, .0140), (.700, .0060))]; m = loft(rows, 'shaft'); outw(m, a + d * .3); k = loft(cuff, 'cuff'); top = loft([cuff[-1], a + d * .66 + (cuff[-1] - cuff[-1].mean(0)) * .30], 'inside'); outw(k, a + d * .6); L += [(m, (side + 'Leg', side + 'Foot', lambda v, a=a, d=d: .92 * (1 - ss(-.12, .46, (v - a) @ d / (d @ d))))), (k, side + 'Leg')]          # (its lower end goes with the shoe)
        g = np.cross(top.v[top.t[:, 1]] - top.v[top.t[:, 0]], top.v[top.t[:, 2]] - top.v[top.t[:, 0]])
        if (g @ d).sum() < 0: top.t = top.t[:, ::-1]; top.n = -top.n
        L.append((top, side + 'Leg'))
        # one strap round the shaft with a small buckle outside
        tt = circ(14); D2 = np.stack([np.sin(tt), 0 * tt, np.cos(tt)], 1); r2 = np.interp(tt, np.r_[t, 2 * np.pi], np.r_[I(.36), I(.36)[0]]) + .0118; P = a + d * .36 + D2 * r2[:, None]; b = ribbon(P, D2, d, .0062, [(-1, -.0015), (-.8, .0026), (.8, .0026), (1, -.0015)], 'strapd', loop=True); outw(b, a + d * .36); L.append((b, side + 'Leg')); i = 2 if sg > 0 else 12; L.append((box(P[i] + D2[i] * .0038, (unit(np.cross(d, D2[i])), d, D2[i]), (.0092, .0088, .0026), .0014, 'buckle'), side + 'Leg'))
    return L, dict(shaft=(c, 0), cuff=(c2, 0), inside=(NAVY, 0), strapd=(c2 if who == 'hare' else '55A05A', 0), buckle=('C9D3E6', 1))


def bindings(who, shoes, F, P0, Q0, boots, k):
    """shoes: the body with its shoes as they are while he rides, seen from the left and from the right foot. Rob's soft boots change their shape there, so his straps lie on that shape; then carried to the place on the board where the game puts the shoe (extras.boots of the joint Board)"""
    L = []; M = MORE[who]
    for side, sg, bt in (('Left', 1, boots[0]), ('Right', -1, boots[1])):
        V1, V = shoes[side]; p0, an = P0[side + 'Foot'], np.array(bt[:3]); q = qmul(np.array(bt[3:]), qinv(Q0[side + 'Foot'])); to = lambda p: qrot(q, np.atleast_2d(p) - p0) + an; s = V[(np.abs(V[:, 0] - p0[0]) < .125) & (V[:, 1] < p0[1] + .03) & ((V[:, 0] > 0) == (sg > 0))]; f = (V, F[(np.abs(V[F].mean(1)[:, 0] - p0[0]) < .13) & (V[F].mean(1)[:, 0] * sg > 0) & (V[F].mean(1)[:, 1] < p0[1] + .10)]); f1 = (V1, f[1][(V1[f[1]][:, :, 0] < 5).all(1)]) if who == 'rob' else f; lo, hi = s.min(0), s.max(0); cx, w, z0, z1 = (lo[0] + hi[0]) / 2, (hi[0] - lo[0]) / 2 + .003, lo[2], hi[2]; y = BD.TOP * k - (an[1] - p0[1]); zc, zl = (z0 + z1) / 2, (z1 - z0) / 2; H = max(lo[1], y); q_ = []
        O = rrect(w + .004, zl + .004, min(w, zl) * .55, 2); at = lambda e, yy: np.stack([cx + O[:, 0] * (1 + e / w), np.full(len(O), yy), zc + O[:, 1] * (1 + e / zl)], 1); q_.append(loft([at(.001, y - .003), at(.003, y + .002), at(.003, y + .009), at(-.001, y + .0125), at(-.006, y + .0130)], ['bind', 'bind', 'bindhi', 'bindhi'], caps=(False, True), out=np.array([cx, y, zc])))
        # heel hoop: from the middle of the foot round the heel, rising
        U = [(w + .0045, .016, zl * .40), (w + .0048, .020, -zl * .05), (w + .0040, .028, -zl * .55), (w * .74, .037, -zl * .93), (w * .28, .042, -zl - .0075)]; U = [np.array([cx + x, y + h, zc + z]) for x, h, z in U]; U = U + [u * [-1, 1, 1] + [2 * cx, 0, 0] for u in U[::-1]]; P = spline(U, 15); d = np.gradient(P, axis=0); out = unit(np.cross(d, Y3)); out *= np.sign((out * (P - [cx, y, zc])).sum(1))[:, None]; hw = np.interp(np.abs(np.linspace(-1, 1, 15)), [0, .5, .85, 1], [.0105, .0115, .0100, .0055]); q_.append(ribbon(P, out, Y3, hw, [(-1, -.0028), (-.85, .0026), (.85, .0026), (1, -.0028), (-1, -.0028)], 'bind'))
        # high back: a shell behind heel and shin
        hb = p0[1] + .055 * k + .030; T, S = 6, 9; ph = np.linspace(-1, 1, S); rows = []
        for i, h in enumerate(np.linspace(y + .030, hb, T)):
            g = i / (T - 1); ww = w * np.interp(g, [0, .25, .7, .92, 1], [1.02, 1.04, .94, .78, .52]); D, _ = cast(f, np.array([cx, h, z0 - .15]), Z3); zb = z0 - .15 + (D[0] if np.isfinite(D[0]) else .15); zz = min(zb, z0 + .010) - .0075 + .006 * g; rows.append(np.stack([cx + ph * ww, h - .017 * g ** 3 * ph ** 2, zz + .034 * np.abs(ph) ** 2.4], 1))
        G = np.array(rows); nn = unit(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))); nn = nn * np.sign(-(nn[:, S // 2, 2]).mean()); B = G + nn * .0050; ix = lambda i, j, o=0: o + i * S + j; Tt = []
        for i in range(T - 1):
            for j in range(S - 1): Tt += [(ix(i, j), ix(i, j + 1), ix(i + 1, j + 1)), (ix(i, j), ix(i + 1, j + 1), ix(i + 1, j))]
        Tt = np.array(Tt); g = np.cross(G.reshape(-1, 3)[Tt[:, 1]] - G.reshape(-1, 3)[Tt[:, 0]], G.reshape(-1, 3)[Tt[:, 2]] - G.reshape(-1, 3)[Tt[:, 0]]); Tt = Tt if (g[:, 2].sum() > 0) else Tt[:, ::-1]; inn = closed(G.reshape(-1, 3), Tt, 'highin'); ou = closed(B.reshape(-1, 3), Tt[:, ::-1], 'high'); q_ += [inn, ou]
        e = [(i, 0) for i in range(T)] + [(T - 1, j) for j in range(1, S)] + [(i, S - 1) for i in range(T - 2, -1, -1)]; E0 = np.array([G[i, j] for i, j in e]); E1 = np.array([B[i, j] for i, j in e]); q_.append(outw(loft([E0, E1], 'high2', loop=False), np.array([cx, (y + hb) / 2, G[:, :, 2].mean() + .01])))
        for h in (.42, .58, .74): i = h * (T - 1); a, t = int(i), i - int(i); p = B[a, S // 2] * (1 - t) + B[a + 1, S // 2] * t; q_.append(slab(p + nn[a, S // 2] * .0002, (X3, Y3, nn[a, S // 2]), (w * .30, .0030, .0022), 'bindhi'))
        # two straps over the shoe
        def strap(zs, lean, wide, h, rat, m):
            c0 = np.array([cx, y + .012, zs]); up = unit(np.array([0, 1, lean])); ax = unit(np.cross(X3, up)); a = np.linspace(-98, 98, m); P, N = around(f1, c0, ax, up, a, .14, 3, 1.); u = np.linspace(-1, 1, m); P = P + N * .0008; hw = np.interp(abs(u), [0, .5, .68, 1], [wide, wide, wide * .62, wide * .60]); q_.append(ribbon(P, N, ax, hw, [(-1, -.0020), (-.92, h * .8), (-.70, h), (.70, h), (.92, h * .8), (1, -.0020)], 'strapb'))
            s = slice(m // 4 + 1, m - m // 4 - 1); q_.append(ribbon(P[s] + N[s] * (h - .0003), N[s], ax, hw[s] * .58, [(-1, -.0010), (-.75, .0016), (.75, .0016), (1, -.0010)], 'bindhi'))
            i = m - 1 - m // 5 if sg > 0 else m // 5; t = unit(P[i + 1] - P[i - 1]); p, n = P[i], N[i]; q_.append(box(p + n * (h + .0022), (t, ax, n), (.0095, wide * .62 + .0024, .0028), .0013, 'buckle'))
            if rat: q_.append(box(p + n * (h + .0062) + t * .0012, (unit(t + n * .16), ax, unit(n - t * .16)), (.0088, wide * .50, .0015), .0008, 'lever'))
        strap(zc - zl * .22, .95, .0125 * k, .0046, True, 15); strap(zc + zl * .56, .25, .0095 * k, .0042, False, 13)
        for m in q_: m.v = to(m.v); m.n = qrot(q, m.n)
        L += [(m, 'Board') for m in q_]
    return L, dict(bind=(DARK, 1), bindhi=('3A4060', 1), strapb=(DARK, 0), high=(M['acc'], 1), high2=(DARK, 1), highin=(M['acc'], 1), buckle=('C9D3E6', 1), lever=(M['acc2'], 1))


def board(who, k):
    C = BD.LOOK[who]; M = MORE[who]; B = BD.board(who, nx=30, k=1., claws=False); L = []; cols = {}
    for p in B:
        if p.name in ('deck', 'base'):
            key = [tuple(np.round(c, 5)) for c in p.col]; un = list(dict.fromkeys(key)); nm = {c: f'{p.name}{i}' for i, c in enumerate(un)}; part = [nm[key[f[0]]] for f in p.F]; L.append(Mesh(p.V, p.N, p.F, part)); cols.update({nm[c]: (np.array(c), 1) for c in un})
    # sidewall in layers, with a coloured line and a rounded upper edge
    nx = 32; u = np.linspace(-1, 1, nx + 1); X = np.sign(u) * BD.LEN * (1 - (1 - np.abs(u)) ** 1.8) * .9995; up = [(x, BD.half(x)) for x in X]; O = np.array(up + [(x, -z) for x, z in up[-2:0:-1]]); d = np.roll(O, -1, 0) - np.roll(O, 1, 0); No = unit(np.stack([d[:, 1], -d[:, 0]], 1)); No = np.where(((No * O).sum(1) < 0)[:, None], -No, No)
    def ring(ins, h): p = O - No * ins; x = p[:, 0]; return np.stack([x, BD.rise(x) + h * BD.thick(x), p[:, 1]], 1)
    # (the flat faces of hr_board end 8 mm (base) and 11 mm (deck) inside the outline: these rings begin there)
    m = loft([ring(.0082, 0), ring(.0010, .015), ring(.0000, .15), ring(.0006, .42), ring(.0006, .58), ring(.0026, .87), ring(.0112, 1.)], ['edge', 'edge', 'side', 'line', 'side', 'deckrim']); outw(m, np.array([0, .02, 0])); L.append(m); cols.update(edge=(C['edge'], 1), side=(C['side'], 1), line=(M['stripe'], 1), deckrim=(C['side'], 1))
    # a line where the two colours of the deck meet
    for sg in (1, -1):
        a, b = np.array([.262, -.2]), np.array([.372, .2]); q = []
        for t in np.linspace(0, 1, 60): p = a + (b - a) * t; q += [p] if abs(p[1]) < BD.half(np.array([p[0]]))[0] - .0125 else []
        q = np.array(q)[np.linspace(0, len(q) - 1, 7).astype(int)] * [sg, sg]; n = unit(np.array([b[1] - a[1], a[0] - b[0]])); P = np.stack([q[:, 0], BD.rise(q[:, 0]) + BD.thick(q[:, 0]), q[:, 1]], 1); w = np.array([n[0], 0, n[1]]) * sg; L.append(ribbon(P, np.tile(Y3, (len(P), 1)), w, .0034, [(-1, -.0004), (-.8, .0009), (.8, .0009), (1, -.0004)], 'inlay', caps=False))
    cols['inlay'] = (M['line'], 1)
    for m in L: m.v = m.v * k
    return [(m, 'Board') for m in L], cols


def gear(who, V, F, r, boots, shoes):
    P, Q = r.fk(r.T0, r.R0); nm = [n.split(':')[-1].replace('mixamorig', '') for n in r.name]; P0 = {n: P[i] for i, n in enumerate(nm)}; Q0 = {n: Q[i] for i, n in enumerate(nm)}; k = HV.FIT[who]['board']; out = []
    for g, (L, c) in dict(goggles=goggles(who, V, F, P0, None), tube=tube(who, V, F, P0), shafts=shafts(who, V, F, P0), bindings=bindings(who, shoes, F, P0, Q0, boots, k), board=board(who, k)).items(): out += [(m, b, c, g) for m, b in L]
    return out
