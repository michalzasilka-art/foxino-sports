"""Foxino's clothes for ULTRA: down jacket with hood, zip, cords, pockets, cuffs; cargo trousers with knee patches."""
from ru_lib import *
Bn = {k: np.array(v, float) for k, v in {'Hips': (0, .336, -.06), 'LeftUpLeg': (.07, .311, -.06), 'LeftLeg': (.086, .211, -.03), 'LeftFoot': (.105, .096, -.05), 'LeftToeBase': (.105, .026, .07), 'Spine': (0, .396, -.06), 'Spine1': (0, .456, -.06), 'Spine2': (0, .516, -.065), 'LeftShoulder': (.03, .566, -.07), 'LeftArm': (.105, .566, -.07), 'LeftForeArm': (.172, .481, -.055), 'LeftHand': (.205, .431, -.045), 'Neck': (0, .606, -.07), 'Head': (0, .646, -.07)}.items()}
def body_w(y):
    """the trunk's bones by height"""
    K = [('Hips', .372), ('Spine', .426), ('Spine1', .486), ('Spine2', .546)]
    if y <= K[0][1]: return {'Hips': 1.}
    for (a, u), (b, v) in zip(K, K[1:]):
        if y <= v: t = float(ss(u, v, y)); return {a: 1 - t, b: t}
    return {'Spine2': 1.}
ZC = -.062
def trow(y, hx, zf, zb, p=2.35, n=16): return ringpts(A(0, y, ZC), Z3, X3, (zf - ZC, ZC - zb), hx, n, 0., p)
#        y     hx    front   back
TR = [(.3560, .1000, .0480, -.1300), (.3725, .1015, .0500, -.1340), (.3775, .1090, .0580, -.1430), (.3980, .1165, .0640, -.1530), (.4170, .1120, .0600, -.1510), (.4220, .1000, .0490, -.1400), (.4270, .1110, .0590, -.1510), (.4460, .1110, .0600, -.1560), (.4650, .1050, .0540, -.1500), (.4700, .0930, .0430, -.1390), (.4750, .1040, .0530, -.1490),
      (.4960, .1020, .0510, -.1490), (.5340, .0960, .0430, -.1430), (.5710, .0800, .0270, -.1270), (.5960, .0580, .0060, -.1080), (.6120, .0440, -.0080, -.0980)]
SEAMS = [.422, .470]          # the quilting of the trunk
def armpath(s):
    """middle of the sleeve, s metres from the shoulder; with the direction there"""
    S, E, H = Bn['LeftArm'], Bn['LeftForeArm'], Bn['LeftHand']; a, b = np.linalg.norm(E - S), np.linalg.norm(H - E); d1, d2 = unit(E - S), unit(H - E); return (S + d1 * s if s < a else E + d2 * (s - a)), unit(lerp(d1, d2, float(ss(a - .03, a + .03, s))))
def armframe(d): n = unit(np.cross(Z3, d)); return unit(np.cross(d, n)), n          # (towards the front, outwards)
PHI = np.radians([135, 180, 225, 270, 315, 0, 45, 90])
#       s     front  out    part
SL = [(.018, .0450, .0425), (.033, .0490, .0470), (.0480, .0460, .0445), (.0520, .0428, .0412), (.0560, .0460, .0440), (.0700, .0490, .0470), (.0840, .0455, .0440), (.0880, .0414, .0398), (.0920, .0450, .0430), (.1050, .0470, .0450), (.1180, .0430, .0415), (.1220, .0390, .0375), (.1260, .0420, .0400), (.1370, .0435, .0415), (.1470, .0385, .0365), (.1500, .0325, .0310), (.1660, .0325, .0310), (.1665, .0285, .0270), (.1500, .0270, .0260)]
def arm_w(s, pre='Left'):
    wa = float(ss(.0, .050, s)) * .55 + .45; e = float(ss(.080, .138, s)); h = .25 * float(ss(.140, .170, s))
    return {pre + 'Shoulder': (1 - wa) * .45, 'Spine2': (1 - wa) * .55, pre + 'Arm': wa * (1 - e), pre + 'ForeArm': wa * e * (1 - h), pre + 'Hand': wa * e * h}
