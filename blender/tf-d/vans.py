# TINY TEAM 2, the flying van: three first designs for the sheet (Blender D).   python vans.py <out folder> [bubble] [dome] [whale]
# x = to his LEFT, y up, z ahead, the ground is y 0. The two sit side by side: Foxino at +x, Rob at -x (their own game size, 1.55 and 1.6 m).
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *

PEARL = hexc(0xFBF6EE); PEARL2 = hexc(0xE9E2EC); DARK = hexc(0x2B2E4A); DARK2 = hexc(0x44486B); METAL = hexc(0xD5DAE4); LIGHT = hexc(0xFFF1C2); WARM = hexc(0xFFD25E)
MANGO, CORAL, SUNNY = hexc(0xFFA51E), hexc(0xFF5B45), hexc(0xFFC928)
deg = lambda a: np.degrees(a)


class Skin:
    """the net of a round body: rows of heights (each a number or a function of the angle), columns of angles; pieces of it are cut out by cell numbers, so doors and windows fit exactly"""
    def __init__(s, b, rows, TH):
        s.b, s.TH = b, np.asarray(TH, float); s.n = len(s.TH); Y = np.array([r(s.TH) if callable(r) else np.full(s.n, float(r)) for r in rows]); s.Y = Y
        s.P = b.at(np.broadcast_to(s.TH, Y.shape), Y); s.N = b.normal(s.P)

    def part(s, r0, r1, c0=0, c1=None, col=WHITE, mat='shell', lift=0.0):
        ix = np.arange(s.n + 1) % s.n if c1 is None else np.arange(c0, c1 + 1) % s.n
        return grid(s.P[r0:r1 + 1][:, ix] + s.N[r0:r1 + 1][:, ix] * lift, s.N[r0:r1 + 1][:, ix], col, mat)

    def loop(s, r0, r1, c0, c1, lift=0.0):
        """round a field of cells: points and the outside there"""
        J = [(r0, c) for c in range(c0, c1)] + [(r, c1) for r in range(r0, r1)] + [(r1, c) for c in range(c1, c0, -1)] + [(r, c0) for r in range(r1, r0, -1)]
        a = np.array([[r, c % s.n] for r, c in J]); return s.P[a[:, 0], a[:, 1]] + s.N[a[:, 0], a[:, 1]] * lift, s.N[a[:, 0], a[:, 1]]

    def line(s, r, lift=0.0): return s.P[r] + s.N[r] * lift, s.N[r]


def lip(Q, N, d, col, mat='dark'):
    """the thickness of a cut edge: a strip from the edge inwards; Q runs once round"""
    P = np.stack([Q, Q - N * d]); m = grid(P, closed=True, col=col, mat=mat); mid = Q.mean(0); f = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0]); return m if np.sum(f * (mid - m.P.mean(1))) > 0 else m.flip()


def ao(m, lo=0.35, hi=1.2, k=0.72):
    """a soft shade towards the ground"""
    return shade(m, lambda P, N: k + (1 - k) * sst(lo, hi, P[..., 1]) * (0.75 + 0.25 * sst(-1, 0.2, N[..., 1])))


def lamp(r, col, lid=0.34, big=1.0):
    """a lamp that is an eye: ring, bright ball, a lid that can close (own node, turns round x). Looks along +z, its middle at the origin"""
    R = rot('x', 90); ring = lathe([(r * 0.92, -r * 0.55), (r * 1.2, -r * 0.35), (r * 1.26, r * 0.05), (r * 1.12, r * 0.2), (r * 0.98, r * 0.12)], 16, METAL, 'metal').turn(R)
    eye = ball(r, 16, 4, 1, 0.62, 1, 5, 90, LIGHT, 'glow').turn(R); eye = shade(eye, lambda P, N: 0.80 + 0.2 * sst(0.2, 0.9, N[..., 2])[..., None] * np.ones(3))
    ld = ball(r * 1.10, 14, 6, 1, 0.74, 1, 3, 90, col, 'colour').turn(R); cutf = lambda p: (np.cos(np.radians(lid * 90)) * 0 + p[..., 2] * np.sin(np.radians(0)) + (r * (1 - lid * 2) - p[..., 1]))
    ld = cut(ld, cutf, 0.01); return ring, eye, ld


