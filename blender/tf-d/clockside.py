# CLOCKWORK AT THE SIDES (Blender D, for planet 8 of TINY TEAM 2, made for any game): a clock tower with two axles, three cogs whose teeth bite, a fir cone weight on its chain, a cuckoo clock on a post.
# python clockside.py <out> writes clockside.glb and clockside.json, like clockset.py. Metres, y up, +x = left, fronts look to -z. <name>-far = the light form: made for the front and a little from the side and below, it has no back.
# The cogs: all teeth have one size (TOOTH), so the way between two axles = (teeth + teeth) * TOOTH / 2. cog-l and cog-s bite on the two axles of the tower (4.2 and 9.4).
import sys
import numpy as np
import clockset
from clockset import *
from clockset import lister, table, save

TOOTH = 0.416; COG = dict(s=8, m=12, l=17); AXLES, OUT = (4.2, 9.4), 1.62      # the wheels hang OUT before the middle of the tower
front = lambda m: m.turn(BACK)      # everything here is made looking to +z


# ---------- cogs, axis z, middle 0; at 0 degrees a tooth points straight up
def cog(k, near):
    n = COG[k]; R = n * TOOTH / 2; ro, rr, ri = R + 0.28, R - 0.33, R - 0.33 - dict(s=0.40, m=0.48, l=0.56)[k]; p = 2 * np.pi / n; h = 0.175; hub = dict(s=0.44, m=0.58, l=0.76)[k]
    rim, bar = dict(s=(ROYAL, BRASS), m=(BRASS, ROYAL), l=(BRASS, CREAM))[k]; q = lambda r, a, z: [r * np.sin(a), r * np.cos(a), z]; inn = near and k == 's'; F, W_, I = [], [], []
    for i in range(n):
        a = i * p; o = [(rr, a - 0.30 * p), (ro, a - 0.135 * p), (ro, a + 0.135 * p), (rr, a + 0.30 * p), (rr, a + 0.70 * p)]; e0, e1 = (ri, a - 0.5 * p), (ri, a + 0.5 * p); c = (ri, a)
        F += [(e0, o[0], c), (o[0], o[1], c), (o[1], o[2], c), (o[2], o[3], c), (o[3], e1, c), (e1, o[3], o[4])] if inn else [(e0, o[0], o[1]), (e0, o[1], o[2]), (e0, o[2], e1), (o[2], o[3], e1), (e1, o[3], o[4])]
        W_ += [(o[j], o[j + 1]) for j in range(4 if near else 3)]; I += [(e0, c), (c, e1)] if inn else [(e0, e1)]
    def flat(z, s):
        T = np.array([[q(r, a, z) for r, a in t] for t in F]); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] * s; T[f < 0] = T[f < 0][:, ::-1]; m = tris(T, None, rim, SH); r = np.hypot(m.P[:, :, 0], m.P[:, :, 1]); m.C = m.C * (0.80 + 0.20 * np.clip((r - ri) / (rr - ri), 0, 1))[..., None]; return m
    def wall(L, col, s): return join([grid(np.array([[q(*a, -h), q(*b, -h)], [q(*a, h), q(*b, h)]]), None, col, SH, out=lambda x: x * [s, s, 0]) for a, b in L])
    m = [flat(h, 1), wall(W_, rim * 0.90, 1)] + ([flat(-h, -1), wall(I, rim * 0.72, -1)] if near else [])
    b = dict(s=4, m=5, l=6)[k]; w0, w1 = dict(s=(0.20, 0.15), m=(0.24, 0.17), l=(0.30, 0.20))[k]; r0, r1 = hub * 0.6, ri + 0.10
    for i in range(b):
        X = [(-w0, r0), (w0, r0), (w1, r1), (-w1, r1)]; z = h * 0.55; o = [face(X, z, bar, SH, 1)]
        if near: o += [face(X, -z, bar, SH, -1)] + [grid(np.array([[(*X[u], -z), (*X[v], -z)], [(*X[u], z), (*X[v], z)]]), None, bar * 0.88, SH, out=lambda x, s=s: x * 0 + [s, 0, 0]) for u, v, s in ((1, 2, 1), (3, 0, -1))]
        m.append(join(o).turn(rot('z', -360 * i / b)))
    H = [(0, -0.22), (hub, -0.22), (hub, 0.20), (hub * 0.80, 0.29), (hub * 0.42, 0.29), (hub * 0.36, 0.35), (0, 0.36)] if near else [(hub, 0.0), (hub * 0.85, 0.27), (0, 0.33)]
    return front(join(m + [turned(H, [(g(0.8), TI), (g(), TI), (g(), TI), (g(), TI), (BRASS, SH), (BRASS, SH)] if near else [(g(), TI)] * 2, (8 if k == 's' else 10) if near else 6, 40).turn(FLAT)]))