def jacket():
    c = Cage(); rows = []; y, hx, zf, zb = TR[0]
    def hem(y, i):          # the hem gives way a little to the thighs
        k = .30 * float(1 - ss(.36, .42, y)); s = 'LeftUpLeg' if 1 <= i <= 7 else 'RightUpLeg' if i >= 9 else None; w = {a: v * (1 - k) for a, v in body_w(y).items()}
        for a, v in (((s, k),) if s else (('LeftUpLeg', k / 2), ('RightUpLeg', k / 2))): w[a] = w.get(a, 0) + v
        return w
    rows.append(c.pts(trow(y + .030, hx - .010, zf - .010, zb + .010), [hem(y, i) for i in range(16)])); rows.append(c.pts(trow(y + .0005, hx - .0045, zf - .0045, zb + .0045), [hem(y, i) for i in range(16)]))
    for q in TR: rows.append(c.pts(trow(*q), [hem(q[0], i) for i in range(16)]))
    off = 2; k3 = off + 11; r3, r4, r5 = rows[k3], rows[k3 + 1], rows[k3 + 2]; gap = {(i, k) for i in (3, 4, 11, 12) for k in (k3, k3 + 1)}
    for i in range(16): c.w[rows[-1][i]] = c.w[rows[-2][i]] = {'Spine2': .8, 'Neck': .2}
    for k in range(len(rows) - 1):
        for i in range(16):
            if (i, k) in gap: continue
            j = (i + 1) % 16; c.face(rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i], part='lining' if k == 0 else 'band' if k in (1, 2) else 'jacket')
    hole = [(3, r3), (4, r3), (5, r3), (5, r4), (5, r5), (4, r5), (3, r5), (3, r4)]
    for i, r in hole: t = {'Spine2': .62 if r is r5 else .72, 'LeftShoulder': .22 if r is r5 else .12, 'LeftArm': .16}; c.w[r[i]] = t; c.w[r[16 - i]] = {a.replace('Left', 'Right'): v for a, v in t.items()}
    for side in (1, -1):
        L = [r[i if side > 0 else 16 - i] for i, r in hole]; L = L if side > 0 else L[::-1]; pre = 'Left' if side > 0 else 'Right'
        for k, (s, rf, ro) in enumerate(SL):
            p, d = armpath(s); u, n = armframe(d); k8 = 1 / .902; P = [p + u * np.sin(f) * rf * k8 + n * np.cos(f) * ro * k8 for f in PHI]; P = P if side > 0 else [q * [-1, 1, 1] for q in P][::-1]
            nw = c.pts(P, arm_w(s, pre)); c.strip(L, nw, 'jacket' if k <= 15 else 'band' if k == 16 else 'lining'); L = nw
    return c
def puffs(P, N):
    """small creases that run out of the seams; a wide fold over the elbow"""
    d = np.zeros(len(P)); a = np.arctan2(P[:, 0], P[:, 2] - ZC); body = abs(P[:, 0]) < .125
    for i, y in enumerate(SEAMS): z = P[:, 1] - y; d += body * .0017 * np.cos(a * 9 + i * 1.7) * np.exp(-((abs(z) - .010) / .008) ** 2)
    return P + N * d[:, None]


# ---------- the hood: a collar in front, a full soft bag on the back
def hood(n=20):
    c = Cage(); R = []
    for i in range(n):
        th = 360 * i / n; f = min(th, 360 - th); sg = 1 if th <= 180 else -1; t = np.radians(f); b = float(ss(62, 128, f)); m = float(ss(112, 180, f)); front = 1 - float(ss(8, 60, f))
        d = unit(A(np.sin(t) * sg, 0, np.cos(t))); rim = A(np.sin(t) * sg * .083, .626 + .012 * b - .021 * front, ZC + (.096 if np.cos(t) > 0 else .108) * np.cos(t))
        fr = [(-.014, -.046), (-.0100, -.012), (-.0010, .0015), (.0085, -.0040), (.0115, -.0160), (.0100, -.0290), (.0040, -.0390), (-.0080, -.0440)]
        lo = lerp(-.060, -.142, m); bk = [(-.028, -.050), (-.018, -.012), (.0040, .0040), (.0400, -.0040), (lerp(.052, .080, m), lerp(-.030, -.044, m)), (lerp(.046, .078, m), lerp(-.060, -.100, m)), (lerp(.018, .040, m), lo), (-.030, lo + .022)]
        P = [rim + d * lerp(q[0], r[0], b) + Y3 * lerp(q[1], r[1], b) for q, r in zip(fr, bk)]; R.append(c.pts(P, {'Spine2': .82, 'Neck': .18}))
    for i in range(n): a, b_ = R[i], R[(i + 1) % n]; [c.face(a[k], a[k + 1], b_[k + 1], b_[k], part='hoodin' if k < 2 else 'jacket') for k in range(7)]
    return c
