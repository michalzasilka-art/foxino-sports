"""Gloves, boots, bindings with straps and ratchets, and the board (ULTRA Foxino)."""
from ru_wear import *


# ---------- gloves: fingers and a thumb, strap with buckle, a pad on the back of the hand
HD = unit(A(.62, -.78, .06)); HN = unit(np.cross(Z3, HD)); HU = unit(np.cross(HD, HN)); HO = Bn['LeftHand']
hp = lambda a, b, e: HO + HD * (a if a < 0 else a * .84) + HU * (b * .95 + .002) + HN * (e - .0065)          # as short as the old hand, a little under the bone
def glove():
    c = Cage(); hand = {'LeftHand': 1}; R = []; f8 = np.radians([-67.5, -22.5, 22.5, 67.5, 112.5, 157.5, 202.5, 247.5]); k8 = 1 / .902
    for a, ru, rn, w in ((-.016, .0270, .0250, {'LeftForeArm': .75, 'LeftHand': .25}), (.000, .0270, .0252, {'LeftForeArm': .45, 'LeftHand': .55}), (.012, .0275, .0248, {'LeftForeArm': .1, 'LeftHand': .9})): R.append(c.pts([hp(a, np.sin(f) * ru * k8, np.cos(f) * rn * k8) for f in f8], w))
    def palm(a, hz, hn, cz=0., pad=0.): o = [(-hz, .55), (-hz * .36, 1.02), (hz * .36, 1.02), (hz, .55), (hz, -.62), (hz * .36, -1.05 - pad), (-hz * .36, -1.05 - pad * .6), (-hz, -.62)]; return c.pts([hp(a, cz + q, hn * e) for q, e in o], hand)
    R.append(palm(.0270, .0380, .0265, .002, .10)); R.append(palm(.0540, .0490, .0262, .002, .12)); kn = palm(.0850, .0515, .0228, -.001, .05); R.append(kn); side = ['glove'] * 4 + ['palm'] * 3 + ['glove']
    for i in range(len(R) - 1): c.strip(R[i], R[i + 1], side if i > 1 else 'glove')
    a, b = R[-3], R[-2]; q = next(i for i, f in enumerate(c.f) if f == (a[3], a[4], b[4], b[3])); c.f.pop(q); c.p.pop(q); lo = [a[3], a[4], b[4], b[3]]
    def digit(loop, pts, rad, up):
        L, order, ref = loop, None, None
        for i, (p, r) in enumerate(zip(pts, rad)):
            d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); v = unit(up - d * (up @ d)); u = np.cross(v, d); u = u if ref is None or u @ ref > 0 else -u; ref = u; C0 = np.mean([c.v[k] for k in loop], 0); cor = [p + s1 * u * r + s2 * v * r for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; best = None
            if order is None:
                for o in range(4):
                    for sg in (1, -1):
                        cand = [(o + sg * k) % 4 for k in range(4)]; e = sum(np.linalg.norm(unit(cor[x] - p) - unit(c.v[k] - C0)) for x, k in zip(cand, loop))
                        if best is None or e < best[0]: best = (e, cand)
                order = best[1]
            n = c.pts([cor[x] for x in order], hand); c.strip(L, n, 'glove'); L = n
        c.face(*L, part='glove')
    T = [hp(.0400, .0470, -.0085), hp(.0620, .0600, -.0150), hp(.0820, .0680, -.0235), hp(.0910, .0700, -.0280)]; digit(lo, T, [.0178, .0170, .0160, .0092], HN)
    for (i0, i1, i2, i3), z, ln, r, sp in (((0, 1, 6, 7), -.0350, .050, .0152, -.10), ((1, 2, 5, 6), -.0010, .060, .0164, 0.), ((2, 3, 4, 5), .0325, .056, .0160, .09)):
        loop = [kn[i] for i in (i0, i1, i2, i3)]; digit(loop, [hp(.0850 + ln * t * (1 - .10 * t), z + .003 + sp * ln * t, -.004 - ln * (.10 * t + .42 * t * t)) for t in (.24, .52, .82, 1.0)], [r, r * 1.02, r * .97, r * .56], HN)
    return c
def glove_bits(g):
    f = g.fine; L = []; ang = np.linspace(0, 360, 18, endpoint=False); P, N = around(f, hp(.0100, 0, 0), HD, HN, ang, .1); s = ribbon(P, N, HD, .0092, STRAP(.0044), 'strap', loop=True); L.append(s)
    p, n = P[1], N[1]; t = unit(np.cross(HD, n)); L.append(frame(p + n * .0050, (t, HD, n), .0100, .0118, .0034, .0024, 'buckle')); L.append(box(p + n * .0052, (t, HD, n), (.0078, .0016, .0016), .0007, 'buckle'))
    q = ribbon(P[2:7] + N[2:7] * .0040, N[2:7], HD, [.0082, .0082, .0082, .0080, .0050], STRAP(.0022), 'strap'); L.append(q)
    L.append(pad(f, hp(.0560, 0, 0), HN, -HD, rrect(.0300, .0190, .0085, 2), [(0, -.002), (.03, .0026), (.16, .0046), (.45, .0052), (1, .0054)], 'grip'))
    for m in L: rigid(m, LeftHand=1)
    return L


# ---------- boot
FX = .1025
#      y     toe    heel   half width  x
BT = [(.0140, .1160, -.1020, .0445), (.0300, .1210, -.1060, .0470), (.0500, .1130, -.1065, .0468), (.0660, .0900, -.1040, .0445), (.0820, .0610, -.1000, .0418), (.1000, .0360, -.0955, .0402), (.1200, .0190, -.0900, .0400), (.1430, .0120, -.0860, .0412), (.1660, .0110, -.0840, .0422), (.1745, .0085, -.0810, .0402), (.1960, .0070, -.0800, .0392)]
def bring(y, zf, zb, hx, n=14, p=2.35): c = (zf + zb) / 2; h = (zf - zb) / 2; return ringpts(A(FX, y, c), Z3, X3, h, hx, n, 0., p)
def bootw(y): t = float(shin(y)); return {'LeftFoot': 1 - t, 'LeftLeg': t}
def boot():
    c = Cage(); R = [c.pts(bring(*q), bootw(q[0])) for q in BT]
    for k in range(len(R) - 1):
        c.strip(R[k], R[k + 1], 'cuff' if k == 8 else 'boot' if k == 9 else 'cap' if k == 0 else 'boot')
    return c
def sole():
    n = 32; out = lambda e, y: np.array([A(FX, y, 0) + A(0, 0, (.1210 - .1060) / 2) + Z3 * np.cos(t) * (.1135 + e) * abs(np.cos(t)) ** (2 / 2.5 - 1) + X3 * np.sin(t) * (.0470 + e) * abs(np.sin(t) + 1e-9) ** (2 / 2.5 - 1) for t in 2 * np.pi * np.arange(n) / n + 1e-4]); lug = np.where(np.arange(n) % 4 < 2, 0., -.0046)
    rows = [out(-.010, .0040), out(-.003, .0042), np.stack([q for q in out(0, .0062)]), out(0, .0062), out(0, .0150), out(.0030, .0165), out(.0036, .0225), out(.0012, .0262), out(-.006, .0268)]; mid = A(FX, 0, .0075)
    for k in (1, 2, 3, 4): d = unit((rows[k] - mid) * [1, 0, 1]); rows[k] = rows[k] + d * lug[:, None]
    rows.pop(2); m = loft(rows, ['tread', 'tread', 'tread', 'sole', 'sole', 'sole', 'sole'], caps=(True, False), out=mid + Y3 * .012); return rigid(m, LeftFoot=1)
def shell(f, c, angs, top, y0, h, part):
    """a cap round the toe or the heel: from y0 up to top(angle), seen from the point c"""
    a = np.radians(angs); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); yt = np.array([top(q) for q in angs]); rows = []; n = len(a)
    for t, hh in ((0, h), (.40, h), (.90, h), (1., -.0012)):
        o = np.stack([np.full(n, c[0]), y0 + (yt - y0) * t, np.full(n, c[2])], 1); D, M = cast(f, o + d * .25, -d); rows.append(o + d * (.25 - D)[:, None] + M * hh)
    m = loft([np.concatenate([r[:1] - (r[:1] - np.asarray(c, float)) * [.06, 0, .06], r, r[-1:] - (r[-1:] - np.asarray(c, float)) * [.06, 0, .06]]) for r in rows], part, loop=False, out=np.asarray(c, float)); return m
