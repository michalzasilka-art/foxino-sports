# TINY TEAM 2, the small planets 2 to 8 (Blender D). Planet 1 and the tools for turned things: planets.py, which also writes the file (python planets.py <out>).
# Same rules for all: the middle of the ball is the origin, ball about 9 m, +z = the side one flies to, a plate with the yellow ring held out for the van (<Name>_land),
# parts that move are own nodes, one strong colour each, no letters, no violet and no turquoise (the two heroes).
import numpy as np
from planets import *

ORANGE, ROCK, ROCK2, LAVA, ICE, ICE2, ICE3 = [hexc(h) for h in (0xFF6A2A, 0xC4452B, 0x8A2E22, 0xFFC246, 0xCDEBFF, 0x8CC8F6, 0x3F86DC)]
LEMON, LEMON2, CARD, CARD2, MOON, MOON2 = [hexc(h) for h in (0xFFD62E, 0xE8B416, 0xD9A066, 0xB97F48, 0xF3ECDC, 0xD9CFC0)]
LEAF, LEAF2, LEAF3, GLASSY = [hexc(h) for h in (0x3DBB5C, 0x2A8F47, 0xA6E8A9, 0x1E5B46)]
SEA, SEA2, SEA3, CORAL, CORAL2, SHELLP = [hexc(h) for h in (0x2F7DE0, 0x1C55B8, 0x8CC6FF, 0xFF7468, 0xE9503F, 0xFFE3D8)]
GOLD, GOLD2 = [hexc(h) for h in (0xFFC233, 0xDE9414)]
BERRYR, BERRY2, BERRY3, SAND, MINT = [hexc(h) for h in (0xC42A55, 0x8C1D43, 0xE2607A, 0xF3B9A2, 0x86F2B4)]
ROYAL, ROYAL2, BRASS, BRASS2 = [hexc(h) for h in (0x2D55D8, 0x1C378F, 0xF3B73C, 0xC98A1E)]


# ---------- tools
def turned(pts, parts, n=16, deg=40, out=None, a0=0.0, a1=360.0):
    """a turned thing, every ring with its own (colour, material); out(degrees) = how far the outline stands out there (1 = round); pts from below to above along the outside"""
    full = a1 - a0 >= 360; A = np.radians(a0 + (a1 - a0) * np.arange(n + (not full)) / n); f = np.ones(len(A)) if out is None else np.asarray(out(np.degrees(A)), float)
    P = np.stack([np.stack([r * f * np.sin(A), np.full(len(A), float(y)), r * f * np.cos(A)], 1) for r, y in pts])
    return smooth(join([grid(P[i:i + 2], closed=full, col=c, mat=m) for i, (c, m) in enumerate(parts)]), deg)


def way(th, el):
    """the direction at the angle th (0 = ahead, 90 = +x) and the height el, both in degrees"""
    a, b = np.radians(th), np.radians(el); return np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)])


def stand(th, el, turn=0.0):
    d = way(th, el); return to(d, (0, 0, 1) if abs(d[2]) < 0.9 else (0, 1, 0)) @ rot('y', turn)


def put(m, th, el, r=R0, turn=0.0):
    """stands a thing (y = up, foot at the origin) on the ball"""
    return m.turn(stand(th, el, turn)).move(*(way(th, el) * r))