# ---------- the tower: foot at y -4 (in the clouds), the tip at 15
LEG = [(-4, 1.50), (-0.2, 1.20), (3.0, 1.00), (6.6, 0.86), (10.5, 0.80)]
def tower(near):
    hw = lambda y: np.interp(y, *zip(*LEG)); m = []; Y = [y for y, _ in LEG] if near else [-4, 3.0, 10.5]; S4 = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for sx, sz in S4: m.append(tube([(sx * hw(y), y, sz * hw(y)) for y in Y], 0.20 if near else 0.22, 4 if near else 3, col=BRASS, mat=SH, up=(sx, 0, sz), caps=False, phase=0.0))
    for y in LEG[1:4]:      # blue belts
        for i in range(4 if near else 3): a, b = S4[(i + 3) % 4], S4[i]; h = y[1]; m.append(tube([(a[0] * h, y[0], a[1] * h), (b[0] * h, y[0], b[1] * h)], 0.13 if near else 0.15, 4 if near else 3, col=ROYAL, mat=SH, caps=False, up=(0, 1, 0)))
    for j in range(1, 4):      # crosses
        (y0, h0), (y1, h1) = LEG[j], LEG[j + 1]
        for i in range(3):
            a, b = np.array(S4[(i + 3) % 4]), np.array(S4[i])
            for u, v in ((a, b), (b, a)):
                A, B = np.array([u[0] * h0, y0, u[1] * h0]), np.array([v[0] * h1, y1, v[1] * h1]); out = np.array([a[0] + b[0], 0, a[1] + b[1]]) / 2.0
                if near: m.append(tube([A, B], 0.075, 3, col=BRASS2, mat=SH, caps=False, up=out, phase=0.0))
                else: w = np.cross(unit(B - A), out) * 0.095; m.append(grid(np.array([[A - w, A + w], [B - w, B + w]]), None, BRASS2, SH, out=lambda q, o=out: q * 0 + o))
    for y in AXLES:      # what the wheels hang on
        h = float(hw(y)); m.append(tube([(-h, y, h), (h, y, h)], 0.16, 4, col=ROYAL2, mat=SH, caps=False, up=(0, 1, 0)))
        m.append(turned([(0.30, h + 0.05), (0.26, h + 0.24), (0.13, h + 0.28), (0.13, OUT + 0.36), (0.08, OUT + 0.44), (0, OUT + 0.45)] if near else [(0.26, h), (0.11, h + 0.30), (0.11, OUT + 0.40), (0, OUT + 0.42)], [(ROYAL, SH), (ROYAL, SH), (BRASS, SH), (BRASS, SH), (BRASS, SH)] if near else [(ROYAL, SH), (BRASS, SH), (BRASS, SH)], 8 if near else 4, 45).turn(FLAT).move(0, y, 0))
    m += [rbox(2.36, 0.22, 2.36, 0.07, 1, ROYAL, SH).move(0, 10.58, 0), rbox(2.10, 0.16, 2.10, 0.05, 1, CREAM, SH).move(0, 10.74, 0)] if near else [turned([(1.40, 10.40), (1.64, 10.52), (1.64, 10.76), (0, 10.80)], [(ROYAL, SH), (ROYAL, SH), (CREAM, SH)], 4, 20, a0=45, a1=405)]
    for sx, sz in S4: m.append(tube([(sx * 0.80, 10.75, sz * 0.80), (sx * 0.80, 12.75, sz * 0.80)], 0.12, 4 if near else 3, col=CREAM, mat=SH, caps=False, up=(sx, 0, sz), phase=0.0))
    r2 = np.sqrt(2); e = lambda h, y: (h * r2, y); roof = [(0, 12.62), e(1.10, 12.40), e(1.20, 12.62), e(0.90, 13.05), e(0.52, 13.95), e(0.08, 15.15)] if near else [(0, 12.62), e(1.20, 12.45), e(0.62, 13.70), e(0.06, 15.15)]
    m.append(turned(roof, [(ROYAL3, SH), (BRASS, SH), (ROYAL, SH), (ROYAL, SH), (ROYAL, SH)] if near else [(ROYAL3, SH), (ROYAL, SH), (ROYAL, SH)], 4, 20, a0=45, a1=405))
    m.append(turned([(0.10, 14.95), (0.24, 15.12), (0.13, 15.32), (0, 15.70)] if near else [(0.20, 14.95), (0.20, 15.25), (0, 15.70)], [(BRASS, SH)] * 4, 7 if near else 3, 50))
    if near: m += [turned([(0, 12.24), (0.15, 12.50), (0, 12.76)], [(BRASS, SH)] * 2, 5, 60).move(sx * 1.19, 0, sz * 1.19) for sx, sz in S4]
    return front(join(m))