def wheel(R=0.44, w=0.36, col=WHITE):
    """a fat wheel, its axle along x, the outer side at +x: tyre, hub; the hub is the nozzle of the jet when the wheel lies flat"""
    T = rot('z', -90); t = lathe([(R * 0.56, -w * 0.5), (R * 0.86, -w * 0.5), (R, -w * 0.26), (R, w * 0.26), (R * 0.86, w * 0.5), (R * 0.62, w * 0.5), (R * 0.58, w * 0.34)], 18, DARK, 'dark', 50)
    back = lathe([(0.0, -w * 0.42), (R * 0.57, -w * 0.42)], 18, DARK2, 'dark').flip()
    return join([t, back]).turn(T)


def jet(R=0.44, w=0.36, col=WHITE):
    T = rot('z', -90); c = lathe([(R * 0.60, w * 0.30), (R * 0.60, w * 0.56), (R * 0.50, w * 0.62), (R * 0.42, w * 0.50)], 16, col, 'colour', 50); g = lathe([(R * 0.42, w * 0.50), (R * 0.24, w * 0.22), (0.0, w * 0.18)], 16, WARM, 'glow', 60)
    return join([c, g]).turn(T)


def horn(col):
    """an old trumpet with a rubber ball, its bell ahead"""
    R = rot('x', 90); bell = lathe([(0.030, -0.20), (0.034, 0.05), (0.055, 0.16), (0.11, 0.24), (0.165, 0.27), (0.150, 0.262), (0.05, 0.17), (0.0, 0.12)], 12, hexc(0xFFD477), 'metal', 50).turn(R); b = ball(0.105, 10, 6, col=col, mat='colour').move(0, 0, -0.27); return join([bell, b])


def propeller(col, r=0.42):
    """no use at all: three round paddles on a nose, turns round z"""
    out = [ball(0.10, 10, 6, 1, 1, 1.2, col=PEARL, mat='shell')]
    for k in range(3):
        a = 120 * k; X = np.array(rounded(0.21, r * 0.78, 0.10, 3)); n = len(X); Z = 0.05 * X[:, 0] / 0.1; top = np.stack([X[:, 0], X[:, 1] + r * 0.62, Z + 0.018], 1); bot = np.stack([X[:, 0], X[:, 1] + r * 0.62, Z - 0.018], 1)
        cT, cB = top.mean(0)[None].repeat(n, 0), bot.mean(0)[None].repeat(n, 0); g = grid(np.stack([cB, bot, top, cT]), closed=True, col=col, mat='colour', out=lambda c: c - np.array([0, r * 0.62, 0]))
        out.append(smooth(g, 50).turn(rot('z', a)))
    return join(out)


def case(w, h, d, col, mat='colour', strap=PEARL):
    b = rbox(w, h, d, 0.09, 1, col, mat); s = join([rbox(0.07, h + 0.03, d + 0.03, 0.05, 1, DARK, 'dark', '-y').move(x) for x in (-w * 0.27, w * 0.27)]); return join([b, s])


def roll(L, r, col): return join([lathe([(0, -L / 2), (r * 0.8, -L / 2), (r, -L / 2 + 0.05), (r, L / 2 - 0.05), (r * 0.8, L / 2), (0, L / 2)], 12, col, 'colour', 50).turn(rot('z', 90))] + [ringof(r, 0.03, 12, 4, DARK, 'dark').turn(rot('z', 90)).move(x) for x in (-L * 0.28, L * 0.28)])


def seats(y, z, w=0.98):
    """two round seats side by side"""
    out = []
    for x in (0.6, -0.6): out += [rbox(w, 0.22, 0.9, 0.10, 1, hexc(0x6C5BA8), 'dark').move(x, y - 0.11, z + 0.12), rbox(w * 0.92, 1.0, 0.24, 0.11, 1, hexc(0x7C6ABB), 'dark').turn(rot('x', -10)).move(x, y + 0.36, z - 0.40)]
    return join(out)


