# TINY TEAM 2, THE FLYING VAN: a whale with wheels (Blender D; the lead chose design 3 of vans.py).   python van.py <out folder>
# x = to his LEFT, y up, z ahead, the ground is y 0. Foxino sits at +x, Rob at -x, in their own game size (1.55 and 1.6 m).
#   van > body, door, smile, lamp_L/R > lid_L/R, horn, blow, fold_FL/FR/BL/BR (yellow arch) > wheel_.. > jet_.., tail_1 > tail_2 > tail_3 > propeller, luggage, seat_fox, seat_rob
#   far_... = the same tree, light
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *
from vans import Skin, lip, rot
from planets import cells, spin

PEARL = hexc(0xFBF6EE); PEARL2 = hexc(0xE4DEEA); DARK = hexc(0x262A46); DARK2 = hexc(0x43486C); METAL = hexc(0xD5DAE4); LIGHT = hexc(0xFFF1C2); YEL = hexc(0xFFCC30); YEL2 = hexc(0xF7B824); CORAL = hexc(0xFF5B45); BLUE = hexc(0x5F7FD9); SAND = hexc(0xF4EADB); SEAT = hexc(0xFFF0DA); SEAT2 = hexc(0xEBD3B8); BRASS = hexc(0xFFD477)
mid = lambda th: np.abs((np.asarray(th, float) + 180) % 360 - 180)
wave = lambda th: 0.95 + 0.25 * sst(20, 150, mid(th))                         # where pearl meets yellow: the line of light
hood = lambda th: 1.30 + 0.80 * sst(62, 165, mid(th))                          # the edge of the glass: low ahead, high behind
FOLD = dict(px=1.74, py=0.33, wx=1.34, r=0.45)                                 # the wheel turns round this line (z) by 90 degrees: out and up, its hub looks down


def shell():
    return Body(0.34, 2.64, 1.10, lambda y: 1.50 - 0.13 * sst(1.3, 2.6, y), lambda y: 1.64 - 0.10 * sst(1.3, 2.6, y), lambda y: 2.10 - 0.50 * sst(1.25, 2.6, y), 2.5, 2.9, 2.25)


def quat(R):
    w = np.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-3: return [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + R[i, i] - R[j, j] - R[k, k]) * 2; q = [0, 0, 0, (R[k, j] - R[j, k]) / s]; q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; return q