def towerbell(near):      # hangs at the origin (y 12.62 of the tower)
    p = [(0.50, -1.10), (0.56, -1.04), (0.42, -0.72), (0.33, -0.32), (0.20, -0.14), (0, -0.09)] if near else [(0.56, -1.08), (0.42, -0.72), (0.33, -0.32), (0, 0.04)]
    m = [turned(p, [(BRASS2, SH), (BRASS, SH), (ROYAL, SH), (BRASS, SH), (BRASS, SH)] if near else [(BRASS, SH), (ROYAL, SH), (BRASS, SH)], 10 if near else 6, 50), turned([(0, -0.86), (p[0][0], p[0][1])], [(BRASS2 * 0.6, DK)], 10 if near else 6)]
    return front(join(m + ([tube([(0, 0.06, 0), (0, -0.12, 0)], 0.05, 4, col=ROYAL2, mat=SH, caps=False), ball(0.14, 6, 3, col=BRASS, mat=SH).move(0, -0.99, 0)] if near else [])))


# ---------- a fir cone on a chain; it hangs on a golden star at the origin, so it needs nothing above it
def weight(near):
    n = 15; y = -np.linspace(0, 9.05, n + 1); m = [tube(np.stack([y * 0, y, y * 0], 1), [0.045 if i % 2 else 0.105 for i in range(n + 1)], 3, col=BRASS, mat=SH, caps=False) if near else tube([(0, 0, 0), (0, -9.1, 0)], 0.075, 3, col=BRASS, mat=SH, caps=False)]
    k, T = (10, [(-9.0, 0.24, 0.50), (-9.42, 0.36, 0.66), (-9.90, 0.36, 0.60), (-10.36, 0.24, 0.42)]) if near else (6, [(-9.0, 0.22, 0.58), (-9.50, 0.36, 0.66), (-10.12, 0.32, 0.50)]); a = 2 * np.pi * np.arange(k) / k
    for i, (y0, r0, r1) in enumerate(T):
        h = (0.60 if i < len(T) - 1 else 0.72) if near else (0.66, 0.74, 0.80)[i]; b = a + (np.pi / k * 2 if i % 2 else 0); z = np.arange(k) % 2 == 0; ro = np.where(z, r1, r1 * 0.84); yo = np.where(z, y0 - h, y0 - h * 0.70); ring = lambda r, yy: np.stack([r * np.sin(b), yy * np.ones(k), r * np.cos(b)], 1); o = ring(ro, yo)
        up_ = grid(np.array([ring(np.full(k, r0 * (0.5 if i == 0 else 1)), y0), o]), None, BRASS, SH, True, out=lambda q: q * [1, 0, 1]); up_.C = up_.C * np.where(up_.P[..., 1:2] > y0 - 0.02, 0.62, 1.0); m.append(up_)
        c = np.array([0, y0 - h * (0.55 if i < len(T) - 1 else 1.25), 0]); m.append(tris([[c, o[(j + 1) % k], o[j]] for j in range(k)], None, BRASS2 * (0.55 if i < len(T) - 1 else 0.8), SH))
    if near: m.append(turned([(0.05, -9.06), (0.24, -8.98), (0.03, -8.84)], [(ROYAL, SH)] * 2, 6, 50))
    S = [[(0.62 if i % 2 == 0 else 0.29) * f(np.pi * i / 5) for f in (np.sin, np.cos)] + [0] for i in range(10)]; F = [[[0, 0, 0.20], S[(i + 1) % 10], S[i]] for i in range(10)]; st = tris(F, None, HONEY, SH); m.append(st)
    if near: m.append(st.scale((1, 1, -1)))
    return front(join(m))


