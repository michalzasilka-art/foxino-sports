"""Foxino's new body for Tennis and Penalties: arms with hands, legs, polo shirt, shorts, socks, tennis shoes. Units: his height = 1, y 0 = ground, x 0 = his middle, +z = where he looks, +x = his left."""
from fx_lib import *
Bn = {'Hips': (0, .412, .012), 'Spine': (0, .4353, .0234), 'Spine1': (0, .4861, .0234), 'Spine2': (0, .5368, .0195), 'Neck': (0, .603, -.004), 'Head': (0, .658, 0), 'Shoulder': (.0118, .5876, 0), 'Arm': (.0664, .572, 0), 'ForeArm': (.1367, .4978, -.0078), 'Hand': (.1946, .4281, -.0023), 'UpLeg': (.043, .3885, .0078), 'Leg': (.0625, .2362, -.0078), 'Foot': (.0742, .08, -.0274), 'Toe': (.1016, .0332, .039)}
Bn = {k: np.array(v, float) for k, v in Bn.items()}; Z3, Y3, X3 = A(0, 0, 1), A(0, 1, 0), A(1, 0, 0)
lerp = lambda a, b, t: a + (b - a) * t
def mix(**k): s = sum(k.values()); return {a: v / s for a, v in k.items()}
def body_w(y):
    """the trunk's bones by height"""
    K = [('Hips', .405), ('Spine', .452), ('Spine1', .505), ('Spine2', .555)]
    if y <= K[0][1]: return {'Hips': 1.}
    for (a, u), (b, v) in zip(K, K[1:]):
        if y <= v: t = (y - u) / (v - u); t = t * t * (3 - 2 * t); return {a: 1 - t, b: t}
    return {'Spine2': 1.}
def add_w(a, b, t): return {k: a.get(k, 0) * (1 - t) + b.get(k, 0) * t for k in set(a) | set(b)}