def dash(y, z, w, col):
    c = rbox(w, 0.22, 0.34, 0.10, 1, DARK, 'dark').move(0, y, z); g = join([rbox(0.34, 0.14, 0.02, 0.05, 1, WARM, 'glow').turn(rot('x', 28)).move(x, y + 0.10, z - 0.15) for x in (0.5, -0.5)]); w1 = join([ringof(0.17, 0.028, 14, 5, col, 'colour').turn(rot('x', 62)).move(0.56, y + 0.10, z - 0.30), tube([(0.56, y + 0.1, z - 0.30), (0.56, y, z - 0.1)], 0.03, 5, mat='dark', col=DARK, caps=False)]); return join([c, g, w1])


def floor(b, y, col=DARK2):
    a = np.arange(0, 360, 15); X = b.at(a, np.full(len(a), y)) * [0.965, 1, 0.965]; c = np.array([[0, y, X[:, 2].mean()]]).repeat(len(a), 0); return grid(np.stack([X, c]), closed=True, col=col, mat='dark', out=lambda p: np.array([0, 1.0, 0]) + 0 * p)


FEET = [('FL', 1, 1), ('FR', -1, 1), ('BL', 1, -1), ('BR', -1, -1)]


def drive(N, col, x, zf, zb, R=0.44, w=0.36, fly=False):
    """wheels and jets as nodes; a wheel folds round its node (turn z by -90 left, +90 right): it lies flat and its hub looks down = the jet"""
    for n, sx, sz in FEET:
        z = zf if sz > 0 else zb; m, j = wheel(R, w), jet(R, w, col)
        if sx < 0: m, j = mirror(m), mirror(j)
        q = [0, 0, -sx * np.sin(np.pi / 4), np.cos(np.pi / 4)] if fly else None; at = [sx * x, R + (0.16 if fly else 0), z]
        N += [dict(name='wheel_' + n, parent='body', at=at, rot=q, mesh=m), dict(name='jet_' + n, parent='wheel_' + n, mesh=j)]
        if fly: N.append(dict(name='flame_' + n, parent='wheel_' + n, at=[sx * w * 0.45, 0, 0], mesh=(lambda f: f if sx > 0 else mirror(f))(lathe([(0, 0.62), (R * 0.20, 0.34), (R * 0.36, 0.1), (R * 0.3, 0)], 10, WARM, 'glow', 70).turn(rot('z', -90)))))