# ---------- the cuckoo clock on its post: floor of the house at y 4, foot at -4
CK = dict(w=1.05, d=0.70, y0=4.0, eave=5.70, top=7.02, dial=4.94, R=0.70, dw=0.31, dy=5.72, dh=0.36)
def leaf(l, w, h, near, k=1.0, back=False):      # points up from the origin, its middle line stands h ahead
    s = [(0.55 * w, 0.14 * l), (w, 0.42 * l), (0.60 * w, 0.75 * l)] if near else [(w, 0.42 * l)]; m = []
    for x in (1, -1): X = [(0, 0, h * 0.7)] + [(x * a, b, 0) for a, b in s] + [(0, l, h * 0.3)]; m.append(tris([[X[0], X[i], X[i + 1]][::x] for i in range(1, len(X) - 1)], None, g(k * (1.0 if x > 0 else 0.84)), TI))
    if back: B = [(0, 0)] + s + [(0, l)] + [(-a, b) for a, b in s[::-1]]; m.append(face(B, -0.03, g(0.7), TI, -1)); m[-1].P = m[-1].P * [1, 1, 0]
    return join(m)
def dial(near):
    R = CK['R']; m = [turned([(R + 0.03, 0), (R, 0.11), (R - 0.10, 0.12), (R - 0.13, 0.06), (0, 0.06)] if near else [(R + 0.03, 0), (R - 0.12, 0.09), (0, 0.05)], [(BRASS, SH), (BRASS, SH), (BRASS2, SH), (PAGE, SH)] if near else [(BRASS, SH), (PAGE, SH)], 16 if near else 10, 45).turn(FLAT)]
    for i in range(12): b = i % 3 == 0; r = (0.062 if b else 0.042) if near else (0.085 if b else 0.055); a = np.radians(30 * i); m.append(face([(0.46 * np.sin(a) + r * np.cos(t), 0.46 * np.cos(a) + r * np.sin(t)) for t in np.radians(np.arange(6 if near and b else 4) * (60 if near and b else 90))], 0.068 if near else 0.096, ROYAL2, SH, 1))
    return join(m).move(0, CK['dial'], CK['d'])