# ---------- arm and hand (his left; the right one is the mirror)
def frame(d): d = unit(d); n = unit(np.cross(Z3, d)); return d, n
PHI = np.radians([-67.5, -22.5, 22.5, 67.5, 112.5, 157.5, 202.5, 247.5])
def arm():
    c = Cage(); S, E, H = Bn['Arm'], Bn['ForeArm'], Bn['Hand']; K = A(.2385, .3585, -.006); k8 = 1 / .902
    d1, n1 = frame(E - S); d2, n2 = frame(H - E); d3, n3 = frame(K - H); nm = unit(n1 + n2); nw = unit(n2 + n3)
    rows = [(lerp(S, E, .52), n1, .0290, .0285, {'LeftArm': 1}), (lerp(S, E, .84), n1, .0300, .0300, mix(LeftArm=.8, LeftForeArm=.2)), (E - nm * .001, nm, .0285, .0295, mix(LeftArm=.5, LeftForeArm=.5)), (lerp(E, H, .16), n2, .0295, .0300, mix(LeftArm=.18, LeftForeArm=.82)),
            (lerp(E, H, .42), n2, .0300, .0295, {'LeftForeArm': 1}), (lerp(E, H, .76), n2, .0265, .0245, mix(LeftForeArm=.92, LeftHand=.08)), (H - d2 * .002, nw, .0262, .0205, mix(LeftForeArm=.5, LeftHand=.5))]
    R = []
    for p, n, rz, rn, w in rows: R.append(c.pts([p + Z3 * np.sin(f) * rz * k8 + n * np.cos(f) * rn * k8 for f in PHI], w))
    def palm(t, hz, hn, cz=0., pad=0., w=None):
        p = lerp(H, K, t) + Z3 * cz; z = [-hz, -hz * .34, hz * .34, hz]; o = [(-hz, .55), (-hz * .36, 1.02), (hz * .36, 1.02), (hz, .55), (hz, -.62), (hz * .36, -1.05 - pad), (-hz * .36, -1.05 - pad * .6), (-hz, -.62)]
        return c.pts([p + Z3 * a + n3 * hn * b for a, b in o], w)
    R.append(palm(.24, .0355, .0225, .002, .10, mix(LeftForeArm=.10, LeftHand=.90))); R.append(palm(.60, .0475, .0225, .002, .12, {'LeftHand': 1})); kn = palm(1., .0510, .0190, -.001, .05, {'LeftHand': 1}); R.append(kn)
    for i in range(len(R) - 1): c.strip(R[i], R[i + 1], 'fur')
    # the thumb grows out of the front side between the first two rows of the palm
    a, b = R[-3], R[-2]; q = next(i for i, f in enumerate(c.f) if f == (a[3], a[4], b[4], b[3])); c.f.pop(q); c.p.pop(q); lo = [a[3], a[4], b[4], b[3]]
    def digit(loop, pts, rad, ws, up, part='fur'):
        L = loop
        for i, (p, r, w) in enumerate(zip(pts, rad, ws)):
            d = unit((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])); v = unit(up - d * (up @ d)); u = np.cross(v, d); u = u * np.sign(u @ Z3 or 1)
            # the four corners in the order of the root loop: matched by direction
            C0 = np.mean([c.v[k] for k in loop], 0); cor = [p + s1 * u * r + s2 * v * r for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; best = None
            for o in range(4):
                for sg in (1, -1):
                    cand = [cor[(o + sg * k) % 4] for k in range(4)]; e = sum(np.linalg.norm(unit(x - p) - unit(c.v[k] - C0)) for x, k in zip(cand, loop))
                    if best is None or e < best[0]: best = (e, cand)
            n = c.pts(best[1], w); c.strip(L, n, part); L = n
        c.face(*L, part=part)
    T1 = A(.2085, .3905, .043); T3 = A(.2225, .3395, .0615); digit(lo, [T1, lerp(T1, T3, .42), lerp(T1, T3, .84), lerp(T1, T3, 1.08)], [.0158, .0150, .0142, .0080], [mix(LeftHand=.6, LeftHandThumb1=.4), mix(LeftHandThumb1=.45, LeftHandThumb2=.55), mix(LeftHandThumb2=.35, LeftHandThumb3=.65), {'LeftHandThumb3': 1}], n3)
    dn = unit(A(.013, -.052, 0))
    for name, (i0, i1, i2, i3), z, ln, r, sp in (('Pinky', (0, 1, 6, 7), -.0350, .053, .0138, -.13), ('Middle', (1, 2, 5, 6), -.0010, .063, .0150, 0.), ('Index', (2, 3, 4, 5), .0325, .059, .0146, .11)):
        loop = [kn[i] for i in (i0, i1, i2, i3)]; d = unit(dn + Z3 * sp); o = K + Z3 * (z + .006) + d * .002; f = 'LeftHand' + name
        digit(loop, [o + d * ln * t for t in (.22, .50, .80, .98)], [r, r * 1.02, r * .97, r * .56], [mix(LeftHand=.45, **{f + '1': .55}), mix(**{f + '1': .5, f + '2': .5}), mix(**{f + '2': .4, f + '3': .6}), {f + '3': 1.}], n3)
    return c


# ---------- leg (bare fur between shorts and sock)
def leg():
    c = Cage(); H, K, F = Bn['UpLeg'], Bn['Leg'], Bn['Foot']; k8 = 1 / .902; R = []
    for p, rx, rz, w in ((lerp(H, K, .30), .043, .047, {'LeftUpLeg': 1}), (lerp(H, K, .62), .0385, .042, {'LeftUpLeg': 1}), (lerp(H, K, .86), .0350, .0385, mix(LeftUpLeg=.8, LeftLeg=.2)), (K + Z3 * .003, .0340, .0385, mix(LeftUpLeg=.5, LeftLeg=.5)), (lerp(K, F, .14) + Z3 * .001, .0325, .0355, mix(LeftUpLeg=.2, LeftLeg=.8)), (lerp(K, F, .40) - Z3 * .003, .0325, .0355, {'LeftLeg': 1}), (lerp(K, F, .70), .0285, .030, {'LeftLeg': 1})): R.append(c.pts(ringpts(p, Z3, X3, rz * k8, rx * k8, 8, 22.5), w))
    for i in range(len(R) - 1): c.strip(R[i + 1], R[i], 'fur')
    return c


# ---------- polo shirt
SH = [(.362, .0975, .0870, .0670, 2.35), (.386, .0955, .0880, .0660, 2.35), (.425, .0890, .0880, .0610, 2.35), (.465, .0825, .0855, .0560, 2.35), (.500, .0785, .0800, .0540, 2.35), (.535, .0785, .0705, .0525, 2.35), (.569, .0760, .0570, .0490, 2.3), (.5905, .0560, .0460, .0425, 2.15), (.6045, .0375, .0375, .0370, 2.)]
def torso_row(y, hx, zf, zb, p, n=16, dy=0.): return [q + Y3 * dy for q in ringpts(A(0, y, 0), Z3, X3, (zf, zb), hx, n, 0., p)]
def shirt():
    c = Cage(); rows = []; thick = .0045
    y, hx, zf, zb, p = SH[0]; wH = body_w(y)
    rows.append(c.pts(torso_row(y + .030, hx - .010, zf - .010, zb - .010, p), wH)); rows.append(c.pts(torso_row(y + .001, hx - thick, zf - thick, zb - thick, p), wH))
    for y, hx, zf, zb, p in SH: rows.append(c.pts(torso_row(y, hx, zf, zb, p), body_w(y)))
    off = 2; r3, r4, r5 = rows[off + 4], rows[off + 5], rows[off + 6]
    for i in (15, 0, 1): c.v[rows[-1][i]] = c.v[rows[-1][i]] - Y3 * (.020 if i == 0 else .010)          # (the neckline is lower in front)
    for k in (rows[-1][i] for i in range(16)): c.w[k] = mix(Spine2=.8, Neck=.2)
    for i in range(16): c.v[rows[-2][i]] = c.v[rows[-2][i]] + Y3 * (.004 if i in (4, 12) else 0)
    gap = {(3, 4), (4, 4), (3, 5), (4, 5), (11, 4), (12, 4), (11, 5), (12, 5)}
    for k in range(len(rows) - 1):
        for i in range(16):
            if (i, k - off) in gap: continue
            j = (i + 1) % 16; c.face(rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i], part='lining' if k == 0 else 'shirt')
    S, E = Bn['Arm'], Bn['ForeArm']; d, n = frame(E - S); hole = [(3, r3), (4, r3), (5, r3), (5, r4), (5, r5), (4, r5), (3, r5), (3, r4)]; ph = np.radians([135, 180, 225, 270, 315, 0, 45, 90]); k8 = 1 / .902
    # the armhole's points get a little of the arm
    for q, (i, r) in enumerate(hole): top = r is r5; c.w[r[i]] = c.w[r[16 - i]] = None; c.w[r[i]] = mix(Spine2=.55 if top else .7, LeftShoulder=.25 if top else .12, LeftArm=.20 if top else .18); c.w[r[16 - i]] = mix(Spine2=.55 if top else .7, RightShoulder=.25 if top else .12, RightArm=.20 if top else .18)
    for i in (4,): c.w[r4[i]] = mix(Spine2=.4, LeftShoulder=.2, LeftArm=.4); c.w[r4[16 - i]] = mix(Spine2=.4, RightShoulder=.2, RightArm=.4)
    # sleeves: along the arm, a little wider at the end
    sl = [(.34, .0385, .0370, -.0015, .62), (.58, .0392, .0385, -.0005, .96), (.80, .0400, .0400, 0, 1.), (.92, .0408, .0410, 0, 1.), (.925, .0368, .0370, 0, 1.), (.66, .0335, .0335, 0, 1.)]
    for side in (1, -1):
        L = [r[i if side > 0 else 16 - i] for i, r in hole]; L = L if side > 0 else L[::-1]; pre = 'Left' if side > 0 else 'Right'
        for k, (t, rz, rn, up, wa) in enumerate(sl):
            P = [lerp(S, E, t) + n * up + Z3 * np.sin(f) * rz * k8 + n * np.cos(f) * rn * k8 for f in ph]; P = P if side > 0 else [q * [-1, 1, 1] for q in P][::-1]
            nw = c.pts(P, {pre + 'Arm': wa, pre + 'Shoulder': (1 - wa) * .45, 'Spine2': (1 - wa) * .55} if wa < 1 else {pre + 'Arm': 1.}); c.strip(L, nw, ['shirt', 'shirt', 'shirt', 'trim', 'trim', 'lining'][k]); L = nw
    s4 = set(rows[off + k][i] for k in range(0, 5) for i in (4, 12)); c.stripe = s4 | {rows[1][4], rows[1][12]}; c.rows = rows; return c