def boot_bits(b):
    f = b.fine; L = []; ax = X3; ys = np.array([.0560, .0640, .0740, .0860, .1000, .1150, .1300, .1450, .1580, .1660, .1710]); P = []
    for y in ys: D, M = cast(f, A(FX, y, .2), -Z3); P.append(A(FX, y, .2 - D[0] if D[0] == D[0] else P[-1][2] + .0015))
    P = np.array(P); T = np.gradient(P, axis=0); N = unit(np.cross(X3, T)); N *= np.sign((N @ A(0, .4, 1)))[:, None]; hw = np.array([.0130, .0165, .0180, .0188, .0190, .0190, .0192, .0195, .0195, .0180, .0130]); tong = ribbon(P, N, X3, hw, [(-1, -.003), (-.95, .0022), (-.6, .0042), (0, .0050), (.6, .0042), (.95, .0022), (1, -.003), (-1, -.003)], 'tongue'); L.append(tong)
    F = (np.concatenate([f[0], tong.v]), np.concatenate([f[1], tong.t + len(f[0])])); yy = [.0740, .0860, .1000, .1165, .1320]
    def on(x, y, h):
        i = np.interp(y, ys, np.arange(len(ys))); n = unit(N[int(i)]); o = A(FX + x, y, np.interp(y, ys, P[:, 2])) + n * .06; D, M = cast(F, o, -n); return (o - n * (D[0] if D[0] == D[0] else .06) + n * h), n
    ex = [.0205, .0225, .0235, .0240, .0240]; eye = [[on(s * x, y, .0012) for x, y in zip(ex, yy)] for s in (1, -1)]
    for S in eye:
        for p, n in S: L.append(dome(p, n, .0048, .0026, 'metal', 6, lo=True, sink=.0045))
    for k in range(4):
        for s, h in ((1, .0030), (-1, .0052)): a, b_ = (ex[k] * s, yy[k]), (-ex[k + 1] * s, yy[k + 1]); q = [on(a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t, h + .0010 * np.sin(np.pi * t))[0] for t in (0, .3, .7, 1)]; L.append(cord(q, .0028, 5, 'lace', caps=False))
    q = [on(x, yy[0] - .0015, .0030)[0] for x in (-ex[0], -.008, .008, ex[0])]; L.append(cord(q, .0028, 5, 'lace', caps=False))
    p0 = on(0, yy[4] + .004, .0050)[0]                                                         # the bow
    for s in (1, -1): L.append(cord(spline([p0, p0 + A(s * .010, .009, .006), p0 + A(s * .021, .006, .007), p0 + A(s * .020, -.004, .006), p0 + A(s * .008, -.003, .003), p0], 8), .0025, 4, 'lace', caps=False)); L.append(cord(spline([p0, p0 + A(s * .006, -.008, .005), p0 + A(s * .012, -.018, .010)], 3), .0023, 4, 'lace'))
    L.append(dome(p0 + A(0, 0, .001), A(0, .3, 1), .0046, .0040, 'lace', 8))
    for s in (1, -1):                                                                          # the flash of colour on both sides
        O = np.array([(-.050, .034), (-.030, .058), (-.010, .070), (.012, .100), (.024, .101), (.014, .078), (.004, .060), (.030, .058), (.018, .043), (-.018, .030)]) * 1.; O = O - [0, .066]; O = O * [1.25 * s, 1.12] + [-.004 * s, 0]; O = O if s < 0 else O[::-1]; O = smooth2(O, 1); L.append(pad(f, A(FX, .066, -.020), X3 * s, Y3, O, [(0, -.0015), (.05, .0020), (.25, .0026)], 'accent'))
    L += [shell(f, (FX, 0, .020), np.linspace(-78, 78, 12), lambda q: .0600 - .0230 * (q / 78) ** 2, .0240, .0040, 'cap'), shell(f, (FX, 0, -.040), np.linspace(108, 252, 10), lambda q: .0900 - .0420 * (abs(q - 180) / 72) ** 1.6, .0240, .0038, 'cap')]
    ang = np.linspace(0, 360, 20, endpoint=False); Pp, Nn = around(F, A(FX, .1535, -.037), Y3, Z3, ang, .12); L.append(ribbon(Pp, Nn, Y3, .0092, STRAP(.0044) + STRAP(.0044)[:1], 'strap', loop=True))          # the strap round the shaft
    i = 2; p, n = Pp[i], Nn[i]; t = unit(np.cross(Y3, n)); L.append(frame(p + n * .0056, (t, Y3, n), .0125, .0135, .0040, .0028, 'buckle', n=1, back=True)); L.append(box(p + n * .0060, (t, Y3, n), (.0095, .0018, .0018), .0008, 'buckle')); L.append(ribbon(Pp[3:7] + Nn[3:7] * .0042, Nn[3:7], Y3, [.0080, .0080, .0078, .0045], STRAP(.0022), 'strap'))
    for m in L: m.w = np.array([wrow(bootw(y)) for y in m.v[:, 1]])
    return L
