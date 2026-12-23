# TINY TEAM 2, THE NEST: the mother of the flying van, a big friendly whale who carries a nest on her back (Blender D).   python nest.py <out folder>
# x = to her LEFT, y up, z ahead; the origin is the middle of the deck, y 0 = its floor. Built in units of K metres.
#   Nest > Nest_body, Nest_lids (both, round x), Nest_fin_L/R, Nest_tail_1 > Nest_tail_2; places: Nest_land, Nest_fox, Nest_rob, Nest_board, bip_01..40, Nest_blow, Nest_jet_1..4      Nest_far = one mesh
# Coder 3's rules: ahead of z -5 m nothing is higher than 0.25 m over the deck; tall things only behind z -6 m, up to about 9 m
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *
from vans import Skin, rot
from van import PEARL, PEARL2, DARK, DARK2, METAL, LIGHT, YEL, YEL2, CORAL, SAND, mid, quat, tailpart, lamp, lid
from planets import WAY

K = 8.0                    # one unit in metres: the deck is 2 x 1.6 x 8 = 25.6 m wide
DECK, WALL = 1.60, 0.026   # radius of the floor, height of the low wall round it
wave = lambda th: -0.53 + 0.24 * sst(25, 160, mid(th))                          # where pearl meets yellow: the line of light
rim = lambda th: -0.13 + 0.03 * sst(20, 80, mid(th)) + 0.09 * sst(125, 170, mid(th))     # the edge of the hull
# the eight corners of the helpers (metres), one for every planet, a round mat in its colour
CORNERS = [(0.0, -9.5), (5.7, -8.3), (9.4, -3.5), (9.5, 2.8), (6.6, 8.1), (-6.6, 8.1), (-9.5, 2.8), (-9.4, -3.5)]; MATS8 = [hexc(c) for c in (0xF2553D, 0xF98A3C, 0xFFE14A, 0x7CCB5B, 0xFF9A8F, 0xFFC02E, 0xE0496E, 0x4C78E0)]
FIVE = [(0.0, -0.95), (-1.35, -0.55), (1.35, -0.55), (-0.68, 0.70), (0.68, 0.70)]; BOARD = (-6.1, -9.0)


def hull(): return Body(-1.32, 0.62, -0.33, 1.92, 2.34, 2.10, 2.3, 2.5, 2.3)


def turned(pts, cm, n, deg=50): return smooth(join([lathe(pts[i:i + 2], n, c, m, 1) for i, (c, m) in enumerate(cm)]), deg)


def window(r, n): return turned([(r * 1.30, -0.015), (r * 1.12, 0.022), (r * 0.95, 0.004), (0, 0.004)], [(METAL, 'metal'), (DARK, 'dark'), (LIGHT, 'glow')], n, 40)


def fin(near=True):
    """a big soft fin to +x, flat in x and z"""
    Q = [(-0.45, 0.40), (0.35, 0.40), (0.85, 0.24), (1.30, -0.12), (1.58, -0.58), (1.50, -0.78), (1.22, -0.70), (0.80, -0.46), (0.35, -0.36), (-0.45, -0.38)]; X = smoothpath(Q, 20 if near else 8, True); c = np.array([0.62, -0.08]); U = lambda f, h: np.stack([c[0] + (X[:, 0] - c[0]) * f, np.full(len(X), h), c[1] + (X[:, 1] - c[1]) * f], 1)
    R = [(0.0, -0.10), (0.55, -0.095), (0.92, -0.05), (1, 0), (0.92, 0.05), (0.55, 0.095), (0.0, 0.10)] if near else [(0.0, -0.10), (1, 0), (0.0, 0.10)]
    P = np.stack([U(f, h) for f, h in R]); h = len(R) // 2; out = lambda p: p - np.array([c[0], 0, c[1]]); m = join([grid(P[:h + 1], closed=True, col=PEARL, mat='shell', out=out), grid(P[h:], closed=True, col=YEL, mat='colour', out=out)]); m.P[..., 1] -= 0.10 * np.maximum(m.P[..., 0], 0) ** 2; return smooth(m, 60)


def fluke(near=True):
    Q = [(0.0, 0.30), (0.50, 0.30), (1.05, 0.02), (1.42, -0.52), (1.40, -0.72), (1.10, -0.66), (0.60, -0.40), (0.0, -0.36)]; X = smoothpath(Q, 17 if near else 8, True); c = np.array([0.55, -0.12]); U = lambda f, h: np.stack([c[0] + (X[:, 0] - c[0]) * f, np.full(len(X), h), c[1] + (X[:, 1] - c[1]) * f], 1)
    R = [(0.0, -0.09), (0.7, -0.075), (1, 0), (0.7, 0.075), (0.0, 0.09)] if near else [(0.0, -0.09), (1, 0), (0.0, 0.09)]; return smooth(grid(np.stack([U(f, h) for f, h in R]), closed=True, col=YEL, mat='colour', out=lambda p: p - np.array([c[0], 0, c[1]])), 60)


