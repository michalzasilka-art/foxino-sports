# TINY TEAM 2, the small planets one flies to (Blender D). Planet 1: SPACE DINER; planets 2 to 8 are in worlds.py.   python planets.py <out folder> writes all of them into planets.glb
# A pearl ball of 9 m (three vans wide), its level on top on a dinner plate, a ring of drifting things round it (own node, turns round its own y), a tray held out for the van to land on.
# x = to his LEFT, y up, z ahead = the side one flies to; the middle of the ball is the origin. Models without letters: the sign is a picture.
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *

PEARL = hexc(0xFBF6EE); PEARL2 = hexc(0xDDD6E6); DARK = hexc(0x2B2E4A); METAL = hexc(0xD5DAE4); RED = hexc(0xE8402C); RED2 = hexc(0xC92F22); WAY = hexc(0xFFC21F); LIGHT = hexc(0xFFE7A6)
BUN, BUN2, PATTY, CHEESE, SALAD, CREAM, PINK, BERRY, CHOC, WHITE_, YOLK = [hexc(h) for h in (0xF0A552, 0xD98838, 0x7A3E2A, 0xFFC63A, 0x7CC94A, 0xFFF3DC, 0xFF8FA6, 0xE5354B, 0x6B3A2E, 0xFFFBF2, 0xFFB21E)]


def cells(P, N, pick, closed=True):
    """a net of points whose cells each have their own colour and material: pick(row, column) = (colour, material) or None"""
    if closed: P = np.concatenate([P, P[:, :1]], 1); N = np.concatenate([N, N[:, :1]], 1)
    g = {}; f = np.cross(P[:-1, 1:] - P[:-1, :-1], P[1:, 1:] - P[:-1, :-1]); sg = 1 if np.sum(f * N[:-1, :-1]) > 0 else -1        # (one winding for the whole net, also where it folds back)
    for i in range(P.shape[0] - 1):
        for j in range(P.shape[1] - 1):
            c = pick(i, j)
            if c is not None: g.setdefault((tuple(np.round(c[0], 5)), c[1]), []).append(grid(P[i:i + 2, j:j + 2], N[i:i + 2, j:j + 2], c[0], c[1], sign=sg))
    return join([x for v in g.values() for x in v])


def globe(R, lat, n, pick):
    a = np.radians(lat); A = 2 * np.pi * np.arange(n) / n; U = np.stack([np.outer(np.cos(a), np.sin(A)), np.outer(np.sin(a), np.ones(n)), np.outer(np.cos(a), np.cos(A))], -1); return cells(U * R, U, pick)


def spin(pts, cols, n, mat='colour', deg=50):
    """a turned thing with a colour for every ring: pts = (radius, height) from below to above"""
    m = lathe(pts, n, WHITE, mat, deg); P = np.asarray(pts, float); c = m.P.mean(1); q = np.stack([np.hypot(c[:, 0], c[:, 2]) / np.cos(np.pi / n * 0.7), c[:, 1]], 1); best = np.zeros(len(c), int); bd = np.full(len(c), 9e9)
    for k in range(len(P) - 1):
        d = P[k + 1] - P[k]; L = d @ d
        if L < 1e-12: continue
        t = np.clip(((q - P[k]) @ d) / L, 0, 1); e = np.linalg.norm(q - P[k] - t[:, None] * d, axis=1); w = e < bd - 1e-9; bd[w] = e[w]; best[w] = k
    for k, col in enumerate(cols): m.C[best == k] = col
    return m


# ---------- food, each about 1 m big, its middle at the origin
def donut(n=10):
    a = np.arange(5) * 72 + 54; m = []; A = 2 * np.pi * np.arange(n) / n; r, R = 0.20, 0.34; P = np.array([[((R + r * np.cos(np.radians(b))) * np.sin(t), r * np.sin(np.radians(b)), (R + r * np.cos(np.radians(b))) * np.cos(t)) for t in A] for b in np.append(a, a[0])]); N = np.array([[(np.cos(np.radians(b)) * np.sin(t), np.sin(np.radians(b)), np.cos(np.radians(b)) * np.cos(t)) for t in A] for b in np.append(a, a[0])]); return cells(P, N, lambda i, j: (PINK if i in (0, 1) else BUN, 'colour'))