def quat(R):
    w = np.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-3: return [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    v = np.sqrt(np.maximum(0, (np.diag(R) + 1) / 2)); return [v[0], v[1] * np.sign(R[0, 1] or 1), v[2] * np.sign(R[0, 2] or 1), 0.0]


def pad(name, col, y, start, near=True, out=None, floor=PEARL, mat='colour', z=7.35):
    """the plate for the van with its arm: start = where the arm leaves the planet"""
    n = 20 if near else 8; s = np.asarray(start, float); e = np.array([0, y - 0.14, z - 1.2])
    p = turned([(0, -0.28), (2.36, -0.06), (2.50, 0.14), (2.30, 0.21), (1.76, 0.10), (1.48, 0.10), (0, 0.10)] if near else [(2.4, -0.04), (2.35, 0.18), (1.8, 0.1), (1.35, 0.1), (0, 0.1)],
               [(METAL, 'metal'), (col, mat), (col, mat), (floor, 'shell'), (WAY, 'glow'), (floor, 'shell')] if near else [(col, mat), (PEARL, 'shell'), (WAY, 'glow'), (floor, 'shell')], n, 34)
    if not near: p = join([p, turned([(0, -0.25), (2.4, -0.04)], [(METAL, 'metal')], 8)])
    if out is not None:   # only the rim follows the outline, the ring stays round
        r = np.hypot(p.P[..., 0], p.P[..., 2]); a = np.degrees(np.arctan2(p.P[..., 0], p.P[..., 2])); k = 1 + (out(a) - 1) * sst(1.9, 2.3, r); p.P[..., 0] *= k; p.P[..., 2] *= k
    arm = tube(smoothpath([s, s * 0.55 + e * 0.45 + np.array([0, -0.35, 0]), e], 5 if near else 3), 0.24, 5 if near else 3, col=METAL, mat='metal', caps=False)
    return [dict(name=name + '_pad', parent=name, mesh=join([arm, p.move(0, y, z)])), dict(name=name + '_land', parent=name, at=[0, y + 0.10, z])]


def brick(w, h, d, col, mat='colour', foot=False):
    """a plain box, its foot at y 0 (10 triangles, with foot 12)"""
    a, b = w / 2, d / 2; q = np.array([(-a, b), (a, b), (a, -b), (-a, -b)]); m = grid(np.array([[(x, y, z) for x, z in q] for y in (0, h)]), closed=True, col=col, mat=mat, out=lambda p: p * [1, 0, 1]); f = lambda y: tris([[(q[0, 0], y, q[0, 1]), (q[1, 0], y, q[1, 1]), (q[2, 0], y, q[2, 1])], [(q[0, 0], y, q[0, 1]), (q[2, 0], y, q[2, 1]), (q[3, 0], y, q[3, 1])]], None, col, mat); return join([m, f(h)] + ([f(0).flip()] if foot else []))


def low(m, a=0.80, y0=-4.5, y1=1.5): return shade(m, lambda P, N: a + (1 - a) * sst(y0, y1, P[..., 1]))


def gear(R, d, teeth, col=BRASS, hub=ROYAL, near=True, mat='colour', tooth=0.17, inner=0.0):
    """a toothed wheel round the y axis, d thick, its middle at the origin; inner = it starts there (the middle hides in the ball), else it has a hub"""
    k = 4 if near else 2; n = teeth * k; h = d / 2; o = 1 - tooth * (np.floor((np.arange(n) + 0.5) % k) >= k / 2); b = 0.07 * R if inner else 0.10 * R; r0 = inner or R * 0.26; ru = max(r0, R * (0.95 - tooth) * 0.92)
    pts = [(r0, -h * 0.8), (R, -h * 0.7), (R, h * 0.45), (R - b, h), (r0, h * 0.8)] if near else [(r0 if inner else 0, -h), (R, -h * 0.6), (R, h * 0.6), (r0 if inner else 0, h)]; A = np.radians(np.arange(n) * 360 / n)
    P = np.array([np.stack([r * f * np.sin(A), np.full(n, y), r * f * np.cos(A)], 1) for r, y in pts for f in [o if r > R * 0.8 else np.ones(n)]]); m = smooth(grid(P, closed=True, col=col, mat=mat), 34)
    if near and not inner: m = join([m, turned([(R * 0.30, -h), (R * 0.34, 0), (R * 0.30, h * 1.3), (0, h * 1.45)], [(hub, 'colour')] * 3, 9, 50), turned([(0, -h), (R * 0.30, -h)], [(hub, 'colour')], 9)])
    return m


# ---------- 2: HOT & COLD. A planet opened like an apple (idea and colours: Blender C), rings of stone, lava and ice inside, its small heart sleeps between the halves
SANDC, STONE1, STONE2, CRUST, LAVA1, LAVA2, WARM, SNOW, SNOW2, ICEA, ICEB, ICEC, FROST = [hexc(h) for h in (0xF6C49C, 0xEA7F55, 0xD05A42, 0x7C2F3A, 0xFF5A1C, 0xFF8F3A, 0xE8622E, 0xF4F8FF, 0xC9DCFB, 0x9CCBFF, 0x5F9CF2, 0x3F6FD8, 0xBFE0FF)]


def arc(r, c, a, dip, w, n=7, sides=4, col=CRUST, flat=0.6):
    """a line on a ball of radius r round (angle, height) c: a degrees to both sides, its middle dip degrees lower (or higher)"""
    t = np.linspace(-1, 1, n); q = np.array([way(c[0] + a * x, c[1] - dip * (1 - x * x)) for x in t]); return tube(q * r, w, sides, col=col, mat='dark', up=q, flat=flat)


def hotcold(near=True):
    n = 21 if near else 9; B = 36.0; Rh = 3.95; hinge = np.array([0, 0, -3.7]); N = [dict(name='Hot', mesh=None)]; up = np.radians([4, 22, 42, 64, 90] if near else [5, 40, 90])
    def half(cols, skin, sg):
        flat = [(0, 1.50), (1.05, 1.30), (1.32, 0.10), (1.72, 0.06), (2.12, 0.10), (2.30, 0.24), (3.20, 0.24), (3.36, 0.02), (3.78, 0.02)] if near else [(1.3, 0.3), (2.15, 0.1), (3.3, 0.12), (3.8, 0.02)]
        m = turned(flat + [(Rh * np.cos(a), Rh * np.sin(a)) for a in up], list(cols) + [skin] * len(up), n, 36); return m.turn(rot('z', 90 if sg < 0 else -90))       # y goes to -x (fire, left in the picture) or +x (ice)
    G = lambda *a: [(c, m) for c, m in a]; col, gl, sh, dk = 'colour', 'glow', 'shell', 'dark'
    fire = [half(G((CRUST, dk), (CRUST, col), (LAVA2, gl), (LAVA1, gl), (CRUST, col), (STONE2, col), (STONE1, col), (SANDC, sh)) if near else G((LAVA2, gl), (STONE2, col), (SANDC, sh)), (STONE1, col), -1)]
    ice = [half(G((ICEC, col), (ICEC, col), (FROST, sh), (ICEB, col), (ICEB, col), (ICEA, col), (SNOW2, sh), (SNOW, sh)) if near else G((FROST, sh), (ICEA, col), (SNOW, sh)), (ICEA, sh), 1)]
    vol = turned([(2.0, -0.7), (1.35, 0.35), (0.92, 1.25), (0.84, 1.52), (0.60, 1.47), (0.50, 1.15), (0, 1.10)] if near else [(1.9, -0.5), (0.9, 1.45), (0.5, 1.2), (0, 1.15)], G((STONE2, col), (STONE2, col), (CRUST, dk), (CRUST, dk), (LAVA2, gl), (LAVA2, gl)) if near else G((STONE2, col), (LAVA2, gl), (LAVA2, gl)), 12 if near else 6, 50, (lambda a: 1 + 0.05 * np.sin(np.radians(a * 3)) + 0.04 * np.sin(np.radians(a * 5 + 40))) if near else None)
    V0 = (-62, 60); fire.append(put(vol, *V0, Rh - 0.12))
    st = lambda r: turned([(r * 1.12, -0.25), (r, 0.22), (r * 0.72, 0.40), (0, 0.42)] if near else [(r * 1.1, -0.2), (r * 0.8, 0.4), (0, 0.4)], G((STONE2, col), (SANDC, sh), (SANDC, sh)) if near else G((STONE2, col), (SANDC, sh)), 8 if near else 5, 50)
    for th, el, r in ((-9, 45, 0.46), (-16, -44, 0.62), (-54, -36, 0.70), (-86, 6, 0.80), (-128, 30, 0.72)) if near else ((-14, -24, 0.7), (-84, 8, 0.85)): fire.append(put(st(r), th, el, Rh - 0.05))
    if near:
        c0 = way(*V0) * (Rh - 0.12); Rv = stand(*V0)
        for a, end, w, sg in ((150, (-60, -14), 0.24, 1), (-60, (-122, -12), 0.24, -1)):
            q = Rv @ way(a, 0); d0 = unit(c0 + q * 1.62 + way(*V0) * 0.12); d1 = way(*end); side = unit(np.cross(d0, d1)) * sg; K = [c0 + q * 0.66 + way(*V0) * 1.53, c0 + q * 0.93 + way(*V0) * 1.32, c0 + q * 1.40 + way(*V0) * 0.38]
            for t, b in ((0.34, 0.08), (0.68, -0.07), (1.0, 0.0)): K.append(unit(d0 * (1 - t) + d1 * t + side * b) * (Rh + 0.03))
            path = smoothpath(K, 13); fire.append(tube(path, w * np.interp(np.linspace(0, 1, 13), [0, 0.2, 0.85, 0.94, 1], [0.7, 0.85, 1.05, 1.35, 0.9]), 4, col=LAVA2, mat='glow', up=unit(path), flat=0.45))
        for a, r in ((165, 0.30), (290, 0.26)): b = np.radians(a); p = [2.75 * np.sin(b), 2.75 * np.cos(b)]; fire.append(ball(r, 6, 3, col=SANDC, mat='shell').move(-0.20, p[0], p[1])); ice.append(turned([(0.15, -0.1), (0.19, 0.42), (0, 0.66)], G((ICEA, sh), (SNOW, sh)), 5, 20).turn(rot('z', 90 + 14)).move(0.26, p[0], p[1]))
    # ice: a cap of snow with drops, crystals, an igloo
    A = 22 if near else 9; R1 = Rh + 0.13; ax = way(90, 56); Rc = to(ax); rows = []
    for k, r in ((0.0, R1), (0.35, R1), (0.68, R1), (0.95, R1), (1.02, Rh - 0.06)) if near else ((0.0, R1), (0.6, R1), (1.0, Rh - 0.05)):
        a = 2 * np.pi * np.arange(A) / A; e = np.radians((50 + 7 * np.sin(4 * a) + 5 * np.sin(7 * a + 1)) * k); U = np.stack([np.sin(e) * np.sin(a), np.cos(e), np.sin(e) * np.cos(a)], 1) @ Rc.T; P = U * r; bad = P[:, 0] < 0.03; P[bad, 0] = 0.03; q = np.hypot(P[:, 1], P[:, 2]); P[bad, 1:] *= (np.sqrt(r * r - 9e-4) / q[bad])[:, None]; rows.append(P)
    ice.append(smooth(grid(np.array(rows), closed=True, col=SNOW, mat='shell', out=lambda p: p), 40))
    for i, (th, el, h, w, le) in enumerate(((78, 66, 2.4, 0.56, 0), (46, 56, 1.7, 0.47, 14), (112, 54, 1.8, 0.50, -10), (22, 66, 1.3, 0.42, -12), (84, 40, 1.3, 0.42, 20)) if near else ((78, 62, 2.4, 0.8, 0),)):
        ice.append(put(turned([(w * 0.86, -0.35), (w, h * 0.72), (0, h * 1.12)], G((ICEB if i % 2 else ICEA, 'shell'), (SNOW, 'shell')), 6 if near else 4, 20).turn(rot('z', le)), th, el, Rh, 17 * i))
    if near:
        ig = [ball(0.72, 10, 3, lo=-16, hi=90, col=SNOW, mat='shell').move(0, -0.02, 0), tube([(0, 0.05, 0.45), (0, 0.05, 0.95)], 0.40, 8, col=FROST, mat='shell', caps=False), turned([(0, 0), (0.33, 0)], G((DARK, dk)), 7).flip().turn(rot('x', 90)).move(0, 0.08, 0.93)]; ice.append(put(join(ig), 60, 2, Rh, 0))
    for nm, L, sg in (('Hot_fire', fire, -1), ('Hot_ice', ice, 1)):
        for q in L[1:]: q.P[..., 0] = sg * np.maximum(sg * q.P[..., 0], 0.012 if q.P[..., 0].max() * sg < 0 or np.abs(q.P[..., 0]).max() > 0.7 else -0.4)
        N.append(dict(name=nm, parent='Hot', at=hinge.tolist(), mesh=low(join(L), 0.84, -4, 1).move(*-hinge).turn(rot('y', sg * B))))
    if not near:
        for nm, c, sg in (('Hot_fire', CRUST, -1), ('Hot_ice', ICEC, 1)): o = next(q for q in N if q['name'] == nm); o['mesh'] = join([o['mesh'], turned([(0, 0.3), (1.3, 0.3)], [(c, 'dark' if sg < 0 else 'colour')], n).turn(rot('z', 90 if sg < 0 else -90)).move(*-hinge).turn(rot('y', sg * B))])
    # the heart: half warm, half cold, a ring between, its eyes are shut
    r = 1.22; m = 10 if near else 5; e = np.radians([4, 24, 38, 62, 90] if near else [4, 48, 90]); H = lambda c, sg: turned([(r * np.cos(x), r * np.sin(x)) for x in e], c, m, 60).turn(rot('z', 90 if sg < 0 else -90))
    ht = [H([(WARM, col), (LAVA2, col), (WARM, col), (WARM, col)] if near else [(WARM, col)] * 2, -1), H([(ICEA, col), (SNOW2, sh), (ICEA, col), (ICEA, col)] if near else [(ICEA, col)] * 2, 1)]
    ht.append(turned([(r - 0.10, -0.12), (r + 0.10, -0.08), (r + 0.10, 0.08), (r - 0.10, 0.12)], [(PEARL, 'shell'), (LIGHT, 'glow'), (PEARL, 'shell')], 18, 30).turn(rot('z', 90)) if near else turned([(r - 0.05, -0.12), (r + 0.12, 0), (r - 0.05, 0.12)], [(PEARL, 'shell')] * 2, 6, 30).turn(rot('z', 90)))
    if near: ht += [arc(r + 0.02, (s * 30, 6), 12, 9, 0.055) for s in (1, -1)] + [arc(r + 0.13, (0, -17), 7, 5, 0.05)]
    N.append(dict(name='Hot_heart', parent='Hot', at=[0, 0.75, 1.0], mesh=join(ht)))
    if near:
        sm = [ball(q, 7, 4, 1.1, 0.95, 1.1, col=PEARL, mat='shell').move(x, y, z) for q, x, y, z in ((0.55, 0, 0, 0), (0.72, -0.40, 0.78, 0.15), (0.46, 0.22, 1.50, -0.1))]
        N.append(dict(name='Hot_smoke', parent='Hot_fire', at=((way(*V0) * 5.95 - hinge) @ rot('y', -B).T).tolist(), mesh=join(sm)))
        sun = join([ball(0.58, 9, 5, col=LAVA, mat='glow')] + [turned([(0, -0.02), (0.21, 0.10), (0, 0.46)], [(LAVA2, col)] * 2, 4, 60).turn(to(way(a, 0))).move(*(way(a, 0) * 0.66)) for a in range(0, 360, 60)]).turn(rot('x', 70)); moon = join([ball(0.55, 9, 5, col=hexc(0xF4FBFF), mat='glow'), ringof(0.86, 0.07, 12, 3, FROST, 'shell').turn(rot('x', 24))])
        N.append(dict(name='Hot_ring', parent='Hot', at=[0, 1.2, 0], rot=quat(rot('z', 5)), mesh=join([sun.move(-7.2, 0, 1.0), moon.move(7.2, 0, -1.0)])))
    N += pad('Hot', PEARL, -2.7, (0, -1.6, -3.2), near, mat='shell', floor=SNOW2)
    if near:   # the end: the closed planet smiles and wears a ring of rainbow (its own root, the game shows it when the halves are shut)
        F = [arc(Rh + 0.03, (s * 24, 14), 10, -9, 0.15, 7) for s in (1, -1)] + [arc(Rh + 0.03, (0, -4), 25, 16, 0.17, 11)] + [put(turned([(0.42, -0.05), (0.36, 0.10), (0, 0.16)], G((CORAL, col), (CORAL, col)), 9, 60), s * 40, -3, Rh) for s in (1, -1)]
        k = 28; rb = [hexc(h) for h in (0xFF5A48, 0xFF9A3C, 0xFFD83C, 0x58CC6A, 0x4A8CF0)]; r0, dr = 5.1, 0.30; tp = [grid(np.array([[(q * np.sin(a), h, q * np.cos(a)) for a in 2 * np.pi * np.arange(k) / k] for q in (r0 + dr * (4 - i), r0 + dr * (5 - i))]), closed=True, col=c, mat='colour', out=lambda p, h=h: np.broadcast_to([0, h, 0], p.shape)) for i, c in enumerate(rb) for h in (0.07, -0.07)]
        eg = [turned([(r0 + dr * 5, -0.07), (r0 + dr * 5, 0.07)], G((rb[0], col)), k), turned([(r0, 0.07), (r0, -0.07)], G((rb[4], col)), k)]
        N += [dict(name='HotDone', mesh=None), dict(name='HotDone_smile', parent='HotDone', mesh=join(F)), dict(name='HotDone_rainbow', parent='HotDone', at=[0, 0, 0], rot=quat(rot('z', 11) @ rot('x', 43)), mesh=join(tp + eg))]
    return N


# ---------- 3: CARGO MOON. A pale moon full of parcels on every side, two yellow cranes
def parcel(w=1.0, h=0.8, d=1.0, col=CARD, tape=LEMON, near=True, free=False):
    """free = it hangs or drifts, so it has a bottom"""
    m = rbox(w, h, d, 0.10 * min(w, h, d) + 0.03, 1, col, 'colour', '' if free else '-y') if near else brick(w, h, d, col, 'colour', free).move(0, -h / 2, 0)
    if near and tape is not None:
        b = 0.13 * w; e = 0.025; q = np.array([(-b, 0), (b, 0)]); H, D = h / 2 + e, d / 2 + e; prof = [(-H + 0.12, D), (H - 0.07, D), (H, D - 0.07), (H, -D + 0.07), (H - 0.07, -D), (-H + 0.12, -D)]
        P = np.array([[(x, y, z) for x in (-b, b)] for y, z in prof]); m = join([m, smooth(grid(P, col=tape, mat='colour', out=lambda p: p * [0, 1, 1]), 50)])
    return m.move(0, h / 2, 0)


def crane(near=True, big=True):
    """(what turns, the hanging load with its rope, where it hangs): y = its axis, the arm goes to +z"""
    if not near: return join([brick(0.66, 3.0, 0.66, LEMON).move(0, -0.3, 0), brick(0.60, 0.60, 5.2, LEMON, foot=True).move(0, 2.70, 0.9), brick(0.95, 0.95, 0.9, PEARL, 'shell', True).move(0, 2.4, -1.5)]), join([brick(0.12, 0.9, 0.12, METAL, 'metal').move(0, -0.9, 0), parcel(1.05, 0.85, 1.05, CARD, LEMON, False, True).move(0, -1.75, 0)]), (0, 2.75, 2.95)
    L = [turned([(0.95, -0.35), (0.95, 0.10), (0.62, 0.32), (0, 0.33)], [(METAL, 'metal')] * 3, 10, 40), rbox(0.62, 2.9, 0.62, 0.12, 1, LEMON, 'colour', '-y').move(0, 1.60, 0), rbox(0.50, 0.46, 5.2, 0.12, 1, LEMON, 'colour').move(0, 3.00, 0.9), rbox(1.05, 0.95, 1.15, 0.20, 1, LEMON, 'colour').move(0, 2.50, 0.28), brick(0.84, 0.44, 0.10, DARK, 'dark').move(0, 2.38, 0.83), rbox(0.92, 0.95, 0.80, 0.16, 1, PEARL, 'shell').move(0, 2.85, -1.45)]
    if big: L += [tube([(0, 3.2, 3.1), (0, 4.0, 0.05), (0, 3.2, -1.45)], 0.07, 4, col=METAL, caps=False), lathe([(0.20, 3.1), (0.15, 3.95), (0, 4.15)], 6, LEMON, 'colour')]
    load = [tube([(0, 0.05, 0), (0, -0.80, 0)], 0.06, 4, col=METAL, caps=False), turned([(0.44, -1.06), (0.50, -0.88), (0.20, -0.74), (0, -0.72)], [(RED, 'colour'), (RED, 'colour'), (METAL, 'metal')], 9, 40), parcel(1.05, 0.85, 1.05, CARD, LEMON, near, True).move(0, -1.90, 0)]
    return join(L), join(load), (0, 2.82, 2.95)


def cargo(near=True):
    n = 19 if near else 9; N = [dict(name='Cargo', mesh=None)]; body = [low(globe(R0, np.linspace(-90, 90, 9 if near else 6), n, lambda i, j: (MOON, 'shell')))]; rng = np.random.default_rng(5)
    if near:
        for th, el, r in ((22, 26, 0.95), (-36, -16, 0.75), (-150, 8, 1.0)): body.append(put(turned([(r * 1.45, -0.22), (r * 1.15, 0.16), (r * 0.95, 0.10), (0, 0.04)], [(MOON, 'shell'), (MOON2, 'shell'), (MOON2, 'shell')], 10, 50), th, el))
    P = [(-22, 44, 1.6, 1.2, 1.4, 0), (-3, 58, 1.3, 1.0, 1.3, 1), (-58, 32, 1.6, 1.4, 1.6, 2), (-60, 2, 1.4, 1.1, 1.5, 0), (-88, 22, 1.8, 1.3, 1.5, 1), (-30, 12, 1.2, 0.9, 1.2, 1), (16, -10, 1.4, 1.1, 1.3, 0), (52, -30, 1.6, 1.2, 1.4, 2), (150, 34, 1.7, 1.3, 1.6, 0), (-128, 36, 1.6, 1.2, 1.5, 1), (-62, -36, 1.5, 1.2, 1.4, 1), (178, -18, 1.7, 1.3, 1.6, 1), (44, -8, 1.3, 1.0, 1.2, 1), (36, 56, 1.2, 0.9, 1.2, 2), (118, 44, 1.5, 1.2, 1.4, 0), (-160, 52, 1.4, 1.1, 1.3, 2), (112, -34, 1.5, 1.2, 1.5, 0)]
    if not near: P = P[:6] + P[7:10] + P[11:13] + P[14:15]
    CT = [(CARD, LEMON), (LEMON, PEARL), (PEARL, LEMON2)]
    for i, (th, el, w, h, d, c) in enumerate(P): body.append(put(parcel(w, h, d, *CT[c], near), th, el, R0 - (0.22 if near else 0.50), rng.uniform(-25, 25)))
    if near:
        for i, k, c in ((0, 0.72, 2), (2, 0.74, 0), (4, 0.7, 2)): th, el, w, h, d, _ = P[i]; body.append(put(parcel(w * k, h * k, d * k, *CT[c], near).turn(rot('y', 24)), th, el, R0 - 0.24 + h))
    N.append(dict(name='Cargo_body', parent='Cargo', mesh=join(body)))
    for i, (th, el, k, t) in enumerate(((40, 80, 0.95, -118), (74, 8, 0.80, 150))):
        a, b, e = crane(near, i == 0); N.append(dict(name='Cargo_crane_%d' % (i + 1), parent='Cargo', at=(way(th, el) * R0).tolist(), rot=quat(stand(th, el, t)), mesh=a.scale(k))); N.append(dict(name='Cargo_load_%d' % (i + 1), parent='Cargo_crane_%d' % (i + 1), at=[x * k for x in e], mesh=b.scale(k)))
    if near:
        r = [parcel(1.0 * s, 0.8 * s, 1.0 * s, *CT[i % 3], near, True).turn(rot('x', rng.uniform(-40, 40)) @ rot('z', rng.uniform(-40, 40))).move(6.9 * np.sin(a), rng.uniform(-0.3, 0.3), 6.9 * np.cos(a)) for i, (a, s) in enumerate(((-1.0, 1.0), (2.2, 1.1), (3.6, 0.9)))]
        N.append(dict(name='Cargo_ring', parent='Cargo', at=[0, 0, 0], rot=quat(rot('x', 12) @ rot('z', -10)), mesh=join(r)))
    return N + pad('Cargo', LEMON, -2.2, (0, -2.0, 3.1), near, z=8.0)


# ---------- 4: SKY RAIL CITY. A ball of glass towers with a rail all round it and a hover train
def tower(w, h, kind, near=True):
    """kind 0 = a round tower of green glass, 1 = a block of green glass between pearl corners, 2 = a pearl block with green windows; all with round tops"""
    if not near:
        if kind == 0: return turned([(w, -0.4), (w, h), (0, h + 0.5 * w)], [(LEAF3, 'colour'), (PEARL, 'shell')], 5, 50)
        return join([brick(w * 1.9, h + 0.4, w * 1.9, LEAF if kind == 1 else PEARL, 'colour' if kind == 1 else 'shell').move(0, -0.4, 0), brick(w * 1.3, 0.24 * w, w * 1.3, LEAF3 if kind == 2 else PEARL, 'shell').move(0, h, 0)])
    S, G1, G2 = (PEARL, 'shell'), (LEAF3, 'colour'), (LEAF, 'colour')
    if kind == 0: f = [0.34, 0.42, 0.72, 0.79] if h > 1.7 else [0.44, 0.58]; b = [G1, S, G2, S, G1] if h > 1.7 else [G1, S, G2]; return turned([(w, -0.45)] + [(w, h * x) for x in f] + [(w * 0.97, h), (w * 0.72, h + 0.34 * w), (0, h + 0.56 * w)], b + [S, G2], 10, 46)
    c = 0.30 * w; q = np.array([(w - c, w), (w, w - c), (w, -w + c), (w - c, -w), (-w + c, -w), (-w, -w + c), (-w, w - c), (-w + c, w)]); k = max(1, round(h / 0.85)); Y = [-0.45] + [h * (i + 1) / k for i in range(k)]; L = []; P = np.array([[(x, y, z) for x, z in q] for y in Y])
    for i in range(k):
        for odd in (0, 1):       # odd = the flat sides, else the corners
            a, m = ((S if not odd else (G1 if i % 2 else G2)) if kind == 1 else (S if odd == 0 or i % 2 == 0 else G2)); L += [grid(np.stack([P[i:i + 2, j], P[i:i + 2, (j + 1) % 8]], 1), col=a, mat=m, sign=1) for j in range(8) if j % 2 == odd]
    m = join(L); f = np.sum(np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0]) * (m.P.mean(1) - [0, h / 2, 0])); m = smooth(m if f > 0 else m.flip(), 24)
    R = np.array([[(x * s, y, z * s) for x, z in q] for y, s in ((h, 1), (h + 0.24 * w, 0.84), (h + 0.42 * w, 0))]); return join([m, smooth(join([grid(R[i:i + 2], closed=True, col=PEARL if i == 0 else LEAF, mat='shell' if i == 0 else 'colour', out=lambda p: p - [0, h - 1, 0]) for i in range(2)]), 60)])