def shirt_folds(P, N):
    d = np.zeros(len(P))
    for s in (1, -1):
        m = lambda *q: [A(s * a, b, z) for a, b, z in q]
        for L, a, w in ((m((.082, .506, .026), (.068, .484, .062), (.046, .468, .080), (.018, .462, .087)), .0042, .0115), (m((.083, .478, .028), (.066, .452, .068), (.040, .440, .084)), .0034, .0115),             # front, from the armpit
                        (m((.082, .510, -.024), (.062, .488, -.047), (.034, .474, -.055), (.008, .470, -.057)), .0044, .012), (m((.084, .482, -.020), (.066, .456, -.050), (.040, .444, -.060)), .0038, .012), (m((.086, .454, -.024), (.062, .428, -.058), (.026, .420, -.063)), .0036, .0115),
                        (m((.090, .432, .036), (.070, .410, .074), (.036, .404, .088)), .0030, .0115), (m((.093, .412, -.022), (.070, .396, -.058), (.036, .392, -.066)), .0028, .011),
                        (m((.098, .533, .034), (.108, .508, .026), (.110, .497, .0)), .0026, .009), (m((.098, .533, -.034), (.108, .508, -.026), (.110, .497, -.004)), .0026, .009), (m((.100, .570, .022), (.116, .545, .034), (.122, .522, .037)), .0022, .009), (m((.100, .570, -.022), (.116, .545, -.034), (.122, .522, -.038)), .0022, .009)): d += ridge(P, L, a, w)
    a = np.arctan2(P[:, 0], P[:, 2]); hem = np.clip((.440 - P[:, 1]) / .075, 0, 1) ** 1.6; d += hem * .0030 * np.cos(a * 7 + .6)                         # the hem swings a little
    d[P[:, 1] > .60] = 0; return P + N * d[:, None]