def hood_folds(P, N):
    d = np.zeros(len(P)); d += ridge(P, [(0, .640, -.165), (0, .620, -.238), (0, .560, -.258), (0, .505, -.225)], .0030, .010)          # the seam down the middle
    for s in (1, -1):
        for L, a, w in (([(s * .10, .628, -.100), (s * .085, .596, -.185), (s * .040, .560, -.245), (0, .545, -.255)], .0075, .020), ([(s * .115, .600, -.110), (s * .095, .560, -.190), (s * .045, .520, -.230)], -.0050, .016)): d += ridge(P, L, a, w)
    return P + N * d[:, None]


# ---------- trousers
def trousers():
    c = Cage(); rows = []; tw = lambda y, hx, zf, zb: trow(y, hx, zf, zb, 2.3)
    for y, hx, zf, zb, t in ((.392, .088, .036, -.118, 0), (.352, .100, .044, -.122, .25), (.322, .1160, .0480, -.112, .55)): rows.append(c.pts(tw(y, hx, zf, zb), [{'Hips': 1 - t, 'LeftUpLeg' if 1 <= i <= 7 else 'RightUpLeg': t} if i not in (0, 8) else {'Hips': 1 - t * .8, 'LeftUpLeg': t * .4, 'RightUpLeg': t * .4} for i in range(16)]))
    c.strip(rows[1], rows[0], 'pants'); c.strip(rows[2], rows[1], 'pants'); w = rows[2]; m = c.pts([A(0, .291, -.008), A(0, .288, -.056)], {'Hips': .6, 'LeftUpLeg': .2, 'RightUpLeg': .2})
    for side in (1, -1):
        idx = list(range(0, 9)) if side > 0 else [8 + i for i in range(8)] + [0]; loop = [w[i % 16] for i in idx] + ([m[1], m[0]] if side > 0 else [m[0], m[1]]); pre = 'Left' if side > 0 else 'Right'
        def ring(y, cx, rx, zf, zb, cz):
            P = []
            for i in range(11): t = np.radians(-16 + 212 * i / 8) if i <= 8 else np.radians(196 + 48 * (i - 8)); s, co = np.sin(t), np.cos(t); P.append(A(cx + rx * np.sign(s) * abs(s) ** .90, y, cz + (zf if co > 0 else zb) * np.sign(co) * abs(co) ** .87))
            return P
        L = loop
        for y, cx, rx, zf, zb, cz, wu, wh, part in ((.299, .0720, .0690, .0700, .0740, -.0270, .85, .15, 'pants'), (.270, .0785, .0712, .0705, .0710, -.0260, 1, 0, 'pants'), (.243, .0825, .0712, .0690, .0690, -.0280, .82, 0, 'pants'), (.221, .0855, .0705, .0690, .0700, -.0290, .52, 0, 'pants'), (.2060, .0890, .0690, .0670, .0690, -.0310, .20, 0, 'pants'), (.1935, .0935, .0605, .0600, .0630, -.0340, .05, 0, 'pants'), (.1870, .0960, .0530, .0530, .0550, -.0360, 0, 0, 'pants'),
                                                    (.1685, .0975, .0520, .0525, .0540, -.0370, 0, 0, 'pband'), (.1700, .0975, .0470, .0475, .0490, -.0370, 0, 0, 'pband'), (.1900, .0960, .0460, .0460, .0480, -.0360, 0, 0, 'plining')):
            P = ring(y, cx, rx, zf, zb, cz); P = P if side > 0 else [q * [-1, 1, 1] for q in P]
            if side < 0: P = [P[8 - i] for i in range(9)] + [P[10], P[9]]
            nw = c.pts(P, {pre + 'UpLeg': wu * (1 - wh), pre + 'Leg': 1 - wu if wh == 0 else 0, 'Hips': wh}); c.strip(nw, L, part); L = nw
    return c