def top(b, TH, near):
    """from the edge of the hull over the soft shoulder to the groove (the same columns as the hull); the low wall and the floor have their own 60 columns, the lens comes close to them"""
    n = len(TH); a = np.radians(TH); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); e = b.at(TH, rim(TH)); at = lambda r, y: d * r + np.array([0, y, 0]); G = at(DECK + 0.245, -0.118); hump = 0.105 * (1 - sst(20, 62, mid(TH)))
    # edge of the hull, (soft forehead,) the groove in which the rope lies, the low wall
    rows = [e] + ([e + (G - e) * k + np.stack([0 * a, hump * h, 0 * a], 1) for k, h in ((0.22, 0.75), (0.60, 1.0))] if near else []) + [G, at(DECK + (0.055 if near else 0.085), -0.118)]; L = [grid(np.stack(rows), closed=True, col=PEARL, mat='shell', sign=1)]
    if near: n = 60; a = 2 * np.pi * np.arange(n) / n; d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)
    L.append(grid(np.stack([at(DECK + 0.08, -0.126 if near else -0.118), at(DECK + 0.08, WALL), at(DECK + 0.02, WALL), at(DECK, 0)]), closed=True, col=PEARL, mat='shell', sign=1))
    up = lambda p: 0 * p + np.array([0, 1.0, 0]); R = [(DECK, 1.34), (1.34, 1.315), (1.315, 0.515), (0.515, 0.455), (0.455, 0.0)] if near else [(DECK, 0.52), (0.52, 0.42), (0.42, 0.0)]; m = join([smooth(q, 48) for q in L]); fl = []
    for i, (r0, r1) in enumerate(R):
        for c in range(n):
            g = [c, (c + 1) % n]; q = np.stack([d[g] * r0, d[g] * r1]); s = c // max(n // 10, 1) % 2
            if near: C, k = [(PEARL2, 'shell'), (METAL, 'metal'), (SAND if s else PEARL, 'shell'), (WAY, 'glow'), (METAL, 'metal')][i]
            else: C, k = [(PEARL2, 'shell'), (WAY, 'glow'), (METAL, 'metal')][i]
            fl.append(grid(q, np.broadcast_to([0, 1.0, 0], q.shape), C, k))
    fl = join(fl); f = np.cross(fl.P[:, 1] - fl.P[:, 0], fl.P[:, 2] - fl.P[:, 0])[:, 1] < 0; fl.P[f] = fl.P[f][:, ::-1]; fl.C[f] = fl.C[f][:, ::-1]
    fl = shade(fl, lambda P, N: np.where(np.hypot(P[..., 0], P[..., 2]) > DECK - 0.01, 0.88, 1.0)); return join([m, fl])