# ---------- the collar: a stand that folds over, two points in front; the button strip with two buttons
def collar():
    c = Cage(); n = 13; prof = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1); t = np.pi + u * np.radians(161); s, co = np.sin(t), np.cos(t); f = abs(u) ** 3; o = A(s, 0, co); bx, bz = .0400, .0385
        b = A(s * bx, .6045 - .014 * f, co * bz + .001 + .007 * f); up = .0205 - .005 * f; dr = .0195 + .0150 * f; sp = .0155 + .0065 * f
        prof.append([b - o * .001, b + Y3 * up * .75 + o * .0005, b + Y3 * (up + .0035) + o * .0050, b + Y3 * up * .62 + o * sp * .82, b + Y3 * (up - dr) + o * (sp + .0022), b + Y3 * (up - dr - .0005) + o * (sp - .0022), b + Y3 * up * .45 + o * (sp * .45)])
    R = [c.pts(p, mix(Spine2=.7, Neck=.3)) for p in prof]
    for i in range(n - 1): c.strip(R[i], R[i + 1], 'trim', closed=False)
    for r, s in ((R[0], 1), (R[-1], -1)):
        q = [(r[0], r[1], r[6]), (r[1], r[2], r[3], r[6]), (r[3], r[4], r[5], r[6])]
        for f in q: c.face(*(f if s > 0 else f[::-1]), part='trim')
    return c