def garden(r, near=True):
    """a round park on its own plate: lawn, trees, a small pond"""
    if not near: return join([turned([(r, -0.3), (r * 1.05, 0.2), (0, 0.22)], [(PEARL, 'shell'), (LEAF3, 'colour')], 7, 40), ball(0.55, 5, 3, col=LEAF, mat='colour').move(0.1, 0.65, 0)])
    L = [turned([(r * 0.8, -0.35), (r * 1.06, 0.10), (r * 1.02, 0.24), (r * 0.90, 0.20), (0, 0.26)], [(PEARL, 'shell'), (PEARL, 'shell'), (PEARL, 'shell'), (LEAF3, 'colour')], 13, 40), turned([(0.36, 0.20), (0.32, 0.28), (0, 0.29)], [(PEARL, 'shell'), (ICEB, 'colour')], 8, 40).move(0.32 * r, 0, 0.45 * r)]
    for x, z, k, c in ((-0.36, 0.30, 0.42, LEAF), (0.30, -0.36, 0.50, LEAF2), (-0.42, -0.36, 0.34, LEAF)): L += [ball(k, 7, 4, 1, 1.08, 1, col=c, mat='colour').move(x * r, 0.30 + k * 1.25, z * r), tube([(x * r, 0.1, z * r), (x * r, 0.42 + k * 0.4, z * r)], 0.08, 3, col=CARD2, mat='colour', caps=False)]
    return join(L)