def pant_folds(P, N):
    d = np.zeros(len(P))
    for s in (1, -1):
        m = lambda *q: [A(s * a, b, z) for a, b, z in q]
        for L, a, w in ((m((.150, .204, -.010), (.120, .196, .028), (.080, .199, .036), (.045, .208, .010)), .0060, .0120), (m((.035, .232, .010), (.075, .240, .040), (.120, .250, .028)), .0040, .0120), (m((.150, .232, -.040), (.120, .222, -.085), (.075, .222, -.098), (.035, .232, -.075)), .0060, .0130),
                        (m((.145, .200, -.050), (.110, .198, -.092), (.060, .203, -.090)), .0050, .0110), (m((.030, .300, .020), (.060, .292, .042), (.100, .300, .040)), .0040, .0130), (m((.140, .285, -.070), (.100, .272, -.095), (.050, .275, -.092)), .0040, .0140)): d += ridge(P, L, a, w)
    return P + N * d[:, None]


# ---------- what is sewn on
def zipper(j):
    """the zip: a dark tape, two rows of teeth, the slider with its tab"""
    f = j.fine; ys = np.linspace(.3585, .600, 26); z = np.array([hitz(f, 0., y) for y in ys]); z = np.maximum(z, np.convolve(np.r_[z[0], z, z[-1]], [.25, .5, .25], 'valid')); P = np.stack([0 * ys, ys, z], 1); t = np.gradient(P, axis=0); N = unit(np.cross(X3, t)); N *= np.sign(N[:, 2:3]); L = [ribbon(P, N, X3, .0095, STRAP(.0028), 'tape')]
    L += [ribbon(P + X3 * s * .0135, N, X3, .0036, [(-1, -.002), (-.6, .0038), (.6, .0038), (1, -.002)], 'jacket') for s in (1, -1)]          # the piping beside it
    Q = spline(P, 38)
    for i in range(1, 36):
        s = 1 if i % 2 else -1; t = unit(Q[i + 1] - Q[i - 1]); n = unit(np.cross(X3, t)); n = n * np.sign(n[2]); c = Q[i] + n * .0032 + X3 * s * .0013; V = np.array([c + X3 * a * .0030 + t * b * .0024 + n * h for a, b, h in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-.7, -.6, .0020), (.7, -.6, .0020), (.7, .6, .0020), (-.7, .6, .0020))])
        L.append(closed(V, [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)], 'metal'))
    i = 30; p = Q[i]; t = unit(Q[i + 1] - Q[i - 1]); n = unit(np.cross(X3, t)); n = n * np.sign(n[2]); L.append(box(p + n * .0062, (X3, t, n), (.0064, .0082, .0032), .0018, 'metal')); L.append(box(p + n * .0100 - t * .0030, (X3, t, n), (.0030, .0044, .0018), .0010, 'metal'))          # the slider ...
    q = p - t * .0190; m = np.argmin(abs(Q[:, 1] - q[1])); o = Q[m] + n * .0098; d = unit(p + n * .0112 - t * .0050 - o); L.append(frame(o, (X3, d, unit(np.cross(X3, d)) * np.sign(np.cross(X3, d)[2])), .0056, .0135, .0036, .0020, 'metal', n=1))          # ... and its tab hangs down
    return [stick(m, j) for m in L]