# ---------- 1: the loaf. A real little bus, blown up like a bread roll, one glass band all round, roof with luggage
def bubble(fly):
    col = CORAL; b = Body(0.32, 2.66, 1.08, lambda y: 1.48 - 0.12 * sst(1.2, 2.6, y), lambda y: 1.80 - 0.24 * sst(1.15, 2.7, y), lambda y: 1.72 - 0.10 * sst(1.2, 2.7, y), 3.2, 2.5, 3.0)
    TH = np.array([0, 14, 28, 40, 52, 64, 78, 92, 106, 120, 132, 146, 160, 180, 200, 214, 228, 240, 254, 268, 282, 296, 308, 320, 332, 346.0]); front = lambda th: sst(62, 40, np.abs((th + 180) % 360 - 180)); Hb = b.heights(6, -86, -8)
    belt = lambda th: 1.34 - 0.14 * front(th); roof = lambda th: 2.18 + 0.06 * front(th)
    rows = list(Hb) + [lambda th: belt(th) - 0.11, lambda th: belt(th) - 0.03, belt, lambda th: (belt(th) + roof(th)) / 2, roof, lambda th: roof(th) + 0.04, 2.40, 2.55, 2.64]; k = len(Hb); S = Skin(b, rows, TH); body = []; n = S.n
    door = (5, 8); r_door = (2, k + 1)
    low = [S.part(0, r_door[0], col=PEARL), S.part(r_door[0], k, door[1], n + door[0], PEARL)]; body += low + [S.part(k, k + 1, door[1], n + door[0], col, 'colour'), S.part(k + 1, k + 2, door[1], n + door[0], METAL, 'metal')]
    body += [S.part(k + 4, k + 5, col=METAL, mat='metal'), S.part(k + 5, k + 8, col=col, mat='colour')]
    pil = [(4, 5), (8, 9), (12, 14), (17, 18), (21, 22)]; P_ = lambda a, c: S.part(k + 2, k + 4, a, c, PEARL)
    # posts: narrow plates over the glass band
    glass = S.part(k + 2, k + 4, n - 9, n + 9, col=WHITE, mat='glass'); body += [S.part(k + 2, k + 4, 9, n - 9, PEARL), inside_out(S.part(k + 2, k + 4, 9, n - 9, DARK2, 'dark'), 0.05), b.panel([(0.30 * np.cos(t), 0.30 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 15)[:-1]], (0.62, 1.74), 'back', 0.02, col=DARK, mat='dark'), b.panel([(0.30 * np.cos(t), 0.30 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 15)[:-1]], (-0.62, 1.74), 'back', 0.02, col=DARK, mat='dark')]
    for t in (46, 98, 120, 240, 262, 314):
        a = np.array([t - 4.0, t, t + 4.0]); Y = np.linspace(0, 1, 5)[:, None] * (roof(a) - belt(a) + 0.06) + belt(a) - 0.03; Q = b.at(np.broadcast_to(a, Y.shape), Y); body.append(grid(Q + b.normal(Q) * 0.022, b.normal(Q), PEARL, 'shell'))
    Q, Nn = S.loop(r_door[0], k + 2, door[0], door[1]); hole = lip(Q, Nn, 0.10, DARK)
    D = join([S.part(r_door[0], k, *door, PEARL, 'shell', 0.012), S.part(k, k + 1, *door, col, 'colour', 0.012), S.part(k + 1, k + 2, *door, METAL, 'metal', 0.012), lip(Q + Nn * 0.012, Nn, 0.07, DARK).flip()]); D = join([D, tube(b.onto([(-0.10, 0), (0.10, 0)], (0.55, 0.98), 'left', 0.05), 0.028, 5, mat='metal', col=METAL)])
    inner = inside_out(S.part(2, k + 2, door[1], n + door[0], DARK2, 'dark'), 0.05); body += [hole, inner, floor(b, 0.72), seats(1.06, -0.35), dash(1.12, 1.14, 2.1, col)]
    # wheel houses
    for sx in (1, -1):
        for z in (1.12, -1.12): h = ball(0.62, 14, 4, 0.42, 0.95, 1, 0, 90, col, 'colour'); body.append(h.move(sx * 1.30, 0.40, z)); body.append(lathe([(0.0, 0.0), (0.60, 0.0)], 14, DARK, 'dark').flip().scale((0.42, 1, 1)).move(sx * 1.30, 0.42, z))
    body.append(b.panel(rounded(1.30, 0.24, 0.12, 3), (0, 0.60), 'front', 0.03, col=DARK, mat='dark')); body.append(b.line([(x, 0.53 - 0.16 * np.cos(x / 0.62 * np.pi / 2)) for x in np.linspace(-0.62, 0.62, 11)], (0, 0.12), 'front', 0.055, closed=False, col=METAL, lift=0.05))
    for x in (0.72, -0.72): body.append(b.panel([(0.09 * np.cos(t), 0.09 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)[:-1]], (x, 0.88), 'back', 0.03, col=hexc(0xFF6A3C), mat='glow'))
    # roof rack + luggage
    rk = [tube(smoothpath([(0.78, 2.50, 0.60), (0.78, 2.72, 0.38), (0.78, 2.72, -0.95), (0.78, 2.50, -1.15)], 9), 0.032, 5), tube([(0.78, 2.72, 0.2), (-0.78, 2.72, 0.2)], 0.028, 5), tube([(0.78, 2.72, -0.8), (-0.78, 2.72, -0.8)], 0.028, 5)]; rk.append(mirror(rk[0])); body += rk
    lug = join([case(0.86, 0.36, 0.62, hexc(0xF4EADB), 'shell').turn(rot('y', 6)).move(0.32, 2.93, -0.12), case(0.60, 0.28, 0.46, SUNNY).turn(rot('y', -12)).move(0.28, 3.25, -0.14), roll(1.20, 0.17, hexc(0x5F7FD9)).move(0, 2.90, -0.70), ball(0.21, 12, 8, col=hexc(0xF7F3EC)).move(-0.46, 2.94, -0.05)])
    N = [dict(name='body', at=[0, 0.0, 0], mesh=join([ao(join(body)), glass])), dict(name='door', parent='body', mesh=ao(D)), dict(name='luggage', parent='body', mesh=lug)]
    drive(N, col, 1.33, 1.12, -1.12, fly=fly); r, e, l = lamp(0.27, col, 0.30); lat = [(0.86, 0.90)]
    for sx, s in ((1, 'L'), (-1, 'R')):
        p = b.onto(np.array([[0.0, 0.0]]), (sx * 0.80, 0.86), 'front', 0.03)[0]; N += [dict(name='lamp_' + s, parent='body', at=p, rot=[0, sx * np.sin(0.09), 0, np.cos(0.09)], mesh=join([r, e])), dict(name='lid_' + s, parent='lamp_' + s, mesh=l)]
    N += [dict(name='horn', parent='body', at=[1.40, 1.36, 1.10], rot=[0, 0.10, 0, 0.995], mesh=join([horn(col), tube([(0, 0, 0), (-0.14, -0.14, -0.03)], 0.03, 5, caps=False)])), dict(name='propeller', parent='body', at=[0, 1.60, -2.06], rot=[0, 1, 0, 0], mesh=propeller(SUNNY)), dict(name='stick', parent='body', mesh=tube([(0, 1.60, -1.60), (0, 1.60, -2.04)], 0.05, 6, caps=False))]
    return N, (0.6, 1.08, -0.42), (-0.6, 1.08, -0.42)