def city(near=True):
    N = [dict(name='City', mesh=None)]; r0 = 3.15; body = [low(globe(r0, np.linspace(-90, 90, 7 if near else 5), 17 if near else 7, lambda i, j: (PEARL, 'shell')), 0.80)]
    T = [(0, 90, 0.92, 3.9, 0), (10, 58, 0.74, 2.0, 1), (84, 58, 0.66, 2.9, 2), (152, 58, 0.78, 1.5, 0), (216, 60, 0.70, 2.7, 1), (300, 57, 0.80, 3.0, 1), (4, 21, 0.72, 0.9, 2), (-72, 24, 0.70, 2.0, 0), (84, 20, 0.80, 1.2, 1), (128, 26, 0.66, 2.3, 2), (178, 24, 0.80, 1.1, 1), (-122, 24, 0.74, 1.6, 2),
         (56, -14, 0.62, 1.4, 0), (-28, -18, 0.62, 0.8, 1), (-92, -14, 0.70, 1.0, 1), (108, -18, 0.66, 0.9, 2), (-154, -14, 0.70, 1.5, 0), (18, -44, 0.56, 0.7, 2), (-68, -46, 0.62, 1.0, 0)]
    if not near: T = [T[i] for i in (0, 1, 2, 4, 5, 7, 12, 14)]
    for i, (th, el, w, h, k) in enumerate(T): body.append(put(tower(w, h, k, near), th, el, r0 - 0.05, 14 * (i % 3 - 1)))
    for th, el, r in ((-36, 25, 0.98), (43, 26, 1.02)): body.append(put(garden(r, near), th, el, r0 + 0.12))
    if near: body.append(ringof(0.80, 0.09, 12, 4, LIGHT, 'glow').move(0, r0 + 4.95, 0)); body.append(tube([(0, r0 + 4.2, 0), (0, r0 + 5.5, 0)], np.array([0.16, 0.07]), 6, col=METAL))
    N.append(dict(name='City_body', parent='City', mesh=join(body))); Rr = 6.0; q = rot('x', 14) @ rot('z', 8); m = 30 if near else 13
    a = 2 * np.pi * np.arange(m) / m; pr = [(-0.32, -0.02), (0, -0.22), (0.32, -0.02), (0.13, 0.12), (-0.13, 0.12)] if near else [(-0.32, -0.1), (0.32, -0.1), (0, 0.14)]; PR = [(PEARL, 'shell'), (PEARL, 'shell'), (LEAF, 'colour'), (WAY, 'glow'), (LEAF, 'colour')] if near else [(PEARL, 'shell'), (LEAF, 'colour'), (LEAF, 'colour')]
    P = np.array([[((Rr + u) * np.sin(t), v, (Rr + u) * np.cos(t)) for t in a] for u, v in pr + pr[:1]]); rail = smooth(join([grid(P[i:i + 2], closed=True, col=c, mat=mm, sign=1) for i, (c, mm) in enumerate(PR)]), 40)
    v = rail.P.mean(1); w = v - v * [1, 0, 1] * (Rr / np.hypot(v[:, 0], v[:, 2]))[:, None]; rail = rail if np.sum(np.cross(rail.P[:, 1] - rail.P[:, 0], rail.P[:, 2] - rail.P[:, 0]) * w) > 0 else rail.flip()
    if near: rail = join([rail] + [tube([(np.sin(t) * 2.8, -0.12, np.cos(t) * 2.8), (np.sin(t) * 5.85, -0.10, np.cos(t) * 5.85)], np.array([0.20, 0.11]), 5, col=METAL, caps=False) for t in np.radians([-52, 74, 196])])       # three struts
    N.append(dict(name='City_rail', parent='City', rot=quat(q), mesh=rail)); W = []
    for i in range(3 if near else 1):       # the hover train; it drives to where the angle grows
        t = 0.98 - i * 0.31; R = rot('y', np.degrees(t) + 90); w = join([rbox(0.92, 0.84, 1.62, 0.28, 1, PEARL, 'shell'), rbox(0.97, 0.30, 1.16, 0.08, 1, GLASSY, 'dark').move(0, 0.10, 0)] + ([ball(0.34, 7, 4, 1.05, 0.72, 1, col=GLASSY, mat='dark').move(0, 0.06, 0.60)] if i == 0 else [])) if near else brick(0.9, 0.8, 3.6, PEARL, 'shell', True).move(0, -0.4, 0)
        W.append(w.turn(R).move(Rr * np.sin(t), 0.66, Rr * np.cos(t)))
    N.append(dict(name='City_train', parent='City', rot=quat(q), mesh=join(W)))
    return N + pad('City', LEAF, -0.4, (0, -0.4, 2.8), near, z=8.6)