def smooth2(O, n):
    """corners of an outline cut round (Chaikin)"""
    for _ in range(n): O = np.stack([O * .78 + np.roll(O, -1, 0) * .22, O * .22 + np.roll(O, -1, 0) * .78], 1).reshape(-1, 2)
    return O


# ---------- binding: tray, heel hoop, high back, two straps with ladder and ratchet
def binding(b, so):
    f = (np.concatenate([b.fine[0], so.v]), np.concatenate([b.fine[1], so.t + len(b.fine[0])])); L = []; O = rrect(.0550, .1200, .0240, 3); c = A(FX, 0, .0060); at = lambda e, y: np.stack([c[0] + O[:, 0] * (1 + e / .055), np.full(len(O), y), c[2] + O[:, 1] * (1 + e / .12)], 1)
    L.append(loft([at(-.001, -.0050), at(.0015, .0000), at(.0015, .0060), at(-.0012, .0094), at(-.0060, .0104)], 'bind', caps=(False, True), out=c + Y3 * .002))
    U = [(.0545, .0200, .0560), (.0545, .0225, .0300), (.0540, .0265, -.0200), (.0530, .0330, -.0600), (.0480, .0400, -.0930), (.0330, .0450, -.1140), (.0120, .0470, -.1225)]; U = [A(x, y, z) for x, y, z in U]; U = U + [q * [-1, 1, 1] for q in U[::-1]]; Q = spline(U, 21); d = np.gradient(Q, axis=0); out = unit(np.cross(d, Y3)); out *= np.sign((out * (Q - A(0, 0, -.02))).sum(1))[:, None]; Q = Q + A(FX, 0, 0)
    hw = np.interp(np.abs(np.linspace(-1, 1, 21)), [0, .3, .7, .92, 1], [.0130, .0135, .0145, .0110, .0050]); L.append(ribbon(Q, out, Y3, hw, [(-1, -.0030), (-.9, .0028), (.9, .0028), (1, -.0030), (-1, -.0030)], 'bind'))
    H = smooth2(np.array([(-.034, -.058), (.034, -.058), (.036, .010), (.029, .056), (.012, .070), (-.012, .070), (-.029, .056), (-.036, .010)]), 1); L.append(pad(f, A(FX, .100, -.040), -Z3, Y3, H, [(0, -.0010), (.015, .0085), (.10, .0112), (.5, .0118)], 'bind')); I = smooth2(np.array([(-.020, -.030), (.020, -.030), (.021, .008), (.015, .040), (-.015, .040), (-.021, .008)]), 1); L.append(pad(f, A(FX, .104, -.040), -Z3, Y3, I, [(0, .0090), (.05, .0140), (.22, .0150)], 'bindhi'))
    for y in (.076, .094, .112): D, M = cast(f, A(FX, y, -.2), Z3); p = A(FX, y, -.2 + D[0] - .0152); L.append(slab(p, (X3, Y3, -Z3), (.0125, .0028, .0030), 'accent'))
    def strap(c0, top, half, ends, wide, h, bk, tip):
        """over the boot: c0 = middle of the bow, top = direction to its highest point"""
        c0 = A(*c0); top = unit(A(*top)); ax = unit(np.cross(X3, top)); ang = np.linspace(-half, half, 17); P, N = around(f, c0, ax, top, ang, .14, 2, 1.); u = np.linspace(-1, 1, 17); P = P + N * (.0042 * ss(.45, .15, abs(u)))[:, None]; w = np.interp(abs(u), [0, .52, .66, 1], [wide, wide, ends, ends]); q = [ribbon(P, N, ax, w, STRAP(h, .0025), 'strap')]
        m = slice(4, 13); q.append(ribbon(P[m] + N[m] * (h - .0004), N[m], ax, wide * .66 * np.sin(np.pi * np.linspace(.09, .91, 9)) ** .35, [(-1, -.002), (-.8, .0020), (.8, .0020), (1, -.002)], 'bindhi')); sg = 1 if P[-1][0] > P[0][0] else -1; idx = 12 if sg > 0 else 4
        p, n = P[idx], N[idx]; t = unit(P[idx + 1] - P[idx - 1]); q.append(box(p + n * (h + .0030), (t, ax, n), (.0118, ends + .0030, .0034), .0016, 'buckle')); q.append(box(p + n * (h + .0082) + t * .0015, (unit(t + n * .16), ax, unit(n - t * .16)), (.0112, ends * .78, .0018), .0010, 'accent')); q.append(dome(p + n * (h + .0060) - t * .0075, n, .0032, .0030, 'metal', 6, lo=True)); q.append(frame(p + n * (h + .0012) - t * .0010, (t, ax, n), .0152, ends + .0056, .0030, .0022, 'buckle', n=1))
        for k in (13.4, 14, 14.6, 15.2): k = k if sg > 0 else 16 - k; i = int(k); g = k - i; q.append(slab(lerp(P[i], P[i + 1], g) + N[i] * (h - .0008), (unit(P[i + 1] - P[i]), ax, N[i]), (.0022, ends * .72, .0026), 'ladder'))
        for e in (0, -1): q.append(dome(P[e] + N[e] * (h - .0006), N[e], .0082, .0040, 'metal', 8))
        return q
    L += strap((FX, .0620, -.0220), (0, .50, .66), 108, .0088, .0150, .0056, 1, 0); L += strap((FX, .0310, .0720), (0, 1., .22), 90, .0082, .0135, .0054, 1, 0)
    for x, z in ((.040, .106), (-.040, .106), (.042, -.096), (-.042, -.096)): L.append(dome(A(FX + x, .0100, z + .004), Y3, .0068, .0040, 'metal', 7))
    for m in L: rigid(m, LeftFoot=1)
    return L