# ---------- 2: the dome. A round ladybird of a van: low bowl, a whole glass ball on top, frog eyes on the front fenders, the propeller on the dome like on a cap
def dome(fly):
    col = MANGO; b = Body(0.30, 1.72, 0.98, 1.52, 1.72, 1.86, 2.25, 2.1, 2.5); TH = np.arange(0, 360, 360 / 28); Hb = b.heights(8, -84, 26); k = len(Hb); S = Skin(b, list(Hb) + [1.36], TH); door = (6, 9); n = S.n
    y0 = Hb[-1]; c0 = (0, 1.30, 0.10); r0 = 1.34; body = []
    body += [S.part(0, 2, col=PEARL2), S.part(2, 5, door[1], n + door[0], PEARL), S.part(5, 6, door[1], n + door[0], METAL, 'metal'), S.part(6, k, door[1], n + door[0], col, 'colour')]
    Q, Nn = S.loop(2, k, *door); body.append(lip(Q, Nn, 0.10, DARK)); D = join([S.part(2, 5, *door, PEARL, 'shell', 0.012), S.part(5, 6, *door, METAL, 'metal', 0.012), S.part(6, k, *door, col, 'colour', 0.012), lip(Q + Nn * 0.012, Nn, 0.07, DARK).flip()])
    body += [inside_out(S.part(2, k, door[1], n + door[0], DARK2, 'dark'), 0.05)]
    # the deck between the bowl and the dome
    a = np.radians(TH); ring = np.stack([c0[0] + r0 * np.sin(a), np.full(n, 1.46), c0[2] + r0 * np.cos(a)], 1); top = S.P[-1]; body.append(smooth(grid(np.stack([top, top * [0.97, 1, 0.97] + [0, 0.07, 0], ring]), closed=True, col=col, mat='colour', out=lambda p: np.array([0, 1.0, 0]) + 0 * p), 60))
    body.append(ringof(r0, 0.075, 28, 6, METAL, 'metal').move(c0[0], 1.47, c0[2])); g = ball(r0, 28, 9, 1, 0.98, 1, 4, 90, WHITE, 'glass').move(c0[0], 1.38, c0[2])
    body += [floor(b, 0.62), seats(1.10, -0.30), dash(1.22, 1.02, 1.8, col)]
    for sx in (1, -1):
        for z in (1.02, -1.06): body.append(ball(0.64, 14, 5, 0.52, 0.86, 1.05, -12, 90, col if z > 0 else PEARL, 'colour' if z > 0 else 'shell').move(sx * 1.28, 0.52, z)); body.append(lathe([(0.0, 0.0), (0.62, 0.0)], 14, DARK, 'dark').flip().scale((0.52, 1, 1.05)).move(sx * 1.28, 0.44, z))
    body.append(b.panel([(0.52 * np.cos(t), 0.13 * np.sin(t) - 0.10 * np.cos(t) ** 2 * -1) for t in np.linspace(0, 2 * np.pi, 17)[:-1]], (0, 0.72), 'front', 0.03, col=DARK, mat='dark')); body.append(b.line([(x, 0.20 * (x / 0.6) ** 2) for x in np.linspace(-0.6, 0.6, 11)], (0, 0.50), 'front', 0.05, closed=False, col=METAL, lift=0.03))
    for x in (0.6, -0.6): body.append(b.panel([(0.10 * np.cos(t), 0.10 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)[:-1]], (x, 0.86), 'back', 0.03, col=hexc(0xFF6A3C), mat='glow'))
    body.append(lathe([(0.20, 0.0), (0.20, 0.05), (0.11, 0.10), (0.05, 0.12), (0.05, 0.26)], 12, METAL, 'metal', 50).move(c0[0], 1.38 + r0 * 0.98 - 0.03, c0[2]))
    lug = join([case(0.95, 0.34, 0.46, hexc(0xF4EADB), 'shell').move(0.05, 1.66, -1.54), roll(1.0, 0.15, hexc(0x5F7FD9)).move(0.0, 1.96, -1.52)]); body += [tube(smoothpath([(0.62, 1.42, -1.30), (0.62, 1.50, -1.82), (0, 1.52, -1.92), (-0.62, 1.50, -1.82), (-0.62, 1.42, -1.30)], 13), 0.03, 5)]
    N = [dict(name='body', mesh=join([ao(join(body)), g])), dict(name='door', parent='body', mesh=ao(D)), dict(name='luggage', parent='body', mesh=lug)]; drive(N, col, 1.30, 1.02, -1.06, fly=fly); r, e, l = lamp(0.30, col, 0.24)
    for sx, s in ((1, 'L'), (-1, 'R')): N += [dict(name='lamp_' + s, parent='body', at=[sx * 0.98, 1.16, 1.42], rot=[0, sx * 0.08, 0, 0.997], mesh=join([r, e, ball(0.31, 12, 5, 1, 1, 0.8, col=col, mat='colour').move(0, 0, -0.16)])), dict(name='lid_' + s, parent='lamp_' + s, mesh=l)]
    N += [dict(name='horn', parent='body', at=[0, 1.40, 1.66], rot=[-0.10, 0, 0, 0.995], mesh=join([horn(CORAL), tube([(0, 0, 0), (0, -0.18, -0.05)], 0.03, 5, caps=False)])), dict(name='propeller', parent='body', at=[c0[0], 1.38 + r0 * 0.98 + 0.24, c0[2]], rot=[-np.sin(np.pi / 4), 0, 0, np.cos(np.pi / 4)], mesh=propeller(CORAL, 0.46))]
    return N, (0.6, 1.12, -0.36), (-0.6, 1.12, -0.36)