def burger(n=10): return spin([(0, -0.36), (0.44, -0.33), (0.49, -0.12), (0.55, -0.10), (0.55, 0.0), (0.60, 0.03), (0.50, 0.11), (0.42, 0.28), (0, 0.42)], [BUN2, BUN, PATTY, PATTY, SALAD, SALAD, BUN, BUN], n)
def egg(n=10): return spin([(0, -0.07), (0.54, -0.03), (0.50, 0.06), (0.24, 0.07), (0.17, 0.18), (0, 0.23)], [WHITE_, WHITE_, WHITE_, YOLK, YOLK], n)
def cone(n=12): return spin([(0, -0.62), (0.28, 0.02), (0.38, 0.10), (0.34, 0.32), (0.19, 0.46), (0, 0.51)], [BUN, BUN2, PINK, PINK, PINK], n, 'colour', 75)
def shake(n=9): return join([spin([(0, -0.45), (0.22, -0.45), (0.33, 0.20), (0.35, 0.32), (0, 0.50)], [RED, RED, CREAM, CREAM], n), tube([(0.06, 0.36, 0), (0.18, 0.80, 0)], 0.05, 3, col=RED, mat='colour')])
def cheese():
    """a wedge with round corners"""
    C = np.array([(-0.50, 0.0), (0.44, -0.40), (0.44, 0.40)]); r = 0.13; c = np.array([0.12, 0.0]); X = []
    for k in range(3):
        p, a, b = C[k], C[k - 1], C[(k + 1) % 3]; u, v = unit(a - p), unit(b - p); m = unit(u + v); s = np.sqrt((1 - u @ v) / 2); o = p + m * r / s; 
        n0, n1 = np.array([u[1], -u[0]]), np.array([v[1], -v[0]]); n0 = n0 if n0 @ m < 0 else -n0; n1 = n1 if n1 @ m < 0 else -n1
        for t in (0, 0.33, 0.67, 1): X.append(o + unit(n0 * (1 - t) + n1 * t) * r)
    X = np.array(X); L = lambda f, y: np.stack([c[0] + (X[:, 0] - c[0]) * f, np.full(len(X), y), c[1] + (X[:, 1] - c[1]) * f], 1)
    return smooth(grid(np.stack([L(0.0, -0.21), L(0.84, -0.21), L(1, -0.13), L(1, 0.13), L(0.84, 0.21), L(0.0, 0.21)]), closed=True, col=CHEESE, mat='colour', out=lambda q: q - np.array([c[0], 0, c[1]])), 50)
def berry(n=14): return spin([(0, -0.50), (0.12, -0.44), (0.27, -0.20), (0.36, 0.06), (0.34, 0.22), (0.20, 0.33), (0, 0.36)], [BERRY, BERRY, BERRY, BERRY, BERRY, SALAD], n, 'colour', 80)
def cakes(n=8): return spin([(0, -0.26), (0.47, -0.24), (0.47, -0.07), (0.40, 0.0), (0.47, 0.07), (0.45, 0.20), (0, 0.27)], [BUN, BUN, CREAM, CREAM, BUN, CHOC], n)
def tomato(n=13): return spin([(0, -0.35), (0.26, -0.29), (0.42, -0.06), (0.38, 0.20), (0.17, 0.32), (0, 0.30)], [RED, RED, RED, RED, SALAD], n, 'colour', 80)


def ring(R, n=8, near=True):
    """the drifting things, round their own y; none of them stands straight"""
    rng = np.random.default_rng(7); L = [donut, tomato, cone, egg, shake, cheese, berry] if near else [tomato, donut, cheese, cone]; out = []
    for i, f in enumerate(L[:n]):
        a = 2 * np.pi * i / n + rng.uniform(-0.1, 0.1); m = f() if near else {tomato: lambda: ball(0.42, 6, 4, col=RED, mat='colour'), donut: lambda: ball(0.5, 6, 3, 1, 0.5, 1, col=PINK, mat='colour'), cheese: lambda: ball(0.42, 5, 3, col=CHEESE, mat='colour'), cone: lambda: spin([(0, -0.6), (0.36, 0.1), (0, 0.5)], [BUN, PINK], 5, 'colour', 50)}[f]()
        k = rng.uniform(1.35, 1.65); m = m.scale(k).turn(rot('x', rng.uniform(-38, 38)) @ rot('z', rng.uniform(-38, 38)) @ rot('y', rng.uniform(0, 360))); out.append(m.move(R * np.sin(a), rng.uniform(-0.35, 0.35), R * np.cos(a)))
    return join(out)