# ---------- shorts
def shorts():
    c = Cage(); rows = []
    for y, hx, zf, zb in ((.415, .078, .075, .058), (.382, .087, .079, .064), (.350, .0935, .0800, .0680)): rows.append(c.pts(torso_row(y, hx, zf, zb, 2.3), {'Hips': 1.} if y > .39 else mix(Hips=.75, x=.25)))
    for k in (1, 2):
        for i in range(16): s = 'Left' if 1 <= i <= 7 else 'Right' if i >= 9 else None; t = (.30 if k == 1 else .50); c.w[rows[k][i]] = {'Hips': 1 - t, s + 'UpLeg': t} if s else {'Hips': 1 - t, 'LeftUpLeg': t / 2, 'RightUpLeg': t / 2}
    c.strip(rows[1], rows[0], 'shorts'); c.strip(rows[2], rows[1], 'shorts'); w = rows[2]
    m = c.pts([A(0, .334, .030), A(0, .332, -.022)], mix(Hips=.6, LeftUpLeg=.2, RightUpLeg=.2)); H, K = Bn['UpLeg'], Bn['Leg']
    for side in (1, -1):
        idx = list(range(0, 9)) if side > 0 else [8 + i for i in range(8)] + [0]; loop = [w[i % 16] for i in idx] + ([m[1], m[0]] if side > 0 else [m[0], m[1]]); pre = 'Left' if side > 0 else 'Right'
        # the leg's ring: 11 points round the thigh; its middle moves out and down
        def ring(y, cx, rx, zf, zb, cz=.004):
            P = []
            for i in range(11):
                if i <= 8: t = np.radians(-16 + 212 * i / 8)
                else: t = np.radians(196 + 48 * (i - 8))
                s, co = np.sin(t), np.cos(t); P.append(A(cx + rx * np.sign(s) * abs(s) ** .90, y, cz + (zf if co > 0 else zb) * np.sign(co) * abs(co) ** .87))
            return P
        L = loop
        for y, cx, rx, zf, zb, wl, part in ((.312, .0530, .0500, .073, .064, .80, 'shorts'), (.282, .0640, .0525, .072, .064, 1., 'shorts'), (.262, .0705, .0545, .073, .065, 1., 'shorts'), (.2535, .0720, .0550, .0735, .0655, 1., 'shorts'), (.2540, .0720, .0505, .0690, .0610, 1., 'lining'), (.284, .0640, .0455, .062, .055, 1., 'lining')):
            P = ring(y, cx, rx, zf, zb); P = P if side > 0 else [q * [-1, 1, 1] for q in P]
            if side < 0: P = [P[8 - i] for i in range(9)] + [P[10], P[9]]
            nw = c.pts(P, {pre + 'UpLeg': wl, 'Hips': 1 - wl}); c.strip(nw, L, part); L = nw
            if part == 'shorts': c.__dict__.setdefault('stripe', set()).add(nw[4])
    c.stripe |= {rows[k][i] for k in range(3) for i in (4, 12)}; return c