def cuckoohouse(near):
    c = CK; o = [(-c['w'], c['y0']), (c['w'], c['y0']), (c['w'], c['eave']), (0, c['top']), (-c['w'], c['eave'])]; m = [slab(o, -c['d'], c['d'], 0.05 if near else 0, CREAM, SH, near), dial(near)]
    t = np.arctan2(c['top'] - c['eave'], c['w']); L, D = 2.36, 1.96; u = np.array([np.cos(t), -np.sin(t)]); v = np.array([np.sin(t), np.cos(t)])
    for s in (1, -1):      # the roof: a slab for each side, leaves along its front edge
        ce = np.array([0, c['top'] + 0.02]) + u * (L / 2 - 0.06) + v * 0.07; b = slab([(-L / 2, -0.07), (L / 2, -0.07), (L / 2, 0.07), (-L / 2, 0.07)], -D / 2, D / 2, 0, g(0.70), TI, near)
        m.append(b.turn(rot('z', -np.degrees(t))).move(ce[0], ce[1], 0) if s > 0 else mirror(b.turn(rot('z', -np.degrees(t))).move(ce[0], ce[1], 0)))
        for i, (a, l) in enumerate(((2.02, 0.72), (1.36, 0.80), (0.70, 0.84))): p = np.array([0, c['top'] + 0.02]) + u * (a - 0.42) + v * 0.10; q = leaf(l, 0.25, 0.10, near, 0.94 + 0.03 * i).turn(rot('z', -90 - np.degrees(t) + 16)).move(p[0], p[1], D / 2 - 0.046 + 0.02 * i); m.append(q if s > 0 else mirror(q))
        q = leaf(0.62, 0.21, 0.10, near, back=near).turn(rot('z', -48)).move(0.02, c['top'] - 0.03, D / 2 - 0.01); m.append(q if s > 0 else mirror(q))
    m.append(leaf(0.74, 0.25, 0.13, near, back=near).move(0, c['top'] - 0.10, D / 2 + 0.02))
    A = arch(c['dw'], c['dy'], c['dy'] + c['dh'], 8 if near else 5); m.append(face(A, c['d'] + 0.010, INK, DK, 1))
    if near: m += [tube(np.array([(x, y, c['d'] + 0.005) for x, y in arch(c['dw'] + 0.035, c['dy'] - 0.02, c['dy'] + c['dh'], 8)]), 0.042, 3, True, BRASS, SH, up=(0, 0, 1), phase=0.0)]
    m.append(rbox(2.62, 0.22, 1.86, 0.06, 1, ROYAL, SH).move(0, 3.92, 0) if near else slab([(-1.31, 3.82), (1.31, 3.82), (1.31, 4.03), (-1.31, 4.03)], -0.9, 0.93, 0, ROYAL, SH, False))
    P = [(0.80, -4), (0.52, -2.2), (0.27, 0.95), (0.44, 1.14), (0.44, 1.34), (0.26, 1.52), (0.25, 2.75), (0.50, 3.25), (0.98, 3.84)] if near else [(0.70, -4), (0.27, -0.6), (0.27, 2.75), (0.95, 3.84)]
    m.append(turned(P, [(ROYAL, SH)] * 2 + [(BRASS, SH)] * 3 + [(ROYAL, SH)] + [(BRASS, SH)] * 2 if near else [(ROYAL, SH), (ROYAL, SH), (BRASS, SH)], 8 if near else 6, 40))
    if not near: m.append(turned([(0.27, 1.02), (0.47, 1.24), (0.27, 1.46)], [(BRASS, SH)] * 2, 6, 40))
    return front(join(m))
def cuckoodoor(near):      # the hinge at x 0, the leaf lies at -x
    c = CK; w = c['dw'] - 0.012; A = arch(w, 0.012, c['dh'], 7 if near else 4) + [c['dw'], 0]; m = [slab(A, 0.014, 0.075, 0.02 if near else 0, ROYAL, SH, near)] if near else [face(A, 0.05, ROYAL, SH, 1)]
    return front(join(m + ([ball(0.05, 5, 3, col=BRASS, mat=SH).move(2 * c['dw'] - 0.11, 0.26, 0.09)] if near else [])))
def cuckoobird(near):
    
    if not near: return clockset.bird(False).scale(1.12)
    m = [ball(0.215, 8, 5, sy=1.08, col=BIRD, mat=SH), ball(0.16, 7, 3, sy=0.80, sz=0.80, col=CREAM, mat=SH).move(0, -0.068, 0.098), tube([(0, 0.01, 0.16), (0, -0.01, 0.28), (0, -0.03, 0.38)], [0.09, 0.055, 0.01], 4, col=HONEY, mat=SH, up=(0, 1, 0), flat=0.7, caps=False), tube([(0, 0.17, 0), (0, 0.32, -0.01), (0, 0.42, -0.06)], [0.035, 0.05, 0.008], 3, col=ROYAL3, mat=SH, caps=False)]
    for s in (1, -1): e = unit((s * 0.43, 0.38, 0.82)); m += [turned([(0.066, 0), (0.05, 0.026), (0, 0.032)], [(PEARL, SH)] * 2, 6, 60).turn(to(e)).move(*(e * 0.208)), face([(0.034 * np.cos(t), 0.034 * np.sin(t)) for t in np.radians(np.arange(5) * 72)], 0, INK, DK, 1).turn(rot('x', 90)).turn(rot('x', 180)).turn(to(e)).move(*(e * 0.246)), tube([(0, 0, 0), (0.12, 0.05, 0), (0.24, 0.02, 0)], [0.05, 0.085, 0.01], 4, col=HONEY, mat=SH, up=(0, 1, 0), caps=False).scale((1, 1, 0.4)).turn(rot('z', 40)).scale((s, 1, 1)).move(s * 0.17, 0.02, 0.02)]
    return join(m).turn(BACK)