# ---------- the diner: a round silver bullet of a snack bar with a light band, a striped awning and a red roof
def diner(near=True):
    b = Body(0.0, 1.95, 0.55, 2.15, 1.12, 1.05, 3.0, 5.0, 2.6); n = 24 if near else 10; TH = np.arange(n) * 360 / n; TH = np.degrees(np.arctan2(np.sin(np.radians(TH)) * 1.75, np.cos(np.radians(TH)) * 1.0)) % 360
    rows = [0.02, 0.18, 0.55, 0.62, 1.08, 1.20, 1.34, 1.66, 1.88, 1.95] if near else [0.02, 0.6, 1.1, 1.3, 1.75, 1.95]; Y = np.repeat(np.array(rows)[:, None], n, 1); P = b.at(np.broadcast_to(TH, Y.shape), Y); N = b.normal(P)
    if near:
        # the awning stands out over the windows
        o = N[5] * [1, 0, 1]; P[5] += unit(o) * 0.20; P[5, :, 1] -= 0.10
        def pick(i, j):
            if i == 0: return METAL, 'metal'
            if i == 1: return RED, 'colour'
            if i == 2: return METAL, 'metal'
            if i == 3: return (PEARL, 'shell') if j % 6 == 3 else (LIGHT, 'glow')
            if i in (4, 5): return (RED if j % 2 else PEARL, 'colour') if i == 5 else (PEARL2, 'shell')
            return (PEARL, 'shell') if i == 6 else (RED, 'colour')
    else: pick = lambda i, j: [(RED, 'colour'), (LIGHT, 'glow'), (PEARL if j % 2 else RED, 'colour'), (PEARL, 'shell'), (RED, 'colour')][i]
    m = cells(P, N, pick)
    if near:
        m = smooth(m, 48); L = [m, lathe([(0.30, 1.72), (0.30, 1.98), (0, 2.06)], 8, METAL, 'metal', 40).move(-0.95, 0, 0)]                       # a vent on the roof
        L.append(b.panel(rounded(0.66, 1.06, 0.30, 2), (0, 0.60), 'front', 0.10, 0.05, 0.05, 1, DARK, 'dark')); L.append(tube(np.array([(-0.40, 0.04, 1.20), (-0.40, 0.80, 1.20), (-0.24, 1.10, 1.20), (0, 1.18, 1.20), (0.24, 1.10, 1.20), (0.40, 0.80, 1.20), (0.40, 0.04, 1.20)]), 0.065, 4, col=WAY, mat='glow', caps=False))
        return join(L)
    return m


def stool(near=True):
    if not near: return lathe([(0.07, 0), (0.10, 0.4), (0.24, 0.46), (0, 0.56)], 5, RED, 'colour', 50)
    return join([lathe([(0.20, 0.0), (0.05, 0.08), (0.05, 0.42)], 6, METAL, 'metal', 40), lathe([(0.0, 0.40), (0.26, 0.42), (0.26, 0.52), (0, 0.57)], 8, RED, 'colour', 50)])


def sign(near=True):
    """a burger as big as a car on a bent pole, in a ring of light"""
    if not near: return join([tube([(0, 0, 0), (0, 2.6, 0)], 0.12, 4, col=RED, caps=False), spin([(0, -0.7), (0.95, -0.3), (1.0, 0.0), (0.9, 0.4), (0, 0.75)], [BUN2, PATTY, SALAD, BUN], 8, 'colour', 50).move(0, 3.0, 0)])
    L = [tube(smoothpath([(0, 0, 0), (0, 1.2, 0), (0, 2.45, 0)], 3), np.array([0.17, 0.12, 0.12]), 6, col=RED, mat='colour', caps=False), burger(12).scale(1.75).turn(rot('x', 14) @ rot('z', -8)).move(0, 3.10, 0), ringof(1.34, 0.075, 18, 3, WAY, 'glow').turn(rot('x', 90)).move(0, 3.08, -0.18)]
    for x, z, y in ((0.32, 0.30, 0.58), (-0.22, 0.42, 0.57), (0.02, 0.02, 0.72)): L.append(ball(0.085, 4, 2, 1.3, 0.7, 0.8, col=CREAM, mat='shell').turn(rot('y', x * 200)).move(x, y, z).turn(rot('x', 14) @ rot('z', -8)).move(0, 3.10, 0))
    return join(L)