def cords(h, j):
    """two cords out of the hood, with eyelets and stoppers"""
    L = []; f = j.fine; hf = h.fine
    x, y = .040, .6000; z = max(q for q in (hitz(hf, x, y), hitz(f, x, y)) if q == q); o = A(x, y, z); e = 1e-3; n = unit(A(.25, .12, 1)); L.append(frame(o + n * .0010, (X3 - n * n[0], Y3 - n * n[1], n), .0062, .0062, .0030, .0022, 'metal', r=.99))
    ys = [.5975, .590, .578, .565, .553, .543]; xs = [.0405, .0425, .0440, .0445, .0440, .0435]; zz = [max(q for q in (hitz(hf, a, b), hitz(f, a, b), -9) if q == q) for a, b in zip(xs, ys)]; P = [A(a, b, c + .0040 + .0015 * (i > 0)) for i, (a, b, c) in enumerate(zip(xs, ys, zz))]; P = [o - n * .004] + P; L.append(cord(spline(P, 10), .0030, 5, 'cord'))
    a, d = P[-1], unit(P[-1] - P[-3]); L.append(cord([a - d * .002, a + d * .0015, a + d * .011, a + d * .0125], [.0040, .0058, .0062, .0044], 7, 'stopper')); L.append(cord([a + d * .012, a + d * .017, a + d * .019], [.0030, .0032, .0026], 5, 'cord'))
    L = [stick(m, j, 3) for m in L]; return L + [mir(m) for m in L]
def pockets(j):
    f = j.fine; L = []; a, b = A(.0610, .4640, 0), A(.0790, .4150, 0); q = np.linspace(0, 1, 9); P, N = [], []
    for t in q: p = lerp(a, b, t); o = A(p[0], p[1], .2); D, M = cast(f, o, A(-.18, 0, -1.)); P.append(o + A(-.18, 0, -1.) * D[0]); N.append(M[0])
    P, N = np.array(P), np.array(N); s = P.copy(); s[1:-1] = P[1:-1] * .5 + (P[2:] + P[:-2]) * .25; wd = np.cross(N, np.gradient(s, axis=0)); L.append(ribbon(s, N, wd, .0088 * np.sin(np.pi * np.clip(q * .9 + .05, 0, 1)) ** .3, [(-1, -.003), (-.92, .0030), (-.55, .0050), (.55, .0050), (.92, .0030), (1, -.003)], 'jacket')); L.append(ribbon(s + N * .0042, N, wd, .0042 * np.sin(np.pi * np.clip(q * .9 + .05, 0, 1)) ** .3, STRAP(.0018), 'tape')); L.append(cord(spline(s + N * .0062, 14), .0012, 4, 'metal'))
    p, n, d = s[1] + N[1] * .0075, N[1], unit(s[3] - s[1]); x = np.cross(n, d); L.append(box(p, (x, d, n), (.0040, .0050, .0020), .0012, 'metal')); L.append(cord([p + n * .001 + d * .004, p + n * .0022 + d * .010, p + n * .002 + d * .019], [.0018, .0026, .0030], 6, 'stopper'))
    L = [stick(m, j, 3) for m in L]; return L + [mir(m) for m in L]
def cargo(t):
    f = t.fine; L = []; n = unit(A(.80, 0, .60)); c = A(.090, .2580, -.026); up = Y3; O = rrect(.0225, .0230, .0060, 3); L.append(pad(f, c, n, up, O, [(0, -.002), (.02, .0060), (.10, .0092), (.45, .0112), (1, .0118)], 'pants'))
    F = rrect(.0245, .0105, .0040, 3) + [0, .0195]; L.append(pad(f, c, n, up, F, [(0, .0010), (.01, .0128), (.10, .0148), (1, .0156)], 'pocket')); r = np.cross(up, n)
    D, M = cast(f, c + up * .0080 + n * .12, -n); p = c + up * .0080 + n * (.12 - D[0] + .0150); L.append(box(p - up * .001, (r, up, n), (.0052, .0120, .0024), .0014, 'strap')); L.append(dome(p - up * .0070 + n * .0020, n, .0034, .0016, 'metal', 8))
    K = pad(f, A(.0885, .2180, -.030), unit(A(.10, 0, 1)), up, rrect(.0290, .0270, .0110, 3), [(0, -.002), (.03, .0022), (.12, .0036), (.55, .0040), (1, .0040)], 'knee'); L.append(K)
    S = pad(f, A(.0885, .2180, -.030), unit(A(.10, 0, 1)), up, rrect(.0180, .0165, .0070, 3), [(0, .0030), (.04, .0054), (.16, .0062), (1, .0060)], 'pocket'); L.append(S)
    L = [stick(m, t, 3) for m in L]; return L + [mir(m) for m in L]