# ---------- board
BL, BH, B0, B1 = .4300, .1350, -.0120, .0118
def bhalf(x): a = np.abs(x); w = .1300 + .0050 * np.clip(a / .30, 0, 1) ** 2; t = np.clip((a - .285) / (BL - .285), 0, 1); return w * np.maximum(1 - t ** 2.6, 0) ** (1 / 2.1)
def rise(x): return .0460 * np.clip((np.abs(x) - .322) / (BL - .322), 0, 1) ** 1.85
def bolt(k=1., x=0., z=0., rot=False): O = np.array([(-.0690, -.1135), (.0340, -.1135), (-.0170, -.0215), (.0280, -.0215), (-.0880, .1155), (-.0470, .0235), (-.0965, .0235)]) + [.0310, 0]; O = O * k; return (-O if rot else O) + [x, z]
def inset(O, d):
    """an outline moved outwards by d"""
    a = np.roll(O, 1, 0); b = np.roll(O, -1, 0); n = lambda p, q: unit(np.stack([(q - p)[:, 1], -(q - p)[:, 0]], 1)); n1, n2 = n(a, O), n(O, b); s = np.sign(sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(len(O)))); m = unit(n1 + n2); return O + m * (d * s / np.maximum((m * n1).sum(1), .42))[:, None]