def shorts_folds(P, N):
    d = np.zeros(len(P))
    for s in (1, -1):
        m = lambda *q: [A(s * a, b, z) for a, b, z in q]
        for L, a, w in ((m((.006, .338, .070), (.030, .326, .080), (.060, .330, .080)), .0030, .009), (m((.012, .318, .060), (.036, .304, .076), (.070, .306, .078)), .0024, .0085), (m((.008, .336, -.060), (.030, .322, -.066), (.060, .326, -.066)), .0032, .009), (m((.014, .312, -.052), (.040, .298, -.062), (.076, .302, -.062)), .0026, .009), (m((.110, .330, .030), (.116, .305, .036), (.118, .285, .030)), .0018, .009)): d += ridge(P, L, a, w)
        q = P[:, 0] * s > 0; a = np.arctan2(P[:, 0] * s - .071, P[:, 2] - .004); d += q * np.clip((.300 - P[:, 1]) / .045, 0, 1) ** 1.5 * .0026 * np.cos(a * 5 + .8)
    return P + N * d[:, None]


# ---------- socks: a turned-over cuff with a ring of colour, soft folds at the ankle
def sock(top=.168, long=False):
    c = Cage(); K, F = Bn['Leg'], Bn['Foot']; k8 = 1 / .902; at = lambda y: lerp(K, F, (K[1] - y) / (K[1] - F[1])); R = []; h = top
    base = lambda y: (np.interp(y, [.08, .10, .13, .17, .20, .225], [.0275, .0275, .0300, .0335, .0345, .0350]), np.interp(y, [.08, .10, .13, .17, .20, .225], [.0300, .0300, .0325, .0365, .0375, .0385]))
    def row(y, o, part): rx, rz = base(y); R.append((c.pts(ringpts(at(y) - Z3 * (.002 if y < .2 else 0), Z3, X3, (rz + o) * k8, (rx + o) * k8, 8, 22.5), {'LeftLeg': 1.} if y > .115 else mix(LeftLeg=.6, LeftFoot=.4) if y > .09 else mix(LeftLeg=.3, LeftFoot=.7)), part))
    row(h - .012, .0004, ''); row(h + .0005, .0040, 'socks'); row(h - .0105, .0072, 'socks'); row(h - .0215, .0070, 'trim'); row(h - .0305, .0066, 'socks'); row(h - .0345, .0026, 'socks')
    ys = [y for y in ([.150, .118] if long else [.120])]
    for y in ys: row(y, .0024, 'socks')
    row(.105, .0038, 'socks'); row(.094, .0022, 'socks'); row(.078, .0024, 'socks')
    for (a, _), (b, p) in zip(R, R[1:]): c.strip(b, a, p)
    return c


# ---------- tennis shoe (his left). Own directions: f = towards the toe, s = outwards
YAW = np.radians(21.); FW = A(np.sin(YAW), 0, np.cos(YAW)); SD = A(np.cos(YAW), 0, -np.sin(YAW)); O = A(.0742, 0, -.0274)
at = lambda f, s, y: O + FW * f + SD * s + Y3 * y
hw = lambda f: np.interp(f, [-.062, -.045, -.015, .020, .050, .080, .108, .130], [.030, .0345, .0350, .0345, .0400, .0445, .0420, .034])
def outline(t, f0, f1, k=1., p=2.35, off=0., bend=.004):
    """a point of the shoe's outline: t = 0 toe, 90 outer side, 180 heel"""
    co, si = np.cos(t), np.sin(t); f = (f0 + f1) / 2 + (f1 - f0) / 2 * np.sign(co) * abs(co) ** (2 / p); s = (hw(f) * k + off) * np.sign(si) * abs(si) ** (2 / p); return f, s - bend * np.sin(np.clip((f + .02) / .15, 0, 1) * np.pi) * .5