R0 = 4.5
def planet1(near=True):
    n = 32 if near else 12; h = 3.02; big = 1.30
    if near:
        lat = [-90, -60, -42, -31, -25, -18.5, -12, -5.5, 1, 7, 19, 31, 42]
        def pick(i, j):
            if i in (4, 5, 6, 7): return (RED, 'colour') if (i // 2 + j) % 2 else (PEARL, 'shell')
            if i in (3, 8): return METAL, 'metal'
            return (PEARL2 if i == 0 else PEARL, 'shell')
    else:
        lat = [-90, -50, -25, -12, 1, 42]; pick = lambda i, j: ((RED, 'colour') if (i + j) % 2 else (PEARL, 'shell')) if i in (2, 3) else (PEARL, 'shell')
    g = globe(R0, lat, n, pick); body = [shade(g, lambda P, N: 0.80 + 0.20 * sst(-4.5, 1.5, P[..., 1]))]
    # the plate the diner stands on
    pl = [(3.10, h - 0.12), (4.05, h + 0.16), (4.12, h + 0.30), (3.86, h + 0.30), (3.10, h + 0.06), (0, h + 0.06)] if near else [(3.1, h - 0.1), (4.1, h + 0.24), (3.75, h + 0.28), (0, h + 0.06)]
    p = spin(pl, [PEARL, RED, RED, PEARL, CREAM] if near else [PEARL, RED, CREAM], n, 'shell', 34); p.m[(np.abs(p.C - RED).sum((1, 2)) < 1e-6)] = MATS.index('colour'); body.append(p); y = h + 0.06
    d = diner(near).scale(big).move(-0.35, y, -0.55); body.append(shade(d, lambda P, N: 0.86 + 0.14 * sst(y, y + 0.9, P[..., 1])))
    for x in ((-2.1, -1.25, 1.25, 2.1) if near else ()): body.append(stool(near).scale(1.5).move(x - 0.35, y, 1.72 - 0.12 * abs(x)))
    if near:   # the bar in front of the windows
        for s in (1, -1): body.append(rbox(1.75, 0.12, 0.44, 0.05, 1, METAL, 'metal', '-y').move(s * 1.72 - 0.35, y + 0.94, 1.06))
    body.append(sign(near).move(3.0, y, -0.9))
    N = [dict(name='Diner', mesh=None), dict(name='Diner_body', parent='Diner', mesh=join(body))]
    # the arm with the tray: the place for the van
    T = smoothpath([(0, -0.6, 4.2), (0, -1.15, 5.3), (0, -0.9, 6.7), (0, -0.12, 7.35)], 6 if near else 3); arm = [tube(T, 0.24, 6 if near else 4, col=METAL, mat='metal', caps=False)]
    if near: arm += [lathe([(0.48, 0), (0.46, 0.2), (0.2, 0.3)], 8, RED, 'colour', 40).turn(to((0, -0.25, 1))).move(0, -0.55, 4.28)]
    tr = spin([(0, -0.14), (2.15, -0.06), (2.50, 0.26), (2.22, 0.11), (1.76, 0.10), (1.48, 0.10), (0, 0.10)] if near else [(0, -0.1), (2.1, -0.02), (2.5, 0.26), (1.9, 0.1), (1.4, 0.1), (0, 0.1)], [METAL, METAL, METAL, METAL, WAY, METAL] if near else [METAL, METAL, METAL, WAY, METAL], 22 if near else 10, 'metal', 34)
    tr.m[(np.abs(tr.C - WAY).sum((1, 2)) < 1e-6)] = MATS.index('glow')
    N += [dict(name='Diner_tray', parent='Diner', mesh=join(arm + [tr.move(0, 0.0, 7.35)])), dict(name='Diner_land', parent='Diner', at=[0, 0.10, 7.35])]
    a = np.radians(14) / 2; N.append(dict(name='Diner_ring', parent='Diner', at=[0, 0.35, 0], rot=[np.sin(a), 0, 0, np.cos(a)], mesh=ring(6.3, 7 if near else 4, near)))
    if not near: N = [dict(name='Diner_far', mesh=join([o['mesh'] if o['name'] != 'Diner_ring' else o['mesh'].turn(rot('x', 14)).move(0, 0.35, 0) for o in N if o.get('mesh') is not None]))]
    return N


if __name__ == '__main__':
    import worlds; out = sys.argv[1]; nodes = planet1(True) + planet1(False)
    for f in worlds.ALL: nodes += worlds.near(f) + worlds.far(f)
    t = write_glb(os.path.join(out, 'planets.glb'), nodes); s = {}
    for o in nodes: k = o['name'].split('_')[0] + (' far' if o['name'].endswith('_far') else ''); s[k] = s.get(k, 0) + t.get(o['name'], 0)
    print(s); print({k: v for k, v in t.items() if 'far' not in k})