# ---------- 5: BUBBLE OCEAN. A drop of sea in an open shell, coral on its rim, a small whale jumps over it
def twig(h, w, seed, near=True, col=CORAL, arms=3):
    """a coral of thick round fingers"""
    rng = np.random.default_rng(seed); s = 5 if near else 3; L = [tube(smoothpath([(0, -0.3, 0), (0.06, h * 0.45, 0), (-0.05, h, 0.05)], 3), w * np.array([1.15, 1.0, 0.74]), s, col=col, mat='colour')]
    for i in range(arms if near else 1):
        a = i * 2.2 + rng.uniform(-0.3, 0.3); y = h * (0.24 + 0.17 * i); d = np.array([np.sin(a), 0, np.cos(a)]); k = h * rng.uniform(0.34, 0.46); L.append(tube([(0, y, 0), tuple(d * k * 0.72 + [0, y + k * 0.30, 0]), tuple(d * k * 0.92 + [0, y + k * 1.0, 0])], w * np.array([0.8, 0.78, 0.62]), s, col=col, mat='colour'))
    return join(L)


def fish(near=True, col=LEMON, col2=CORAL, band=PEARL):
    """one round fish, 1 m long, swims to +z"""
    b = ball(0.5, 7, 5, 0.52, 0.95, 0.78, col=col, mat='colour').turn(rot('x', 90)); z = b.P.mean(1)[:, 2]; b.C[(z > -0.12) & (z < 0.14)] = band; L = [b, turned([(0.06, 0), (0.36, 0.40), (0, 0.27)], [(col2, 'colour')] * 2, 6, 60).scale((0.28, 1, 1)).turn(rot('x', -90)).move(0, 0.02, -0.38), turned([(0.24, 0), (0, 0.30)], [(col2, 'colour')], 5, 60).scale((0.28, 1, 1)).move(0, 0.30, -0.08)] + [ball(0.09, 5, 3, col=DARK, mat='dark').move(s * 0.21, 0.10, 0.28) for s in (1, -1)]; return join(L)