spring = lambda f: .0105 * np.clip((f - .072) / .056, 0, 1) ** 2 + .002 * np.clip((-.035 - f) / .03, 0, 1) ** 2
def sole(n=26):
    V, T, p = [], [], []; lay = [(.0000, -.0050, 'sole'), (.0012, -.0010, 'sole'), (.0040, .0012, 'sole'), (.0118, .0020, 'sole'), (.0126, .0004, 'accent'), (.0156, .0004, 'accent'), (.0164, .0022, 'sole'), (.0255, .0014, 'sole'), (.0272, -.0008, 'sole'), (.0268, -.0050, 'sole')]
    for y, o, _ in lay:
        for i in range(n): f, s = outline(2 * np.pi * i / n, -.0635 - o, .1290 + o, 1., 2.3, o + .0012); V.append(at(f, s, y + spring(f) * (1. if y < .02 else .92) + (.004 * np.clip((f - .10) / .03, 0, 1) if y > .02 else 0)))
    for k in range(len(lay) - 1):
        for i in range(n): j = (i + 1) % n; a, b, c, d = k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i; T += [(a, b, c), (a, c, d)]; p += [lay[k + 1][2] if lay[k + 1][2] == lay[k][2] else 'sole'] * 2
    V = np.array(V); T = list(T); m = len(V); mid = V[:n].mean(0); V = np.concatenate([V, [mid]])
    for i in range(n): T.append((m, (i + 1) % n, i)); p.append('sole')
    T = np.array(T); return Mesh(V, normals(V, T), T, p)