SPR = 0.12
def cuckoospring(near): return coil(0.095, 0.024, 0, 1.0, 3.4 if near else 2.4, 5 if near else 3, 3, BRASS, SH).turn(rot('x', -90)).scale((1, 1, SPR))
def hand(l, w, near):      # points up; blue
    w = w if near else w * 1.35; X = [(-w * 0.55, -0.10), (w * 0.55, -0.10), (w, l * 0.62), (0, l), (-w, l * 0.62)]; return front(slab(X, 0, 0.022, 0, ROYAL3, SH, False) if near else face(X, 0.022, ROYAL3, SH, 1))
def minutehand(near): return join([hand(0.54, 0.040, near)] + ([turned([(0.075, 0.02), (0.05, 0.055), (0, 0.06)], [(BRASS, SH)] * 2, 6, 50).turn(FLAT).turn(BACK)] if near else []))
def cuckoopendulum(near):      # 1.5 m long, swings before the post
    d = turned([(0.31, -0.05), (0.31, 0.05), (0.22, 0.09), (0.10, 0.09), (0, 0.12)], [(BRASS, SH), (BRASS, SH), (ROYAL, SH), (BRASS, SH)], 9, 45) if near else turned([(0.32, -0.02), (0.20, 0.08), (0, 0.10)], [(BRASS, SH), (ROYAL, SH)], 6, 45)
    m = [tube([(0, 0, 0), (0, -1.25, 0)], 0.035, 3, col=BRASS, mat=SH, caps=False), d.turn(FLAT).move(0, -1.42, 0)]
    return front(join(m + ([face([(0.31 * np.sin(a), 0.31 * np.cos(a)) for a in np.radians(np.arange(9) * 40)], -0.05, BRASS2, SH, -1).move(0, -1.42, 0)] if near else [])))


def build():
    N, J, add = lister(); c = CK; tau = 6.283
    add('tower', tower, kids=[('bell', (0, 12.62, 0), towerbell, None)], moves=[('tower-bell', 'rotation', 'z', -0.45, 0.45)], spots={'axle, below': [0, AXLES[0], -OUT], 'axle, above': [0, AXLES[1], -OUT]})
    for k in 'sml': add('cog-' + k, lambda q, k=k: cog(k, q), moves=[('cog-' + k, 'rotation', 'z', 0, tau)]); J['cog-' + k].update(teeth=COG[k], pitch=round(COG[k] * TOOTH / 2, 3))
    add('weight', weight, moves=[('weight', 'position', 'y', 0, 3)])
    z = -c['d']; add('cuckoo', cuckoohouse, kids=[('door', (c['dw'], c['dy'], z), cuckoodoor, None), ('bird', (0, c['dy'] + 0.30, z + 0.36), cuckoobird, None), ('spring', (0, c['dy'] + 0.28, z + 0.62), cuckoospring, None), ('pendulum', (0, 3.90, z + 0.08), cuckoopendulum, None), ('hour', (0, c['dial'], z - 0.085), lambda q: hand(0.36, 0.055, q), None), ('minute', (0, c['dial'], z - 0.115), minutehand, None)],
        moves=[('cuckoo-door', 'rotation', 'y', 0, -2.1), ('cuckoo-bird', 'position', 'z', round(z + 0.36, 2), round(z - 0.85, 2)), ('cuckoo-spring', 'scale', 'z', 1.0, round(1.30 / SPR, 2)), ('cuckoo-pendulum', 'rotation', 'z', -0.32, 0.32), ('cuckoo-hour', 'rotation', 'z', 0, tau), ('cuckoo-minute', 'rotation', 'z', 0, tau)])
    return N, table(N, J)


if __name__ == '__main__': save(sys.argv[1], 'clockside', *build())