def ocean(near=True):
    N = [dict(name='Ocean', mesh=None)]; n = 21 if near else 10; el = np.array([-60, -38, -18, 0, 16, 32, 48]) if near else np.array([-60, -25, 10, 45]); prof = [(4.35 * np.cos(np.radians(e)), 4.35 * np.sin(np.radians(e))) for e in el] + ([(2.15, 4.05), (1.25, 4.85), (0.52, 5.62), (0, 6.12)] if near else [(1.6, 4.5), (0, 6.1)])
    drop = turned(prof, [(SEA, 'colour')] * (len(prof) - 1), n, 80); b = np.maximum(drop.P[..., 1] - 3.0, 0); drop.P[..., 0] += 0.085 * b ** 2; drop = smooth(drop, 80); t = sst(-3.5, 5.6, drop.P[..., 1])[..., None]; body = []
    if near:       # one looks into the sea: the far wall of the drop shines blue from inside, clear water in front of it
        wall = drop.flip(); t = sst(-3.5, 5.6, wall.P[..., 1])[..., None]; wall.C = hexc(0x1546A8) * (1 - t) ** 2 + hexc(0x2B78DE) * 2 * t * (1 - t) + hexc(0x7CC0FF) * t ** 2; wall.m[:] = MATS.index('glow'); N.append(dict(name='Ocean_sea', parent='Ocean', mesh=wall)); w = drop.copy(); w.C = np.broadcast_to(hexc(0x9FD4FF), w.P.shape).copy(); w.m[:] = MATS.index('glass'); N.append(dict(name='Ocean_water', parent='Ocean', mesh=w.scale(1.004)))
        inn = [turned([(3.55, -2.40), (2.9, -1.95), (1.6, -1.62), (0, -1.50)], [(SAND, 'shell'), (hexc(0xFBE3B4), 'shell'), (hexc(0xFBE3B4), 'shell')], 14, 70)]
        for x, z, h, w_, sd, c in ((-1.75, 0.5, 2.3, 0.27, 11, CORAL), (1.95, -0.5, 2.9, 0.30, 12, CORAL2), (0.2, -1.9, 1.9, 0.26, 13, LEMON)): inn.append(twig(h, w_, sd, True, c, 3 if sd == 12 else 2).move(x, -1.75, z))
        inn += [ball(0.52, 7, 3, 1, 0.75, 1, lo=0, col=CORAL2, mat='colour').move(-0.7, -1.68, 1.75), ball(0.44, 7, 3, 1, 0.8, 1, lo=0, col=LEAF, mat='colour').move(2.4, -1.85, 1.2)]
        cl_ = turned([(0, -0.02), (0.42, 0.10), (0.66, 0.36), (0.38, 0.20), (0, 0.10)], [(PEARL, 'shell'), (PEARL, 'shell'), (SHELLP, 'shell'), (SHELLP, 'shell')], 9, 50); inn += [cl_.move(0.75, -1.62, 1.55), cl_.turn(rot('x', -72)).move(0.75, -1.42, 1.10), ball(0.30, 9, 6, col=LIGHT, mat='glow').move(0.75, -1.20, 1.60)]        # the light: a pearl that shines in its shell
        N.append(dict(name='Ocean_life', parent='Ocean', mesh=join(inn)))
        R2 = 2.35; N.append(dict(name='Ocean_fish', parent='Ocean', at=[0, 0.9, 0], mesh=join([fish(True, ROYAL, PEARL).scale(1.35).turn(rot('y', 48 + 90)).move(R2 * np.sin(np.radians(48)), 0.35, R2 * np.cos(np.radians(48))), fish(True, PEARL, ROYAL, ROYAL).scale(1.15).turn(rot('y', -22 + 90)).move(R2 * np.sin(np.radians(-22)), 1.25, R2 * np.cos(np.radians(-22)))])))
    else: drop.C = hexc(0x1F58BE) * (1 - t) ** 2 + hexc(0x3F8CEA) * 2 * t * (1 - t) + hexc(0x96D0FF) * t ** 2; drop.m[:] = MATS.index('glow'); k = drop.P.mean(1)[:, 1] < -1.4; drop.C[k] = hexc(0xE9C9A8); body.append(drop)
    # the shell: sixteen ribs in two colours, a wavy rim
    ribs = 12; m = ribs * 2 if near else 12; A = 2 * np.pi * np.arange(m) / m; rib = np.where(np.arange(m) % 2 == 0, 1.0, 0.0) if near else np.zeros(m); rows = []
    for r, y, k, o in ((0, -5.05, 0, 1), (2.3, -4.75, 0.10, 1), (4.1, -3.45, 0.22, 1), (5.15, -1.75, 0.34, 1), (5.05, -1.62, 0.34, 0), (3.45, -2.45, 0.0, 0)) if near else ((0, -5.0, 0, 1), (4.0, -3.5, 0, 1), (5.2, -1.6, 0, 1), (3.3, -2.3, 0, 0)):
        q = r + k * rib; rows.append(np.stack([q * np.sin(A), y + k * rib * (0.5 if r > 5 else 0.2), q * np.cos(A)], 1))
    rows = np.array(rows); nr = len(rows) - 1; C2 = np.concatenate([rows, rows[:, :1]], 1); L = [grid(C2[i:i + 2, j:j + 2], col=(CORAL if i == nr - 2 else SHELLP if i == nr - 1 else hexc(0xFFB9AC) if j // (2 if near else 1) % 2 else PEARL), mat='colour' if i == nr - 2 else 'shell', sign=1) for i in range(nr) for j in range(m)]
    body.append(low(smooth(join(L), 60), 0.82, -5, -2))
    C = [(-62, 2.2, 0.30, 1), (66, 2.4, 0.32, 2), (178, 2.3, 0.32, 3)] if near else [(-56, 2.4, 0.45, 1), (62, 2.5, 0.45, 2), (175, 2.4, 0.45, 3)]
    for th, h, w, sd in C: body.append(twig(h, w, sd, near, CORAL if sd % 2 else CORAL2).turn(rot('y', th) @ rot('x', 20)).move(*(way(th, 0) * 4.66 + [0, -1.90, 0])))
    N.append(dict(name='Ocean_body', parent='Ocean', mesh=join(body)))
    # the whale: rounder and smaller than the van, blue back, pearl belly
    s = 1.45; w = ball(1.0, 9 if near else 6, 7 if near else 4, 0.86, 0.78, 1.18, col=SEA2, mat='colour'); lo_ = w.P.mean(1)[:, 1] < -0.14; w.C[lo_] = PEARL; w.m[lo_] = 0; W = [w]
    if near: W += both(ball(0.13, 6, 3, col=WHITE_, mat='shell').move(0.76, 0.10, 0.62)), both(ball(0.075, 5, 3, col=DARK, mat='dark').move(0.86, 0.11, 0.68)), both(ball(0.42, 6, 3, 1.0, 0.22, 0.55, col=SEA2, mat='colour').turn(rot('z', -28)).move(0.95, -0.35, 0.10)), lathe([(0.10, 0.70), (0.14, 0.98), (0.30, 1.22), (0, 1.12)], 6, hexc(0xE4F4FF), 'shell').move(0, 0, 0.25)
    ta = [tube(smoothpath([(0, 0, 0.15), (0, 0.05, -0.55), (0, 0.38, -1.05)], 4), np.array([0.50, 0.36, 0.22, 0.13]), 7 if near else 4, col=SEA2, mat='colour'), both(ball(0.46, 6 if near else 4, 3 if near else 2, 1.0, 0.22, 0.55, col=SEA2, mat='colour').turn(rot('y', 26) @ rot('z', 14)).move(0.38, 0.46, -1.18))]
    t = np.radians(-38); Rw = np.array([[0, np.sin(t), np.cos(t)], [1, 0, 0], [0, np.cos(t), -np.sin(t)]])       # on the circle round the drop, its back outwards, swimming to where the angle grows
    N += [dict(name='Ocean_orbit', parent='Ocean', at=[0, 0.3, 0], rot=quat(rot('x', -78))), dict(name='Ocean_whale', parent='Ocean_orbit', at=[7.5 * np.sin(t), 0, 7.5 * np.cos(t)], rot=quat(Rw), mesh=join(W).scale(s)), dict(name='Ocean_tail', parent='Ocean_whale', at=[0, 0.02 * s, -0.95 * s], mesh=join(ta).scale(s))]
    if near:
        rng = np.random.default_rng(3); bub = [ball(r, 8, 5, col=hexc(0xDDF1FF), mat='shell').move(*(way(th, e) * d)) for th, e, d, r in ((66, 20, 5.9, 0.50), (52, 34, 6.0, 0.30))]
        N.append(dict(name='Ocean_ring', parent='Ocean', mesh=join(bub)))
    return N + pad('Ocean', CORAL, -2.0, (0, -3.0, 3.7), near, out=lambda a: 1 + 0.05 * np.cos(np.radians(a * 10)), floor=SHELLP, z=8.2)


# ---------- 6: THE GIANT'S WORKSHOP. The hand of the sleeping giant holds the ball, on top his box of tools
def digit(r, l0, l1, near=True, R=4.72):
    """one finger that lies round the ball (radius R), in the plane x = 0: from the angle l0 to l1 below / above the horizon on the side of +z; its root is the origin"""
    s = 8 if near else 4; S = np.array([0, 0.02, 0.30, 0.34, 0.40, 0.62, 0.66, 0.72, 0.93, 1.0]) if near else np.array([0, 0.36, 0.68, 1.0]); a = np.radians(l0 + (l1 - l0) * S); Q = np.stack([np.zeros(len(a)), np.sin(a), np.cos(a)], 1); k = np.array([0.9, 1.08, 1.02, 0.84, 1.0, 0.95, 0.78, 0.92, 0.84, 0.52]) if near else np.array([1.0, 1.0, 0.95, 0.65])
    m = tube(Q * R, r * k, s, col=GOLD, mat='colour', up=Q, flat=1.0)
    if near:
        c = np.degrees(np.arctan2(m.P.mean(1)[:, 1], m.P.mean(1)[:, 2])); u = (c - l0) / (l1 - l0)
        for x0, x1 in ((0.30, 0.40), (0.62, 0.72)): w = (u > x0) & (u < x1); m.C[w] = DARK; m.m[w] = MATS.index('dark')
        w = u > 0.86; m.C[w] = PEARL; m.m[w] = 0
    return smooth(m, 62), Q[0] * R


def giant(near=True):
    N = [dict(name='Giant', mesh=None)]; Rb = 3.95; h = 2.72; body = [low(globe(Rb, [-52, -34, -17, 2, 8, 26, 44] if near else [-50, -20, 10, 44], 20 if near else 9, lambda i, j: (GOLD, 'colour') if near and i == 3 else (PEARL, 'shell')), 0.78)]; y = h + 0.10
    body.append(turned([(3.05, h - 0.14), (3.85, h + 0.10), (3.92, h + 0.26), (3.70, h + 0.26), (3.1, y), (0, y)] if near else [(3.05, h - 0.1), (3.9, h + 0.2), (0, y)], [(METAL, 'metal'), (GOLD, 'colour'), (GOLD, 'colour'), (METAL, 'metal'), (CREAM, 'shell')] if near else [(GOLD, 'colour'), (CREAM, 'shell')], 24 if near else 10, 34))
    # the box of tools
    bx = [rbox(3.9, 1.35, 1.9, 0.22, 1, GOLD, 'colour', '-y').move(0, 0.675, 0)]
    if near:
        bx += [brick(3.4, 0.06, 1.45, DARK, 'dark').move(0, 1.34, 0), rbox(4.0, 0.26, 2.0, 0.08, 1, PEARL, 'shell').move(0, 0.52, 0), rbox(0.66, 0.60, 0.22, 0.08, 1, METAL, 'metal').move(0, 0.86, 0.98), rbox(3.9, 0.22, 1.0, 0.09, 1, GOLD, 'colour').turn(rot('x', 58)).move(0, 1.70, -1.14)]
        bx.append(tube(smoothpath([(-1.72, 1.20, 0), (-1.60, 2.25, 0), (-1.1, 2.62, 0), (1.1, 2.62, 0), (1.60, 2.25, 0), (1.72, 1.20, 0)], 9), 0.13, 6, col=DARK, mat='dark', caps=False))
        sp = join([rbox(0.34, 2.2, 0.20, 0.08, 1, METAL, 'metal', '-y').move(0, 1.1, 0), join([turned([(0.27, -0.11), (0.56, -0.11), (0.56, 0.11), (0.27, 0.11), (0.27, -0.11)], [(METAL, 'metal')] * 4, 9, 30, None, 38, 322)] + [grid(np.array([[(q * np.sin(a), y, q * np.cos(a)) for q in (0.27, 0.56)] for y in (-0.11, 0.11)]), col=METAL, mat='metal', out=lambda p, a=a, k=k: np.broadcast_to([k * np.cos(a), 0, -k * np.sin(a)], p.shape)) for a, k in ((np.radians(38), -1), (np.radians(322), 1))]).turn(rot('x', 90) @ rot('y', 180)).move(0, 2.55, 0)]); bx.append(sp.turn(rot('z', 13)).move(-0.85, 1.15, 0.12))
        bx.append(join([tube([(0, 0, 0), (0, 1.9, 0)], np.array([0.13, 0.15]), 6, col=RED, mat='colour'), rbox(1.15, 0.50, 0.50, 0.12, 1, METAL, 'metal').move(0, 2.05, 0)]).turn(rot('z', -14)).move(0.55, 1.1, -0.1))
        bx.append(join([tube([(0, 0, 0), (0, 0.9, 0)], 0.09, 5, col=METAL), lathe([(0.24, 0.8), (0.30, 1.1), (0.24, 1.6), (0, 1.72)], 7, RED, 'colour')]).turn(rot('z', -4)).move(1.35, 1.2, 0.3))
    else: bx = [brick(3.9, 1.4, 1.9, GOLD), brick(0.4, 2.2, 0.3, METAL, 'metal').turn(rot('z', 13)).move(-0.7, 1.2, 0), brick(0.24, 1.5, 0.24, RED).move(0.9, 1.3, 0), brick(1.2, 0.55, 0.55, METAL, 'metal', True).move(0.9, 2.7, 0)]
    body.append(join(bx).turn(rot('y', -12)).move(-0.35, y, -0.35))
    # palm and wrist of the hand under the ball
    palm = Body(-5.9, -2.0, -4.0, 3.35, 2.7, 3.2, 2.8, 2.0, 2.4, z0=-0.45); r, c = (7, 16) if near else (4, 8); pm = palm.skin(palm.heights(r, -90, 46), np.arange(c) * 360 / c, GOLD, 'colour'); body.append(low(pm, 0.82, -5.9, -3))
    wr = [(1.25, 0), (1.55, 0.3), (1.55, 1.0), (1.30, 1.2), (1.30, 1.45), (1.62, 1.65), (1.72, 2.5), (1.35, 2.7)] if near else [(1.5, 0), (1.6, 2.6)]; w = turned(wr, [(DARK, 'dark'), (GOLD, 'colour'), (DARK, 'dark'), (DARK, 'dark'), (DARK, 'dark'), (PEARL, 'shell'), (METAL, 'metal')] if near else [(PEARL, 'shell')], 12 if near else 6, 40); e = turned([(0, 0), (1.35 if near else 1.6, 0)], [(METAL, 'metal')], 12 if near else 6)
    d = unit(np.array([0.35, -1.0, -0.35])); w = w.turn(to(d)).move(*(np.array([0.1, -5.1, -0.7]))); body.append(w); body.append(e.flip().turn(to(d)).move(*(np.array([0.1, -5.1, -0.7]) + d * (2.7 if near else 2.6))))
    for th in (-14, 14, 176) if near else (): body.append(put(turned([(0.62, -0.10), (0.56, 0.12), (0.42, 0.10), (0, 0.06)], [(GOLD, 'colour'), (GOLD, 'colour'), (LIGHT, 'glow')], 10, 40), th, 26, Rb))
    N.append(dict(name='Giant_body', parent='Giant', mesh=join(body)))
    for i, (th, l0, l1, rr) in enumerate(((-36, -54, 16, 0.70), (-70, -52, 28, 0.78), (-104, -52, 28, 0.76), (-138, -54, 16, 0.68))):
        m, o = digit(rr, l0, l1, near); R = rot('y', th); N.append(dict(name='Giant_finger_%d' % (i + 1), parent='Giant', at=(R @ o).tolist(), rot=quat(R), mesh=m.move(*-o)))
    m, o = digit(0.86, -50, 12, near); R = rot('y', 52); N.append(dict(name='Giant_thumb', parent='Giant', at=(R @ o).tolist(), rot=quat(R), mesh=m.move(*-o)))
    if near: g = gear(1.15, 0.42, 7, METAL, GOLD, mat='metal', tooth=0.22); N.append(dict(name='Giant_gear', parent='Giant', at=[2.45, y + 1.05, 0.55], rot=quat(rot('y', -20) @ rot('x', 90)), mesh=g))
    return N + pad('Giant', GOLD, -2.5, (0, -1.5, 2.9), near)


# ---------- 7: NEON CANYON. A ball of rock in layers, one straight canyon right through its middle with signs of light on both walls, gliders fly through, two rings of light
SANDY, SANDY2, ROSE = [hexc(h) for h in (0xFFDDA8, 0xF4C27C, 0xE86A80)]


def shop(kind):
    """a sign of light, 0.9 wide, looks to +z; pictures only"""
    L = [rbox(0.98, 0.76, 0.16, 0.06, 1, DARK, 'dark')]; f = lambda T, c: tris([[(x, y, 0.095) for x, y in t] for t in T], None, c, 'glow'); z = lambda t: t if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else t[::-1]
    if kind == 0: L += [f([z(t) for k in (-0.22, 0.10) for t in ([(k - 0.10, 0.26), (k + 0.04, 0.26), (k + 0.20, 0)], [(k - 0.10, 0.26), (k + 0.20, 0), (k + 0.06, 0)], [(k - 0.10, -0.26), (k + 0.04, -0.26), (k + 0.20, 0)], [(k - 0.10, -0.26), (k + 0.20, 0), (k + 0.06, 0)])], WAY)]       # two arrows: the way
    elif kind == 1: a = [(np.sin(k * np.pi / 5) * (0.30 if k % 2 == 0 else 0.13), np.cos(k * np.pi / 5) * (0.30 if k % 2 == 0 else 0.13)) for k in range(10)]; L.append(f([z([(0, 0), a[k], a[(k + 1) % 10]]) for k in range(10)], hexc(0xFFB0C4)))      # a star
    else: L.append(turned([(0.17, 0.095), (0.28, 0.095)], [(MINT, 'glow')], 10).flip().turn(rot('x', 90)))        # a ring
    return join(L)


def glider(near=True):
    if not near: return brick(0.9, 0.2, 0.6, PEARL, 'shell', True)
    w = np.array([(-0.62, -0.30), (0, 0.40), (0.62, -0.30), (0, -0.14)]); g = join([tris([[(x, h, z) for x, z in (w[0], w[1], w[3])], [(x, h, z) for x, z in (w[1], w[2], w[3])]], None, c, 'colour') for h, c in ((0.0, BERRYR), (-1e-4, BERRY3))]); i3 = np.hypot(g.P[..., 0], g.P[..., 2] + 0.14) < 1e-6; g.P[..., 1] = np.where(g.P[..., 1] > -5e-5, 0.02 + 0.07 * i3, 0.02 - 0.07 * i3); up_ = g.C[:, 0, 1] == BERRYR[1]
    f = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0])[:, 1] * np.where(up_, 1, -1); g = join([g.keep(f > 0), g.keep(f <= 0).flip()]); g = join([g, tris([[(-0.62, 0.02, -0.30), (0, 0.09, -0.14), (0, -0.05, -0.14)], [(0.62, 0.02, -0.30), (0, -0.05, -0.14), (0, 0.09, -0.14)]], None, BERRY2, 'colour')]); return join([g, ball(0.17, 6, 4, 1, 1, 2.0, col=PEARL, mat='shell').move(0, 0.08, 0.02), ball(0.09, 5, 3, col=MINT, mat='glow').move(0, 0.06, -0.36)])


def neon(near=True):
    N = [dict(name='Neon', mesh=None)]; R = 4.5; m = 9 if near else 4; g = 0.17 if near else 0.0; e = 0.20; fl = -1.75
    B = [(-4.5, -3.15, BERRY2, 0), (-3.15, fl, BERRYR, 0), (fl, -0.45, SANDY, 1.28), (-0.45, 0.95, ROSE, 1.32), (0.95, 2.20, BERRYR, 1.36), (2.20, 3.35, SANDY, 1.40)]; w0 = 1.28
    def loop(y, d, w, s):          # the outline of one half at the height y: along the ball from the front corner to the back one, then back along the wall
        r = np.sqrt(max(R * R - y * y, 0.01)) - d; w = w + d; f0 = np.arcsin(w / r); f = np.linspace(f0, np.pi - f0, m); return np.concatenate([np.stack([s * r * np.sin(f), np.full(m, y), r * np.cos(f)], 1), [[s * w, y, 0]]])
    body = []
    for s in (1, -1):
        rows, cols = [], []
        for y0, y1, c, w in B[2:]:
            if near: rows += [loop(y0, g, w, s), loop(y0 + e, 0, w, s), loop(y1 - e, 0, w, s)]; cols += [c] * 3
            else: rows.append(loop(y0, 0, w, s)); cols.append(c)
        T = loop(B[-1][1], g, B[-1][3], s); rows += [T, np.repeat(T.mean(0)[None], len(T), 0)]; cols.append(SANDY2); P = np.array(rows); h = join([grid(P[i:i + 2], closed=True, col=c, mat='shell' if c is SANDY or c is SANDY2 else 'colour', sign=1) for i, c in enumerate(cols)])
        c0 = np.array([s * 2.6, 1.0, 0]); h = h if np.sum(np.cross(h.P[:, 1] - h.P[:, 0], h.P[:, 2] - h.P[:, 0]) * (h.P.mean(1) - c0)) > 0 else h.flip(); body.append(smooth(h, 36))
    def full(y, d):                # below the canyon: once all round
        a, b = loop(fl, g, w0, 1)[:m], loop(fl, g, w0, -1)[:m][::-1]; r = np.sqrt(max(R * R - y * y, 0)) - d; r1 = np.sqrt(R * R - fl * fl) - g; X = np.concatenate([a, [[0, 0, -r1]], b, [[0, 0, r1]]]); X = X * [max(r, 0) / r1, 0, max(r, 0) / r1]; X[:, 1] = y; return X
    rows = [full(-4.5, 0), full(-4.15, 0), full(-3.15 - e, 0), full(-3.15, g), full(-3.15 + e, 0), full(fl - e, 0), full(fl, g)] if near else [full(-4.5, 0), full(-3.15, 0), full(fl, 0)]; cols = [BERRY2] * 3 + [BERRYR] * 3 if near else [BERRY2, BERRYR]
    P = np.array(rows); body.append(smooth(join([grid(P[i:i + 2], closed=True, col=c, mat='colour', out=lambda p: p + [0, 1.0, 0]) for i, c in enumerate(cols)]), 36))
    r1 = np.sqrt(R * R - fl * fl) - g; w = w0 + g; zc = np.sqrt(r1 * r1 - w * w); body.append(grid(np.array([[(-w, fl, zc), (0, fl, r1), (w, fl, zc)], [(-w, fl, 0), (0, fl, 0), (w, fl, 0)], [(-w, fl, -zc), (0, fl, -r1), (w, fl, -zc)]]), col=BERRY2, mat='colour', out=lambda p: np.broadcast_to([0, 1.0, 0], p.shape)))
    # two flat table mountains on top
    for x, z, a, y0, h, sd in ((-2.28, -0.25, 1.62, 3.05, 1.15, 1), (2.28, 0.20, 1.45, 3.05, 0.80, 2)):
        f = (lambda q, sd=sd: 1 + 0.05 * np.sin(np.radians(q * 2 + sd * 70)) + 0.03 * np.sin(np.radians(q * 3 + sd * 40))); body.append((turned([(a * 1.16, 0), (a * 1.02, h * 0.42), (a * 0.94, h * 0.47), (a * 0.92, h * 0.76), (a * 0.98, h * 0.83), (a * 0.92, h), (0, h)], [(BERRYR, 'colour'), (BERRYR, 'colour'), (ROSE, 'colour'), (SANDY, 'shell'), (SANDY, 'shell'), (SANDY2, 'shell')], 14, 38, f) if near else turned([(a * 1.1, 0), (a * 0.95, h * 0.6), (a * 0.92, h), (0, h)], [(BERRYR, 'colour'), (SANDY, 'shell'), (SANDY2, 'shell')], 6, 38)).scale((0.50, 1, 1)).move(x, y0, z))
    # light: a line on the floor, two on every wall, signs that stand out from the walls and look at the van
    body.append(brick(0.34, 0.05, 2 * zc, MINT, 'glow').move(0, fl, 0))
    for s in (1, -1):
        for y, c in ((-0.45, MINT), (0.95, LIGHT)) if near else ((-0.45, MINT),): z = np.sqrt((np.sqrt(R * R - y * y) - g) ** 2 - 1.60 ** 2) - 0.04; body.append(brick(0.20 + g, 0.15 if near else 0.3, 2 * z, c, 'glow', True).move(s * (1.36 + g / 2), y - 0.08, 0))
    if near:
        for s, y, z, k in ((-1, 0.25, 3.05, 1), (1, 1.70, 2.75, 0), (1, -0.95, 3.0, 2), (-1, 1.75, 1.2, 2), (1, 0.88, 0.9, 1), (-1, -0.95, 0.9, 0)): body += [shop(k).move(s * 0.86, y, z), brick(0.34, 0.10, 0.10, METAL, 'metal', True).move(s * 1.36, y - 0.05, z)]
    N.append(dict(name='Neon_body', parent='Neon', mesh=low(join(body), 0.84)))
    # in front the rings dive under the plate, so the van stands free
    for i, (Rr, q) in enumerate(((6.35, rot('z', 20) @ rot('x', 37)), (7.05, rot('z', -22) @ rot('x', 42)))):
        k = 32 if near else 10; L = [ringof(Rr, 0.13, k, 3, MINT if i == 0 else LIGHT, 'glow')]
        for j in range(2 if near else 0): a = j * np.pi + 0.7 + i; L.append(rbox(0.62, 0.50, 1.15, 0.18, 1, PEARL, 'shell').turn(rot('y', np.degrees(a) + 90)).move(Rr * np.sin(a), 0, Rr * np.cos(a)))
        N.append(dict(name='Neon_ring_%d' % (i + 1), parent='Neon', rot=quat(q), mesh=join(L)))
    # the gliders fly one big loop: through the canyon, up behind the planet and back over its top (turn round x, the angle grows)
    Rg = 4.1; L = []
    for a in (150, 196, 258, 30) if near else (160, 262): q = np.radians(a); L.append(glider(near).scale(1.15).turn(rot('x', a) @ rot('z', 180)).move(0, Rg * np.cos(q), Rg * np.sin(q)))
    N.append(dict(name='Neon_gliders', parent='Neon', at=[0, 4.15, 0], mesh=join(L)))
    return N + pad('Neon', BERRYR, -2.3, (0, -2.7, 2.7), near, floor=SANDY, z=8.3)


# ---------- 8: THE GRUMPY CLOCKWORK. The planet is a clock with a face: heavy brows, the hands are his moustache, toothed wheels behind him
def clock(near=True):
    N = [dict(name='Clock', mesh=None)]; Rf = rot('x', 90 - 8); c = np.array([0, 0.30, 0]); face = lambda m: m.turn(Rf).move(*c); G0 = globe(R0 * 0.98, [-90, -66, -46, -28, -10, 10, 40] if near else [-90, -50, -10, 40], 20 if near else 7, lambda i, j: (ROYAL, 'colour')); body = [low(G0.turn(rot('x', 90 - 8)), 0.80)]      # (open under the dial)
    dl = [(3.55, 2.35), (3.95, 3.05), (3.95, 3.45), (3.62, 3.62), (3.38, 3.45), (0, 3.62)] if near else [(3.5, 2.4), (3.95, 3.3), (3.4, 3.45), (0, 3.6)]
    body.append(face(turned(dl, [(BRASS2, 'colour'), (BRASS, 'colour'), (BRASS, 'colour'), (BRASS, 'colour'), (PEARL, 'shell')] if near else [(BRASS, 'colour'), (BRASS, 'colour'), (PEARL, 'shell')], 28 if near else 10, 34)))
    if near:
        for i in range(12): a = i * 30; big = i % 3 == 0; body.append(face(brick(0.28 if big else 0.18, 0.12, 0.56 if big else 0.30, ROYAL if big else BRASS2).move(0, 3.46, 2.95 - (0 if big else -0.10)).turn(rot('y', a))))
        for s in (1, -1):
            body.append(face(turned([(0.74, 3.52), (0.70, 3.72), (0.40, 3.86), (0, 3.90)], [(WHITE_, 'shell')] * 3, 12, 60).move(s * 1.10, 0, -0.95))); body.append(face(turned([(0.30, 3.80), (0.27, 3.93), (0, 3.97)], [(DARK, 'dark')] * 2, 9, 60).move(s * 0.94, 0, -0.80)))
            body.append(face(rbox(1.75, 0.46, 0.52, 0.18, 1, ROYAL, 'colour').turn(rot('y', s * 20)).move(s * 1.12, 3.86, -1.52)))                                           # brows, low in the middle
        body.append(face(turned([(0.44, 3.55), (0.44, 3.95), (0.26, 4.12), (0, 4.14)], [(BRASS, 'colour')] * 3, 9, 50)))
    else:
        for s in (1, -1): body.append(face(turned([(0.7, 3.5), (0, 3.85)], [(DARK, 'dark')], 6, 60).move(s * 1.05, 0, -0.9))); body.append(face(brick(1.7, 0.4, 0.5, ROYAL).turn(rot('y', s * 20)).move(s * 1.12, 3.6, -1.5)))
    for s in (1, -1):     # two bells
        q = rot('z', -s * 32); body.append(join([turned([(0, 0.10), (1.25, 0.02), (1.26, 0.26), (0.92, 0.84), (0.40, 1.13), (0, 1.18)] if near else [(0, 0), (1.25, 0.08), (0, 1.15)], [(BRASS2, 'colour'), (BRASS, 'colour'), (BRASS, 'colour'), (BRASS, 'colour'), (BRASS, 'colour')] if near else [(BRASS2, 'colour'), (BRASS, 'colour')], 11 if near else 6, 50), tube([(0, -0.9, 0), (0, 0.15, 0)], 0.20, 5 if near else 3, col=METAL, caps=False)]).move(0, 5.0, 0).turn(q))
    N.append(dict(name='Clock_body', parent='Clock', mesh=join(body)))
    # hands: they start in the middle of the dial, +y = twelve; 8 minutes to 4 looks like a moustache that hangs down
    for nm, l, w, y0, ang in (('Clock_hour', 1.75, 0.22, 3.74, 118), ('Clock_minute', 2.55, 0.17, 3.86, -112)):
        H = [tube([(0, 0, 0), (0, l * 0.45, 0), (0, l * 0.92, 0), (0, l, 0)], w * np.array([0.8, 1.25, 0.8, 0.3]), 6 if near else 3, col=ROYAL2, mat='dark', up=(0, 0, 1), flat=0.45)]
        o = c + Rf @ np.array([0, y0, 0]); N.append(dict(name=nm, parent='Clock', at=o.tolist(), rot=quat(rot('x', -8) @ rot('z', -ang)), mesh=join(H)))
    G = [('Clock_wheel_1', (0, 0.1, -1.5), 5.95, 0.85, 13, BRASS), ('Clock_wheel_2', (-5.7, -4.0, -1.5), 2.05, 0.75, 6, METAL), ('Clock_wheel_3', (6.4, 3.0, -1.5), 1.80, 0.75, 6, METAL)]
    for nm, at, R, d, t, col in G if near else G[:2]: N.append(dict(name=nm, parent='Clock', at=list(at), rot=quat(rot('x', 90)), mesh=gear(R, d, t if near else (11 if R > 3 else 5), col, ROYAL, near, 'metal' if col is METAL else 'colour', 0.13 if R > 3 else 0.24, (3.7 if near else 3.3) if R > 3 else 0)))
    if near:
        N.append(dict(name='Clock_hammer', parent='Clock', at=[0, 4.35, 0], mesh=join([tube([(0, 0, 0), (0, 1.55, 0)], 0.10, 5, col=METAL), rbox(0.9, 0.42, 0.42, 0.14, 1, ROYAL, 'colour').move(0, 1.62, 0)])))
        N.append(dict(name='Clock_key', parent='Clock', at=[0, 0, -4.2], rot=quat(rot('x', -90)), mesh=join([tube([(0, -0.2, 0), (0, 1.3, 0)], 0.20, 5, col=METAL, caps=False)] + [ringof(0.66, 0.20, 10, 4, BRASS, 'colour').turn(rot('x', 90)).move(q * 0.72, 1.70, q * 0.03) for q in (1, -1)]).turn(rot('y', 90))))
    return N + pad('Clock', BRASS, -3.3, (0, -2.5, 1.9), near, out=lambda a: 1 + 0.07 * np.sign(np.cos(np.radians(a * 10))), floor=PEARL, z=7.9)


ALL = [hotcold, cargo, city, ocean, giant, neon, clock]


def world(N, o):
    """turn and place of a node of the list N, seen from the planet"""
    R, t = np.eye(3), np.zeros(3)
    if o.get('rot') is not None: x, y, z, w = o['rot']; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    if o.get('at') is not None: t = np.array(o['at'], float)
    if o.get('parent'): R0_, t0 = world(N, next(q for q in N if q['name'] == o['parent'])); R, t = R0_ @ R, R0_ @ t + t0
    return R, t


def baked(N, o): R, t = world(N, o); return o['mesh'].turn(R).move(*t)


def near(fn):
    """the near shape: what never moves goes into the body (one drawing less for each)"""
    N = fn(True); b = next((o for o in N if o['name'].endswith('_body')), None)
    if b is None: return N
    st = [o for o in N if o['name'].endswith(('_pad', '_rail', '_life'))]; b['mesh'] = join([b['mesh']] + [baked(N, o) for o in st]); return [o for o in N if not any(o is q for q in st)]


def far(fn):
    """the far shape: everything in one mesh"""
    N = fn(False); return [dict(name=N[0]['name'] + '_far', mesh=join([baked(N, o) for o in N if o.get('mesh') is not None and len(o['mesh'])]))]