def upper(n=12):
    c = Cage(); R = []; ts = 2 * np.pi * np.arange(n) / n
    #        toe f, heel f, y toe, y side, y heel, width, w
    prof = [(.1240, -.0600, .0240, .0240, .0240, 1.00), (.1225, -.0625, .0420, .0400, .0420, 1.03), (.1070, -.0630, .0580, .0555, .0610, 1.02), (.0830, -.0610, .0705, .0680, .0780, 1.01), (.0600, -.0585, .0825, .0800, .0930, 1.03), (.0430, -.0555, .0935, .0890, .1010, 1.05), (.0412, -.0520, .0985, .0935, .1060, 1.03), (.0350, -.0430, .0880, .0850, .0940, .88)]
    for k, (f1, f0, yt, ys, yh, w) in enumerate(prof):
        P = []
        for t in ts:
            f, s = outline(t, f0, f1, w, 2.25 if k < 3 else 2.05, -.0005); co = np.cos(t); y = ys + ((yt if co > 0 else yh) - ys) * abs(co) ** 1.7; P.append(at(f, s, y + spring(f) * np.clip(1.15 - k * .2, 0, 1)))
        R.append(c.pts(P, None))
    for k in range(len(R) - 1): c.strip(R[k], R[k + 1], 'boots' if k < 6 else 'shoein')
    c.R = R; c.n = n; c.toe = set(R[k][i] for k in (0, 1) for i in (0, 1, 2, n - 1, n - 2)); c.eye = set(R[k][i] for k in (3, 4, 5, 6) for i in (0, 1, n - 1)); c.heel = set(R[k][n // 2] for k in (2, 3, 4, 5, 6)); return c
def hity(fine, x, z): P, T = fine; return hitz((P[:, [0, 2, 1]], T), x, z)
def laces(b):
    """tongue, four laces and a small bow on the smooth upper b"""
    m = None; add = lambda q: q if m is None else m + q
    c = Cage(); R = []
    for f, y, w, o in ((.0480, .0880, .0170, .0012), (.0440, .1000, .0185, .0026), (.0425, .1120, .0195, .0030), (.0440, .1210, .0180, .0028), (.0452, .1235, .0130, .0010)):
        r = []
        for q in (1, -1):
            for u in (-1, -.36, .36, 1)[::q]: r.append(at(f + q * o - .0085 * abs(u) ** 2, u * w, y - .003 * u * u))
        R.append(c.pts(r, None))
    for a, bb in zip(R, R[1:]): c.strip(a, bb, 'tongue')
    r = R[-1]; c.face(r[0], r[1], r[6], r[7], part='tongue'); c.face(r[1], r[2], r[5], r[6], part='tongue'); c.face(r[2], r[3], r[4], r[5], part='tongue'); m = smooth(c)
    for f, w in ((.0965, .0165), (.0805, .0180), (.0655, .0190), (.0520, .0195)):
        L = []
        for u in np.linspace(-1, 1, 5): q = at(f - .003 * abs(u), u * w, 0); y = hity(b.fine, q[0], q[2]); L.append(q + Y3 * ((y if y == y else .07) + (.0034 if abs(u) < .9 else -.0010)))
        m = m + tubemesh(L, .0034, 5, 'lace')
    q = at(.0540, 0, 0); y = hity(b.fine, q[0], q[2]) + .0085; k = at(.0555, 0, y)
    for sg in (1, -1): m = m + tubemesh([k + SD * sg * a + FW * f + Y3 * h for a, f, h in ((.000, 0, 0), (.010, .004, .006), (.0205, .008, .0045), (.0225, .012, -.0015), (.0150, .012, -.0045), (.002, .003, -.001))], .0029, 4, 'lace', caps=False)
    return m + tubemesh([k - SD * .0042, k, k + SD * .0042], [.0036, .0048, .0036], 5, 'lace')


def band(side=-1, t0=.70, t1=.89):
    """the wristband (his right hand, the one with the racket)"""
    c = Cage(); E, H = Bn['ForeArm'], Bn['Hand']; d, n = frame(H - E); k8 = 1 / .902; R = []
    for t, o in ((t0 + .015, -.002), (t0, .0022), (t0 + .022, .0056), (t1 - .022, .0056), (t1, .0024), (t1 - .015, -.002)):
        rz = np.interp(t, [.42, .76, 1.], [.0300, .0265, .0262]) + o; rn = np.interp(t, [.42, .76, 1.], [.0295, .0245, .0205]) + o; R.append(c.pts([lerp(E, H, t) + Z3 * np.sin(f) * rz * k8 + n * np.cos(f) * rn * k8 for f in PHI], {'LeftForeArm': 1.}))
    for a, b in zip(R, R[1:]): c.strip(a, b, 'band')
    return c


def placket(s):
    """the button strip on the shirt's front, with two buttons"""
    c = Cage(); R = []; w = .0092
    for y in (.5890, .5760, .5560, .5400, .5385):
        z = lambda x: hitz(s.fine, x, min(y, .5835)); h = .0032 if y > .539 else -.001; R.append(c.pts([A(-w, y, z(-w) - .0015), A(-w * .93, y, z(-w) + h), A(0, y, z(0) + h + .0004), A(w * .93, y, z(w) + h), A(w, y, z(w) - .0015)], body_w(y)))
    for a, b in zip(R, R[1:]): c.strip(b, a, 'shirt', closed=False)
    return c
def buttons(s, W=None):
    m = None
    for y in (.5700, .5530):
        z = hitz(s.fine, 0, y); z2 = hitz(s.fine, 0, y - .004); n = unit(A(0, (z2 - z) / .004, 1.)); o = A(0, y, z + .0036); u, v = X3, np.cross(n, X3); V = [o + n * .0022]; Nn = [n]; T = []; k = 10
        for r, h, a in ((.0030, .0022, .95), (.0040, .0006, .3), (.0041, -.0010, 0.)):
            for i in range(k): t = 2 * np.pi * i / k; q = u * np.cos(t) + v * np.sin(t); V.append(o + q * r + n * h); Nn.append(unit(q * (1 - a) + n * a))
        for i in range(k): j = (i + 1) % k; T.append((0, 1 + i, 1 + j)); T += [t for a in (0, 1) for t in ((1 + a * k + i, 1 + (a + 1) * k + i, 1 + (a + 1) * k + j), (1 + a * k + i, 1 + (a + 1) * k + j, 1 + a * k + j))]
        q = Mesh(np.array(V), np.array(Nn), T, ['button'] * len(T)); m = q if m is None else m + q
    return m
def shoe_w(P):
    f = (P - O) @ FW; t = np.clip((f - .052) / .034, 0, 1); t = t * t * (3 - 2 * t); return t