def ears(O):
    """triangles of a simple outline"""
    I = list(range(len(O))); T = []; s = np.sign(sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(len(O)))); cr = lambda a, b, c: ((O[b] - O[a])[0] * (O[c] - O[a])[1] - (O[b] - O[a])[1] * (O[c] - O[a])[0]) * s
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            if cr(a, b, c) <= 1e-12 or any(cr(a, b, q) >= 0 and cr(b, c, q) >= 0 and cr(c, a, q) >= 0 for q in I if q not in (a, b, c)): continue
            T.append((a, b, c)); I.pop(k); break
        else: break
    T.append(tuple(I)); return T
def slabs(O, step=.022):
    """an outline cut into strips along x, so that it can follow the bend of the tips"""
    out = []; x0, x1 = O[:, 0].min(), O[:, 0].max()
    if abs(O[:, 0]).max() < .335: return [O]
    xs = [x0 - 1] + [x for x in np.arange(-.44, .441, step) if x0 < x < x1 and abs(x) > .32] + [x1 + 1]
    for a, b in zip(xs, xs[1:]):
        Q = O
        for lim, sg in ((a, 1), (b, -1)):
            q = []
            for i in range(len(Q)):
                p, r = Q[i], Q[(i + 1) % len(Q)]; sp, sr = (p[0] - lim) * sg, (r[0] - lim) * sg
                if sp >= 0: q.append(p)
                if (sp >= 0) != (sr >= 0): q.append(p + (r - p) * sp / (sp - sr))
            Q = np.array(q) if q else np.zeros((0, 2))
            if len(Q) < 3: break
        if len(Q) >= 3: out.append(Q)
    return out