def build(near=True):
    b = hull(); n = 40 if near else 16; TH = np.arange(n) * 360 / n; Hb = b.heights(6 if near else 3, -84, -24); w = len(Hb); out = []; f = lambda k: (lambda th: wave(th) + 0.035 + (rim(th) - wave(th) - 0.035) * k)
    rows = list(Hb[:-1]) + [lambda th: np.minimum((Hb[-2] + wave(th)) / 2, wave(th) - 0.1), wave, lambda th: wave(th) + (0.035 if near else 0.06)] + ([f(0.35), f(0.7)] if near else []) + [rim]; S = Skin(b, rows, TH); h = len(rows) - 1
    pleat = lambda c: YEL2 if (min(c % n, n - c % n) <= n * 0.2 and c % 2 == 0) else YEL
    y0 = b.at(TH, np.full(n, Hb[0])); out.append(grid(np.stack([np.repeat([[0, -1.32, 0.05]], n, 0), y0]), closed=True, col=YEL2, mat='colour', out=lambda p: 0 * p - np.array([0, 1.0, 0])))
    out += [S.part(0, w, c, c + 1, pleat(c), 'colour') for c in range(n)] + [S.part(w, w + 1, 0, n, LIGHT, 'glow'), S.part(w + 1, h, 0, n, PEARL), top(b, TH, near)]
    # the braided rim: three soft ropes that wind round each other
    a = np.linspace(0, 2 * np.pi, 61 if near else 17)[:-1]
    if near:
        for i, (c, k) in enumerate(((YEL, 'colour'), (SAND, 'shell'), (YEL2, 'colour'))):
            t = 6 * a + i * 2.0944; r = DECK + 0.165 + 0.052 * np.cos(t); out.append(tube(np.stack([np.sin(a) * r, -0.056 + 0.044 * np.sin(t), np.cos(a) * r], 1), 0.042, 4, True, c, k, up=(0, 1, 0)))
    else: out.append(tube(np.stack([np.sin(a[::1]) * (DECK + 0.165), 0 * a - 0.06, np.cos(a) * (DECK + 0.165)], 1)[::1], 0.088, 3, True, YEL, 'colour', up=(0, 1, 0), phase=0))
    # windows: here the helpers live
    for i in range(8 if near else 4):
        th = 71 + 10.6 * i if near else 67.5 + 22.5 * i; y = float(wave(th) + 0.035 + (rim(th) - wave(th) - 0.035) * 0.50); r = (0.090 if i % 2 == 0 else 0.054) if near else 0.10
        for s in (1, -1): p = b.at(s * th, y); N = b.normal(p[None])[0]; W = window(r, 10 if i % 2 == 0 else 8) if near else turned([(r, 0.02), (0, 0.02)], [(LIGHT, 'glow')], 5); out.append(W.turn(to(N)).move(*p))
    J = []
    for x in (1, -1):
        for z in (0.80, -0.80): p = b.hit(np.array([x * 0.95, -5.0, z]), np.array([0, 1.0, 0])); J.append(p + [0, -0.12, 0]); out.append(turned([(0, 0.02), (0.14, 0.02), (0.17, -0.09), (0.235, -0.10), (0.27, -0.03), (0.25, 0.22)], [(DARK, 'dark'), (DARK, 'dark'), (LIGHT, 'glow'), (METAL, 'metal'), (METAL, 'metal')], 12, 50).move(*p) if near else turned([(0, 0.0), (0.235, -0.10), (0.27, 0.15)], [(LIGHT, 'glow'), (METAL, 'metal')], 5).move(*p))
    if near:
        # a big round door on both sides, lanterns behind the rim, the blow hole, vents
        for s in (1, -1):
            p = b.at(s * 53, -0.300); N = b.normal(p[None])[0]; out.append(turned([(0.180, -0.02), (0.170, 0.03), (0.140, 0.034), (0.130, 0.016), (0.060, 0.016), (0.044, 0.030), (0, 0.020)], [(CORAL, 'colour'), (CORAL, 'colour'), (DARK, 'dark'), (PEARL2, 'shell'), (METAL, 'metal'), (LIGHT, 'glow')], 20, 40).turn(to(N)).move(*p))
            for th in (124, 150):
                a = np.radians(s * th); r = DECK + 0.30; y = -0.20; out.append(join([tube([(0, y, 0), (0, 0.36, 0)], np.array([0.022, 0.015]), 4, col=METAL, caps=False), turned([(0.003, 0.33), (0.056, 0.372)], [(METAL, 'metal')], 12), ball(0.058, 12, 6, lo=-20, col=LIGHT, mat='glow').move(0, 0.385, 0)]).move(np.sin(a) * r, 0, np.cos(a) * r))
            for i in range(3): out.append(tube(b.onto([(-0.13 + 0.03 * i, 0), (0.13 + 0.03 * i, 0)], (-1.62, -0.56 - 0.07 * i), 'left' if s > 0 else 'right', 0.003), 0.025, 4, col=DARK, mat='dark', up=(s, 0.1, 0), flat=0.5, caps=False))
    e = b.at(0.0, float(rim(0.0))); g = np.array([0, -0.118, DECK + 0.245]); p1, p2 = e + (g - e) * 0.22 + [0, 0.105 * 0.75, 0], e + (g - e) * 0.60 + [0, 0.105, 0]; q = p1 * 0.4 + p2 * 0.6; u = unit(p2 - p1); up = np.array([0, -u[2], u[1]]); q = q + up * 0.008
    if near: out.append(turned([(0.13, -0.05), (0.125, 0.016), (0.095, 0.020), (0.080, 0.002), (0, 0.002)], [(METAL, 'metal'), (METAL, 'metal'), (WAY, 'glow'), (DARK, 'dark')], 14, 40).turn(to(up)).move(*q))
    if near:
        for (x, z), c in zip(CORNERS, MATS8): out.append(turned([(2.35 / K, 0.0), (1.85 / K, 0.006), (0, 0.006)], [(c, 'colour'), (c * 0.35 + PEARL * 0.65, 'shell')], 44, 30).move(x / K, 0, z / K))
        for th in range(-108, 109, 24): a = np.radians(th); out.append(ball(0.034, 6, 2, 1, 0.20, 1, 0, 90, LIGHT, 'glow').move(np.sin(a) * (DECK + 0.05), WALL - 0.002, np.cos(a) * (DECK + 0.05)))
    body = shade(join(out), lambda P, N: 0.80 + 0.20 * sst(-1.25, -0.3, P[..., 1]))
    # face, fins, tail
    parts = []; x = np.linspace(-0.60, 0.60, 15 if near else 4); y = 0.14 * ((x / 0.60) ** 2 - 0.55); ss = b.onto(np.stack([x, y], 1), (0, -0.76), 'front', 0.010 if near else -0.008); face = [tube(ss, 0.038, 3, col=LIGHT, mat='glow', up=b.normal(ss), flat=0.5, caps=near)]
    r = 0.32; ring, eye = lamp(near, r, 26 if near else 0); eye = eye.scale((1, 1, 1 / 0.8)) if near else lathe([(r, 0.0), (r * 0.62, r * 0.55), (0, r * 0.75)], 7, LIGHT, 'glow', 80).turn(rot('x', 90)); lids = []; c0 = b.onto(np.array([[0.0, 0.0]]), (1.10, -0.425), 'front', -0.03)[0]
    for sx, s in ((1, 'L'), (-1, 'R')):
        p = c0 * [sx, 1, 1]; face.append(join([ring, eye]).turn(rot('y', sx * 20)).move(*p)); lids.append(lid(r, 16).scale((1.02, 1.03, 1.07)).turn(rot('x', -24)).move(sx * c0[0], 0, 0))
        p = b.hit(np.array([sx * 5.0, -0.64, 0.30]), np.array([-sx * 1.0, 0, 0])); F = fin(near); parts.append(('fin_' + s, None, p, rot('z', -sx * 8) @ rot('y', sx * 6), F if sx > 0 else mirror(F)))
    body = join([body] + face)
    if near: parts.append(('lids', None, [0, c0[1], c0[2]], None, join(lids)))
    J3 = np.array([(0, -0.72, -1.90), (0, -0.44, -2.78), (0, 0.06, -3.44), (0, 0.60, -3.86)]); R3 = [0.60, 0.48, 0.34, 0.20]; f0, o, par = np.eye(3), np.zeros(3), None
    if not near: J3[0] = (0, -0.68, -1.72)
    for i in range(3):
        d = J3[i + 1] - J3[i]; L = np.linalg.norm(d); G = np.stack([[1.0, 0, 0], np.cross(-unit(d), [1.0, 0, 0]), -unit(d)], 1); msh = tailpart(L, R3[i], R3[i + 1], near, i == 0, i == 2, 18 if near else 8)
        if i == 2: k = fluke(near).turn(rot('x', 26)).move(0.02, 0, -L * 0.86); msh = join([msh, k, mirror(k)])
        if i == 2: nm, pa, at, R0, m2 = parts.pop(); parts.append((nm, pa, at, R0, join([m2, msh.turn(f0.T @ G).move(*(f0.T @ (J3[i] - o)))])))
        else: parts.append(('tail_%d' % (i + 1), par, f0.T @ (J3[i] - o), f0.T @ G, msh))
        par = 'tail_%d' % (i + 1); f0, o = G, J3[i]
    if near:
        N = [dict(name='Nest'), dict(name='Nest_body', parent='Nest', mesh=body.scale(K))]
        for nm, pa, at, R, m in parts: N.append(dict(name='Nest_' + nm, parent='Nest_' + pa if pa else 'Nest', at=None if at is None else np.array(at) * K, rot=None if R is None else quat(R), mesh=m.scale(K)))
        E = lambda nm, x, z, yaw=0: dict(name=nm, parent='Nest', at=[x, 0, z], rot=[0, np.sin(yaw / 2), 0, np.cos(yaw / 2)])
        N += [E('Nest_land', 0, 0), E('Nest_fox', 5.2, 0.6), E('Nest_rob', -5.2, 0.6), E('Nest_board', *BOARD, 0.35)] + [E('bip_%02d' % (5 * i + k + 1), x + u, z + v) for i, (x, z) in enumerate(CORNERS) for k, (u, v) in enumerate(FIVE)]
        N += [ dict(name='Nest_blow', parent='Nest', at=(q + [0, 0.03, 0]) * K)] + [dict(name='Nest_jet_%d' % (i + 1), parent='Nest', at=p * K) for i, p in enumerate(J)]; return N
    W = {None: (np.eye(3), np.zeros(3))}; L = [body]
    for nm, pa, at, R, m in parts: A, t = W[pa]; R = np.eye(3) if R is None else R; t = t + A @ (np.zeros(3) if at is None else np.asarray(at, float)); A = A @ R; W[nm] = (A, t); L.append(m.turn(A).move(*t))
    return [dict(name='Nest_far', mesh=join(L).scale(K))]


if __name__ == '__main__':
    t = write_glb(os.path.join(sys.argv[1], 'nest.glb'), build(True) + build(False)); print('near', sum(v for k, v in t.items() if k != 'Nest_far'), 'far', t['Nest_far'], t)