# ---------- 3: the whale. High round nose with one big pane from side to side, back runs down into a tail with two fins and the propeller at its end
def whale(fly, inv=False):
    col = SUNNY; UP_, LO_ = ((PEARL, 'shell'), (col, 'colour')) if inv else ((col, 'colour'), (PEARL, 'shell')); b = Body(0.34, 2.66, 1.12, lambda y: 1.48 - 0.12 * sst(1.4, 2.6, y), lambda y: 1.62 - 0.10 * sst(1.4, 2.6, y), lambda y: 2.05 - 0.55 * sst(1.3, 2.6, y), 2.5, 2.5, 2.4)
    TH = np.arange(0, 360, 360 / 28); mid = lambda th: np.abs((th + 180) % 360 - 180); wave = lambda th: 0.92 + 0.32 * sst(30, 150, mid(th)); Hb = b.heights(5, -84, -30)
    rows = list(Hb) + [wave, lambda th: wave(th) + 0.07, 1.30, 1.36, 1.76, 2.10, 2.36, 2.55, 2.64]; k = len(Hb); S = Skin(b, rows, TH); n = S.n; door = (6, 9); w0 = k + 3; pane = (n - 6, n + 6); body = []
    # below the wave pearl, above it the colour
    body += [S.part(0, 2, col=LO_[0], mat=LO_[1]), S.part(2, k, door[1], n + door[0], *LO_), S.part(k, k + 1, door[1], n + door[0], METAL, 'metal'), S.part(k + 1, w0, door[1], n + door[0], *UP_)]
    body += [S.part(w0, w0 + 5, door[1], n - 9, *UP_), S.part(w0 + 3, w0 + 5, n - 9, n + 9, *UP_), S.part(w0, w0 + 1, 6, 9, *UP_), S.part(w0 + 2, w0 + 3, 6, 9, *UP_), S.part(w0, w0 + 1, n - 9, n - 6, *UP_), S.part(w0 + 2, w0 + 3, n - 9, n - 6, *UP_)]; g = join([S.part(w0, w0 + 3, *pane, WHITE, 'glass')])
    Q, Nn = S.loop(w0, w0 + 3, *pane); body += [tube(Q + Nn * 0.01, 0.06, 6, True, METAL, 'metal', up=Nn), lip(Q, Nn, 0.08, DARK)]
    g = join([g, S.part(w0 + 1, w0 + 2, 6, 9, WHITE, 'glass'), S.part(w0 + 1, w0 + 2, n - 9, n - 6, WHITE, 'glass')])
    for c in (6, n - 9): Q, Nn = S.loop(w0 + 1, w0 + 2, c, c + 3); body.append(tube(Q + Nn * 0.01, 0.045, 5, True, METAL, 'metal', up=Nn))
    Q, Nn = S.loop(2, w0, *door); body.append(lip(Q, Nn, 0.10, DARK)); D = join([S.part(2, k, *door, *LO_, 0.012), S.part(k, k + 1, *door, METAL, 'metal', 0.012), S.part(k + 1, w0, *door, *UP_, 0.012), lip(Q + Nn * 0.012, Nn, 0.07, DARK).flip()])
    body += [inside_out(S.part(2, w0 + 5, 9, n - 9, DARK2, 'dark'), 0.05), inside_out(S.part(2, w0, n - 9, n + 6, DARK2, 'dark'), 0.05), floor(b, 0.64), seats(1.00, -0.42), dash(1.14, 1.00, 2.0, hexc(0xFFFFFF)), rbox(1.9, 1.2, 0.08, 0.03, 1, DARK2, 'dark').move(0, 1.3, -1.02)]
    # tail
    T = smoothpath([(0, 1.45, -1.55), (0, 1.55, -2.15), (0, 1.86, -2.60), (0, 2.26, -2.82)], 9); tl = tube(T, np.array([0.86, 0.66, 0.51, 0.40, 0.32, 0.26, 0.21, 0.17, 0.15]), 14, col=UP_[0], mat=UP_[1], caps=True); w = sst(-2.35, -1.75, tl.P[..., 2])[..., None]; tl.N = unit(tl.N * (1 - w) + b.normal(np.clip(tl.P, [-9, 0.5, -9], [9, 2.4, 9])) * w); body.append(tl)
    for sx in (1, -1):
        X = np.array([(0.05, -0.12), (0.45, -0.10), (0.86, 0.10), (0.94, 0.30), (0.80, 0.34), (0.48, 0.22), (0.10, 0.20)]); m2 = X.mean(0); U = lambda f, h: np.stack([(m2[0] + (X[:, 0] - m2[0]) * f), np.full(len(X), h), -(m2[1] + (X[:, 1] - m2[1]) * f)], 1); f = smooth(grid(np.stack([U(0.01, -0.06), U(0.8, -0.06), U(1, 0), U(0.8, 0.06), U(0.01, 0.06)]), closed=True, col=col, mat='colour', out=lambda p: p - np.array([m2[0], 0, -m2[1]])), 60); f = f.turn(rot('x', 30)).move(0, 2.16, -2.76); body.append(f if sx > 0 else mirror(f))
    for sx in (1, -1):
        for z in (1.00, -1.16): body.append(ball(0.62, 14, 4, 0.46, 0.92, 1.02, 0, 90, *(LO_ if not inv else (col, 'colour'))).move(sx * 1.32, 0.42, z)); body.append(lathe([(0.0, 0.0), (0.60, 0.0)], 14, DARK, 'dark').flip().scale((0.46, 1, 1.02)).move(sx * 1.32, 0.43, z))
    body.append(b.line([(x, 0.18 * (x / 0.75) ** 2) for x in np.linspace(-0.75, 0.75, 13)], (0, 0.62), 'front', 0.05, closed=False, col=DARK, mat='dark', lift=0.0))
    for x in (0.95, -0.95): body.append(b.panel([(0.09 * np.cos(t), 0.09 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)[:-1]], (x, 0.94), 'back', 0.03, col=hexc(0xFF6A3C), mat='glow'))
    rk = [tube([(0.66, 2.52, 0.10), (0.66, 2.72, -0.05), (0.66, 2.72, -0.85), (0.66, 2.44, -1.0)], 0.032, 5)]; rk += [mirror(rk[0]), tube([(0.66, 2.72, -0.1), (-0.66, 2.72, -0.1)], 0.028, 5), tube([(0.66, 2.72, -0.8), (-0.66, 2.72, -0.8)], 0.028, 5)]; body += rk
    lug = join([case(0.90, 0.36, 0.56, CORAL).turn(rot('y', 5)).move(0.12, 2.92, -0.34), roll(1.05, 0.15, hexc(0x5F7FD9)).move(0, 2.88, -0.78), case(0.5, 0.26, 0.4, hexc(0xF4EADB), 'shell').turn(rot('y', -14)).move(0.1, 3.23, -0.32)])
    N = [dict(name='body', mesh=join([ao(join(body)), g])), dict(name='door', parent='body', mesh=ao(D)), dict(name='luggage', parent='body', mesh=lug)]; drive(N, hexc(0xFF8A3D) * 0 + col, 1.36, 1.00, -1.16, fly=fly); r, e, l = lamp(0.22, col, 0.26)
    for sx, s in ((1, 'L'), (-1, 'R')):
        p = b.onto(np.array([[0.0, 0.0]]), (sx * 0.92, 0.90), 'front', 0.03)[0]; N += [dict(name='lamp_' + s, parent='body', at=p, rot=[0, sx * np.sin(0.2), 0, np.cos(0.2)], mesh=join([r, e])), dict(name='lid_' + s, parent='lamp_' + s, mesh=l)]
    N += [dict(name='horn', parent='body', at=[-0.30, 2.78, 0.45], mesh=join([horn(CORAL), tube([(0, 0, 0), (0, -0.2, -0.02)], 0.03, 5, caps=False)])), dict(name='propeller', parent='body', at=[0, 2.36, -2.98], rot=[-np.sin(0.45), np.cos(0.45) * 0, 0, np.cos(0.45)], mesh=propeller(CORAL, 0.40))]
    N[-1]['rot'] = [0, np.cos(0.3), np.sin(0.3), 0]; return N, (0.6, 1.02, -0.50), (-0.6, 1.02, -0.50)


def whale2(fly): return whale(fly, True)


if __name__ == '__main__':
    out = sys.argv[1]; names = sys.argv[2:] or ['bubble', 'dome', 'whale', 'whale2']
    for n in names:
        for fly in (False, True):
            N, a, b = globals()[n](fly); N += [dict(name='seat_fox', parent='body', at=a), dict(name='seat_rob', parent='body', at=b)]; t = write_glb(os.path.join(out, 'van_%s%s.glb' % (n, '_fly' if fly else '')), N)
            if not fly: print(n, sum(t.values()), t)