def wheel(near=True):
    """a smooth pearl shell, its axle along x, outside = +x: a ring of light in the hub, a little turbine in it (so one sees it turn); hollow behind"""
    r = FOLD['r']; n = 16 if near else 8; T = rot('z', -90)
    if near: m = spin([(0, -0.235), (0.17, -0.225), (0.225, -0.205), (0.36, -0.165), (r, -0.06), (r, 0.07), (0.355, 0.175), (0.285, 0.155)], [PEARL, LIGHT, PEARL, PEARL, PEARL, PEARL, LIGHT], n, 'shell', 75)
    else: m = spin([(0, -0.20), (0.38, -0.16), (r, 0.0), (0.36, 0.16), (0.22, 0.15)], [PEARL, PEARL, PEARL, LIGHT], n, 'shell', 75)
    m.m[np.abs(m.C - METAL).sum((1, 2)) < 1e-6] = MATS.index('metal')
    m.m[np.abs(m.C - LIGHT).sum((1, 2)) < 1e-6] = MATS.index('glow'); a = 2 * np.pi * np.arange(n) / n; rr = 0.285 if near else 0.22
    P = np.stack([np.stack([rr * np.sin(a), np.full(n, 0.15), rr * np.cos(a)], 1), np.repeat([[0, 0.05 if near else 0.15, 0]], n, 0)]); N = np.zeros_like(P); N[..., 1] = 1; dish = cells(P, N, lambda i, j: (YEL if j // 2 % 2 else DARK, 'colour' if j // 2 % 2 else 'dark'))
    f = np.cross(dish.P[:, 1] - dish.P[:, 0], dish.P[:, 2] - dish.P[:, 0])[:, 1].sum()
    if f < 0: dish.P = dish.P[:, ::-1].copy(); dish.C = dish.C[:, ::-1].copy()
    dish.N = np.zeros_like(dish.N); dish.N[..., 1] = 1; out = [m, dish]
    return join(out).turn(T)


def arch(near=True):
    """the yellow arch over a wheel (its axle at the origin, along x)"""
    r = FOLD['r'] + 0.07; T = rot('z', -90) ; pts = [(r, -0.20), (r + 0.05, -0.215), (r + 0.095, -0.155), (r + 0.112, -0.022), (r + 0.112, 0.022), (r + 0.095, 0.155), (r + 0.05, 0.215), (r, 0.20), (r, -0.20)] if near else [(r, -0.20), (r + 0.10, 0.0), (r, 0.20), (r, -0.20)]; k = 16 if near else 5; A = np.radians(np.linspace(-98, 98, k + 1))
    # the angle runs round the axle; 0 = up
    P = np.array([[(x, q * np.cos(a), q * np.sin(a)) for a in A] for q, x in pts]); c = lambda p: p * [0, 1, 1]; L = [grid(P[i:i + 2], col=c0, mat=m0) for i in range(len(pts) - 1) for c0, m0 in [(LIGHT, 'glow') if near and i == 3 else (PEARL, 'shell') if i in ((2, 4) if near else (0, 1)) else (YEL, 'colour')]]
    g = L[len(L) // 2 - (1 if near else 1)]; f = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0])      # (one winding for the whole profile: the strip on top looks away from the axle)
    if np.sum(f * c(g.P.mean(1))) < 0:
        for g in L: g.P = g.P[:, ::-1].copy()
    for j in (0, k):
        F = P[:-1, j]; m0 = F.mean(0); t = np.array([[m0, F[i], F[(i + 1) % len(F)]] for i in range(len(F))]); q = tris(t, None, YEL, 'colour'); want = np.array([0, -np.sin(A[j]), np.cos(A[j])]) * (1 if j else -1)
        if np.sum(np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0]) @ want) < 0: q.P = q.P[:, ::-1].copy()
        L.append(q)
    return smooth(join(L), 50)


def tailpart(L, r0, r1, near, first=False, last=False, n=0):
    """one bead of the tail: from its joint (origin) along -z, L long; ball at the joint, so it can turn in the part before it; pearl above, yellow below"""
    n = n or (24 if near else 7); Z = [(-0.55 if not first else -0.22, 0.62 if not first else 0.97), (0.0, 1.0), (0.30, 0.95), (0.62, 0.85), (1.0, None), (1.04, None)] if near else [(-0.35, 0.8), (0.4, 0.92), (1.02, None)]
    if last: Z = Z + [(1.10, -1)]
    pts = [(0.0 if k == -1 else r0 * k if k else r1 * ((1.10 if near else 1.0) if z <= 1.03 else 0.92), (z * r0 if z < 0 else z * L)) for z, k in Z]; A = 2 * np.pi * (np.arange(n) + 0.5) / n
    P = np.array([[(q * np.sin(a), q * np.cos(a), -z) for a in A] for q, z in pts]); pr = np.array(pts); t = np.gradient(pr, axis=0); N = np.array([[(np.sin(a) * t[i, 1], np.cos(a) * t[i, 1], t[i, 0]) for a in A] for i in range(len(pts))]); N = unit(N)
    low = lambda j: np.cos(2 * np.pi * (j + 1) / n) < -0.30
    m = cells(P, N, lambda i, j: (LIGHT, 'glow') if near and i == 4 else ((YEL, 'colour') if low(j) else (PEARL, 'shell')))
    return m


def fin():
    """one fluke of the tail, to +x, flat in x and z (ahead = +z)"""
    X = smoothpath([(0.02, 0.14), (0.40, 0.11), (0.78, -0.10), (0.93, -0.33), (0.88, -0.41), (0.72, -0.35), (0.42, -0.20), (0.02, -0.18)], 20, True); c = np.array([0.45, -0.08]); U = lambda f, h: np.stack([c[0] + (X[:, 0] - c[0]) * f, np.full(len(X), h), c[1] + (X[:, 1] - c[1]) * f], 1)
    return smooth(grid(np.stack([U(0.01, -0.07), U(0.72, -0.06), U(1, 0), U(0.72, 0.06), U(0.01, 0.07)]), closed=True, col=YEL, mat='colour', out=lambda p: p - np.array([c[0], 0, c[1]])), 70)


def paddles(near=True):
    out = [ball(0.10, 8, 4, 1, 1, 1.2, col=PEARL, mat='shell') if near else ball(0.12, 4, 2, col=PEARL, mat='shell')]
    for k in range(3):
        X = np.array(rounded(0.20, 0.34, 0.09, 1 if near else 1)) if near else np.array([(-0.1, -0.17), (0.1, -0.17), (0.1, 0.17), (-0.1, 0.17)]); Z = X[:, 0] * 0.55; y = X[:, 1] + 0.27
        f = np.stack([X[:, 0], y, Z + 0.014], 1); g = np.stack([X[:, 0], y, Z - 0.014], 1); cf = np.repeat([[0, 0.27, 0.02]], len(X), 0); m = grid(np.stack([cf * [1, 1, -1], g, f, cf]), closed=True, col=CORAL, mat='colour', out=lambda p: p - np.array([0, 0.27, 0])); out.append(smooth(m, 50).turn(rot('z', 120 * k)))
    return join(out)


def case(w, h, d, col, mat='colour', near=True):
    if not near: return rbox(w, h, d, 0.001, 1, col, mat).keep(np.r_[np.arange(44)] < 44) if False else _box(w, h, d, col, mat)
    b = rbox(w, h, d, 0.08, 1, col, mat); s = [_band(w * k, 0.075, h, d) for k in (-0.27, 0.27)]; return join([b] + s)


def _box(w, h, d, col, mat):
    x, y, z = w / 2, h / 2, d / 2; Q = np.array([[(-x, -y), (x, -y), (x, y), (-x, y)]]); V = lambda s: np.array([(-x, -y, s * z), (x, -y, s * z), (x, y, s * z), (-x, y, s * z)]); c0 = lambda s: np.repeat([[0, 0, s * z]], 4, 0)
    return smooth(grid(np.stack([c0(-1), V(-1), V(1), c0(1)]), closed=True, col=col, mat=mat, out=lambda p: p), 100)


def _band(x, w, h, d, t=0.022):
    """a strap round a case (over the front, the top and the back)"""
    b = 0.05; Q = np.array([(-h / 2, d / 2 + t), (h / 2 - b, d / 2 + t), (h / 2 + t, d / 2 - b), (h / 2 + t, -d / 2 + b), (h / 2 - b, -d / 2 - t), (-h / 2, -d / 2 - t)]); P = np.array([[(x + s * w / 2, y, z) for s in (-1, 1)] for y, z in Q]); return smooth(grid(P, col=DARK, mat='dark', out=lambda p: p * [0, 1, 1]), 60)


def horn(near=True):
    R = rot('x', 90); return join([lathe([(0.03, -0.20), (0.035, 0.04), (0.07, 0.17), (0.165, 0.27), (0.05, 0.15), (0, 0.10)], 10, BRASS, 'metal', 50).turn(R), ball(0.10, 8, 5, col=CORAL, mat='colour').move(0, 0, -0.26), tube([(0, 0, 0), (0.13, -0.10, 0)], 0.03, 4, col=METAL, caps=False)])


def lamp(near=True, r=0.265, n=0):
    R = rot('x', 90); n = n or (26 if near else 7)
    ring = lathe([(r * 1.02, -r * 0.7), (r * 1.20, -r * 0.1), (r * 1.10, r * 0.14), (r * 0.96, r * 0.08)] if near else [(r * 1.0, -r * 0.7), (r * 1.15, r * 0.1), (r * 0.95, r * 0.1)], n, METAL, 'metal', 60).turn(R)
    eye = ball(r, n, 4 if near else 1, 1, 0.80, 1, 4, 90, LIGHT, 'glow').turn(R); eye = shade(eye, lambda P, N: (0.72 + 0.28 * sst(-0.8, 0.5, P[..., 1] / r))[..., None] * np.array([1, 1, 1.0])); return ring, eye


def lid(r=0.265, n=14):
    """half a cap over the eye: closed = it covers the upper half and more. It turns round x: -62 degrees = wide open (hidden above), +35 = shut"""
    a = np.linspace(0, np.pi, n + 1); B = np.radians([-4, 20, 44, 68, 90] if n > 8 else [-4, 28, 62, 90]); R = r * np.array([1.07, 1.07, 1.03])
    P = np.array([[(np.cos(t) * R[0], np.sin(t) * np.cos(b) * R[1] * 1.0, np.sin(t) * np.sin(b) * R[2]) for t in a] for b in B]); return smooth(grid(P, col=YEL, mat='colour', out=lambda p: p), 80)


def build(near=True):
    pre = '' if near else 'far_'; b = shell(); n = 28 if near else 14; TH = np.arange(n) * 360 / n
    if near:
        Hb = b.heights(5, -84, -24); f = lambda k: (lambda th: wave(th) + 0.045 + (hood(th) - 0.05 - wave(th) - 0.045) * k); g = lambda k: (lambda th: hood(th) + (2.60 - hood(th)) * k)
        rows = list(Hb) + [lambda th: wave(th) - 0.02, lambda th: wave(th) + 0.045, f(0.5), f(1), hood, g(0.32), g(0.62), g(0.86), g(1.0), 2.64]; w, h0 = 5, 9
    else:
        Hb = b.heights(3, -80, -26); rows = list(Hb) + [lambda th: wave(th) - 0.02, lambda th: wave(th) + 0.06, lambda th: hood(th) - 0.06, hood, lambda th: hood(th) + (2.60 - hood(th)) * 0.6, 2.64]; w, h0 = 3, 6
    S = Skin(b, rows, TH); D = (6, 9) if near else None; ring = (D[1], n + D[0]) if near else (0, n); body = []
    pleat = lambda c: YEL2 if (min(c % n, n - c % n) <= n * 0.2 and c % 2 == 0) else YEL
    # yellow belly with the folds of a whale, line of light, pearl, slim frame, glass
    if near:
        body.append(S.part(0, 1, col=YEL2, mat='colour')); body += [S.part(1, w, c, c + 1, pleat(c), 'colour') for c in range(*ring)]; body += [S.part(w, w + 1, *ring, LIGHT, 'glow'), S.part(w + 1, h0 - 1, *ring, PEARL), S.part(h0 - 1, h0, col=METAL, mat='metal')]
    else: body += [S.part(0, w, 0, n, YEL, 'colour'), S.part(w, w + 1, 0, n, LIGHT, 'glow'), S.part(w + 1, h0 - 1, 0, n, PEARL), S.part(h0 - 1, h0, 0, n, METAL, 'metal')]
    glass = S.part(h0, len(rows) - 1, 0, n, WHITE, 'glass', 0.003)
    I = Skin(b, [0.60, 1.10, hood] if not near else [0.60, 0.98, lambda th: (0.98 + hood(th)) / 2, hood], TH); body.append(inside_out(I.part(0, 3 if near else 2, *ring, DARK2, 'dark'), 0.04)); E = S.P[h0]; body.append(grid(np.stack([E, E - S.N[h0] * 0.045]), closed=True, col=METAL, mat='metal', out=lambda p: 0 * p + np.array([0, 1.0, 0])))
    fy = 0.66; a = TH; X = b.at(a, np.full(n, fy)) * [0.95, 1, 0.95]; body.append(grid(np.stack([X, np.repeat([[0, fy, -0.2]], n, 0)]), closed=True, col=DARK2, mat='dark', out=lambda p: 0 * p + np.array([0, 1.0, 0])))
    for x in (0.6, -0.6):
        if near: body += [rbox(0.98, 0.34, 0.86, 0.12, 1, SEAT2, 'shell', '-y').move(x, 0.93, -0.24), rbox(0.90, 0.72, 0.20, 0.10, 1, SEAT, 'shell', '-y').turn(rot('x', -12)).move(x, 1.30, -0.74)]
        else: body += [_box(0.95, 0.70, 0.20, SEAT, 'shell').turn(rot('x', -12)).move(x, 1.30, -0.74)]
    if near:
        body.append(rbox(2.10, 0.20, 0.34, 0.08, 1, DARK, 'dark', '-y').move(0, 1.13, 0.98))
        for x in (0.60, -0.60): body += [ringof(0.17, 0.030, 10, 4, CORAL, 'colour').turn(rot('x', 60)).move(x, 1.24, 0.70), rbox(0.40, 0.02, 0.13, 0.009, 1, LIGHT, 'glow', '-y').turn(rot('x', 25)).move(x, 1.245, 0.93)]
        # the door
        lo = 2; Q, Nn = S.loop(lo, h0 - 1, *D); body[1:1] = []; body.append(lip(Q, Nn, 0.07, DARK)); door = [S.part(lo, w, *D, YEL, 'colour', 0.014), S.part(w, w + 1, *D, LIGHT, 'glow', 0.014), S.part(w + 1, h0 - 1, *D, PEARL, 'shell', 0.014), lip(Q + Nn * 0.014, Nn, 0.05, DARK).flip()]; body.append(S.part(1, lo, *D, YEL, 'colour')); door.append(tube(b.onto([(-0.11, 0), (0.11, 0)], (0.0, 1.16), 'left', 0.03), 0.026, 4, mat='metal', col=METAL)); J2 = Skin(b, [Hb[lo], 1.02, hood], TH); door.append(inside_out(J2.part(0, 2, *D, DARK2, 'dark'), 0.05))
        hinge = Q[0] * 0 + b.at(TH[D[0]], 1.0)
        # bow over the glass behind the heads, with the blow hole
        zb = -0.76
        for zz in (zb, 0.66):
            th = np.linspace(20, 170, 600); q = b.at(th, hood(th)); e = q[np.argmin(np.abs(q[:, 2] - zz))]; c0 = np.array([0, 1.25, zz]); a1 = np.arctan2(e[0], e[1] - c0[1]); t = np.linspace(-a1, a1, 11 if zz < 0 else 13); d = np.stack([np.sin(t), np.cos(t), 0 * t], 1); bow = b.hit(c0 + d * 5, -d, 6.0); Nb = b.normal(bow); body.append(tube(bow + Nb * 0.010, 0.042, 4, col=PEARL, mat='shell', up=Nb, flat=0.6, caps=False))
        top = b.hit(np.array([0, 5.0, zb]), np.array([0, -1.0, 0])); body.append(lathe([(0.15, -0.03), (0.15, 0.09), (0.10, 0.10), (0.08, 0.02), (0, 0.02)], 10, METAL, 'metal', 40).move(*top))
        # mouth, back lamps, vents, two flaps, stubs that hold the wheels
        body.append(b.panel(rounded(1.26, 0.30, 0.15, 3), (0, 0.72), 'front', 0.014, 0.02, 0.014, 2, DARK, 'dark'))
        for sx in (1, -1):
            body.append(b.panel(rounded(0.30, 0.13, 0.06, 2), (sx * 0.98, 1.00), 'back', 0.02, 0.02, 0.02, 1, CORAL, 'glow'))
            for i in range(3): body.append(tube(b.onto([(-0.17 + 0.03 * i, 0), (0.17 + 0.03 * i, 0)], (-1.18, 1.36 + 0.085 * i), 'left' if sx > 0 else 'right', 0.0), 0.030, 4, col=DARK, mat='dark', up=(sx, 0.3, 0), flat=0.5))
            body.append(b.panel(rounded(0.24, 0.24, 0.12, 2), (0.93 if sx > 0 else -0.62, 1.12 if sx > 0 else 1.22), 'left' if sx > 0 else 'right', 0.012, 0.01, 0.02, 1, PEARL2, 'shell'))
        T = b.onto(rounded(1.02, 0.46, 0.18, 2), (0, -1.52), 'top', 0.05); body.append(tube(T, 0.026, 4, True, METAL, 'metal', up=b.normal(T)))
    for sx in (1, -1):
        for z in (1.02, -1.16): body.append(tube([(sx * 1.0, 0.62, z), (sx * 1.44, 0.56, z)], np.array([0.20, 0.12]), 6 if near else 4, col=METAL, mat='metal', caps=False))
    m = join(body); m = shade(m, lambda P, N: 0.84 + 0.16 * sst(0.34, 1.05, P[..., 1]) * np.where(N[..., 1] < -0.5, 0.92, 1.0)); lit = m.m == MATS.index('glow'); m.C[lit & (np.abs(m.C - m.C).sum((1, 2)) == 0)] = m.C[lit]
    N = [dict(name=pre + 'van'), dict(name=pre + 'body', parent=pre + 'van', mesh=join([m, glass]))]
    if near: N.append(dict(name='door', parent='van', at=hinge, mesh=shade(join(door), lambda P, N: 0.84 + 0.16 * sst(0.34, 1.05, P[..., 1])).move(*-hinge)))
    # the smile: a line of light that lies on the mouth; scale y = how much he smiles, -1 = sad
    x = np.linspace(-0.44, 0.44, 11 if near else 5); y = 0.115 * ((x / 0.44) ** 2 - 0.55); ss = b.onto(np.stack([x, y], 1), (0, 0.72), 'front', 0.030); o = np.array([0, 0.72, 0.0]); N.append(dict(name=pre + 'smile', parent=pre + 'van', at=o, mesh=tube(ss - o, 0.034, 3, col=LIGHT, mat='glow', up=b.normal(ss), flat=0.5, caps=near)))
    r, e = lamp(near)
    for sx, s in ((1, 'L'), (-1, 'R')):
        p = b.onto(np.array([[0.0, 0.0]]), (sx * 0.95, 0.96), 'front', 0.02)[0]; q = [np.sin(0.04) * -1, sx * np.sin(0.21), 0, np.cos(0.21)]; q = list(np.array(q) / np.linalg.norm(q)); N.append(dict(name=pre + 'lamp_' + s, parent=pre + 'van', at=p, rot=q, mesh=join([r, e])))
        if near: N.append(dict(name='lid_' + s, parent='lamp_' + s, rot=[np.sin(-0.24), 0, 0, np.cos(-0.24)], mesh=lid()))
    F = FOLD; W, A = wheel(near), arch(near)
    for s, sx, z in (('FL', 1, 1.02), ('FR', -1, 1.02), ('BL', 1, -1.16), ('BR', -1, -1.16)):
        c = np.array([F['wx'] - F['px'], F['r'] - F['py'], 0]); ar = A.move(*c)
        N += [dict(name=pre + 'fold_' + s, parent=pre + 'van', at=[sx * F['px'], F['py'], z], mesh=ar if sx > 0 else mirror(ar)), dict(name=pre + 'wheel_' + s, parent=pre + 'fold_' + s, at=c * [sx, 1, 1], mesh=W if sx > 0 else mirror(W)), dict(name=pre + 'jet_' + s, parent=pre + 'wheel_' + s, at=[sx * 0.16, 0, 0])]
    # the tail: three parts, each turns round its own joint
    J = np.array([(0, 1.16, -1.58), (0, 1.40, -2.42), (0, 1.84, -2.98), (0, 2.40, -3.26)]); R = [0.58, 0.42, 0.28, 0.15]; last = np.eye(3); par = pre + 'van'; o = np.zeros(3); f0 = np.eye(3)
    for i in range(3):
        d = J[i + 1] - J[i]; L = np.linalg.norm(d); G = to(np.array([0, d[2], -d[1]]) * -1 if False else np.cross(d, [1.0, 0, 0]) * 1.0, -d); G = np.stack([[1.0, 0, 0], np.cross(-unit(d), [1.0, 0, 0]), -unit(d)], 1); loc = f0.T @ G; at = f0.T @ (J[i] - o); msh = tailpart(L, R[i], R[i + 1], near, i == 0, i == 2)
        if i == 2: k = fin().turn(rot('x', 24)).move(0.03, 0, -L * 0.80); msh = join([msh, k, mirror(k)] if near else [msh, _fin_far(L), mirror(_fin_far(L))])
        N.append(dict(name=pre + 'tail_%d' % (i + 1), parent=par, at=at, rot=quat(loc), mesh=msh)); par = pre + 'tail_%d' % (i + 1); f0, o = G, J[i]
    N.append(dict(name=pre + 'propeller', parent=par, at=[0, 0, -L - 0.14], rot=[0, 1, 0, 0], mesh=paddles(near)))
    # luggage on the root of the tail
    lug = [case(0.92, 0.30, 0.44, CORAL, near=near).move(0.04, 0.17, 0.02), case(0.50, 0.24, 0.34, SAND, 'shell', near).turn(rot('y', -14)).move(-0.10, 0.44, 0.02)] + ([lathe([(0, -0.34), (0.11, -0.34), (0.13, -0.30), (0.13, 0.30), (0.11, 0.34), (0, 0.34)], 8, BLUE, 'colour', 50).turn(rot('z', 90)).move(0.02, 0.13, -0.35)] if near else [])
    p = b.hit(np.array([0, 5.0, -1.52]), np.array([0, -1.0, 0])); N.append(dict(name=pre + 'luggage', parent=pre + 'van', at=p + [0, 0.03, 0], rot=[np.sin(-0.36), 0, 0, np.cos(-0.36)], mesh=join(lug)))
    if near:
        ph = bow[1]; N += [dict(name='horn', parent='van', at=ph + [-0.15, 0.08, 0.04], rot=[0, np.sin(-0.18), 0, np.cos(-0.18)], mesh=horn()), dict(name='blow', parent='van', at=top + [0, 0.12, 0]), dict(name='seat_fox', parent='van', at=[0.6, 1.10, -0.34]), dict(name='seat_rob', parent='van', at=[-0.6, 1.10, -0.34])]
    return N


def _fin_far(L):
    X = np.array([(0.0, 0.14), (0.85, -0.14), (0.80, -0.38), (0.0, -0.16)]); c = X.mean(0); U = lambda h: np.stack([X[:, 0], np.full(4, h), X[:, 1]], 1); t = lambda h: np.repeat([[c[0], h, c[1]]], 4, 0); X[:, 0] += 0.02; return smooth(grid(np.stack([t(-0.05), U(0), t(0.05)]), closed=True, col=YEL, mat='colour', out=lambda p: p - np.array([c[0], 0, c[1]])), 90).turn(rot('x', 24)).move(0.0, 0, -L * 0.80)


if __name__ == '__main__':
    t = write_glb(os.path.join(sys.argv[1], 'van.glb'), build(True) + build(False)); print('near', sum(v for k, v in t.items() if not k.startswith('far_')), 'far', sum(v for k, v in t.items() if k.startswith('far_'))); print(t)