def board():
    L = []; q = np.linspace(0, 1, 3001); q = 1 - (1 - q) ** 2.2; Pq = np.stack([q * BL, bhalf(q * BL)], 1); dq = np.diff(Pq, axis=0); lq = np.hypot(*dq.T); an = np.unwrap(np.arctan2(dq[:, 1], dq[:, 0])); kq = np.r_[0, abs(np.diff(an))]; cu = np.r_[0, np.cumsum(lq * 1.6 + kq * .55)]; X = np.interp(np.linspace(0, cu[-1], 17), cu, q * BL); X = np.r_[-X[:0:-1], X]; O = [(x, bhalf(x)) for x in X] + [(x, -bhalf(x)) for x in X[-2:0:-1]]; O = np.array(O); d = np.roll(O, -1, 0) - np.roll(O, 1, 0); n2 = unit(np.stack([-d[:, 1], d[:, 0]], 1)); n2 *= np.sign((n2 * O).sum(1))[:, None]
    def ring(ins, y): p = O - n2 * ins; return np.stack([p[:, 0], rise(p[:, 0]) + y, p[:, 1]], 1)
    #        inset   height   part of the strip that ends here
    R = [(.0085, B0, ''), (.0014, B0 + .0004, 'edge'), (.0000, B0 + .0044, 'edge'), (.0014, B0 + .0050, 'side'), (.0004, B0 + .0112, 'side2'), (.0012, B0 + .0170, 'side'), (.0034, B1 - .0014, 'side'), (.0090, B1, 'rim')]
    L.append(loft([ring(i, y) for i, y, _ in R], [p for _, _, p in R[1:]], out=A(0, 0, 0)))
    def face(ins, y, up, part):
        p = O - n2 * ins; n = 33; a = p[:n]; b = np.concatenate([p[:1], p[n:][::-1], p[n - 1:n]]); rows = [np.stack([a[:, 0] * (1 - t) + b[:, 0] * t, 0 * a[:, 0], a[:, 1] * (1 - t) + b[:, 1] * t], 1) for t in (0, .5, 1)]
        for q in rows: q[:, 1] = rise(q[:, 0]) + y
        V = np.concatenate(rows); T = []
        for k in range(2):
            for i in range(n - 1): q = [k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i]; T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        T = np.array(T); ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); T = T[ar > 1e-9]; g = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]]); T = T if (g[1] > 0) == up else T[:, ::-1]; return Mesh(V, nor(V, up), T, [part] * len(T))
    def nor(V, up): e = 1e-4; s = (rise(V[:, 0] + e) - rise(V[:, 0] - e)) / (2 * e); return unit(np.stack([-s, np.ones_like(s), 0 * s], 1)) * (1 if up else -1)
    L += [face(.0090, B1, True, 'deck'), face(.0085, B0, False, 'base')]
    def inlay(P, y, h, up, part):
        """a graphic: a thin plate with a soft edge"""
        s = 1 if up else -1; O2 = inset(P, -.0012); m = []
        for Q in slabs(O2): V = np.stack([Q[:, 0], rise(Q[:, 0]) + y + s * h, Q[:, 1]], 1); T = np.array(ears(Q)); g = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]]); T = T if (g[1] > 0) == up else T[:, ::-1]; m.append(Mesh(V, nor(V, up), T, [part] * len(T)))
        k = len(P); st = 6 if abs(P[:, 0]).max() > .335 else 1; D = lambda W_: np.concatenate([W_ + (np.roll(W_, -1, 0) - W_) * t / st for t in range(st)], 1).reshape(-1, 2); a, b = D(P), D(O2); Va = np.stack([a[:, 0], rise(a[:, 0]) + y - s * .0004, a[:, 1]], 1); Vb = np.stack([b[:, 0], rise(b[:, 0]) + y + s * h, b[:, 1]], 1); V = np.concatenate([Va, Vb]); n = len(a); T = np.array([t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); c = np.concatenate([P.mean(0)]); out = np.stack([V[T].mean(1)[:, 0] - c[0], 0 * T[:, 0], V[T].mean(1)[:, 2] - c[1]], 1); T = T if (g[:, 1] * s).sum() > 0 else T[:, ::-1]; m.append(closed(V, T, part)); return m
    for x, k in ((-.2550, 1.), (.0130, .74), (.2620, 1.)): O1 = bolt(k, x); L += inlay(inset(O1, .0048 * k), B1, .0011, True, 'boltrim'); L += inlay(O1, B1 + .0011, .0011, True, 'bolt')
    for x, rot in ((-.205, False), (.205, True)): O1 = bolt(1.06, x, 0, rot) * [1.42, 1]; O1 = O1 - [O1[:, 0].mean() - x, 0]; L += inlay(inset(O1, .0060), B0, .0010, False, 'boltrim'); L += inlay(O1, B0 - .0010, .0010, False, 'bolt')
    for m in L: rigid(m, Board=1)
    return L
