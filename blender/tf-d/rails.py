# RAILS, FLOORS WITH TWO SIDES, SMALL MACHINES AND TOWERS (Blender D, planet 4 of TINY TEAM 2; made for any game). python rails.py <out> writes rails.glb and prints the triangles.
# Metres, y up, +z ahead. What lies in the rail or in a floor has its origin in the MIDDLE of the thickness (0.70 m: top y 0.35, underside -0.35) and looks the same from both sides; what stands has its origin at its foot.
# Names say what a piece is. <name>_far = the light form. F_Colour = green, F_Colour-1 = lime: both can be tinted. The beam of the rail itself is made by rail.js from one line.
import sys
import numpy as np
from worlds import *
from gecko import g, bar, leg, DK, SH, MT, GL, CO, STEEL, SMOKE, WARMW, SUNY

MINT, SAND, GLA, GLB_, GLC, CREAM, ROOF = [hexc(h) for h in (0xCBEBD3, 0xFFF0D8, 0x2E86A6, 0x7CC9DA, 0xDDF7F6, 0xFFF8EA, 0x8FD98A)]; MA = 'matt'; T2 = 0.35      # T2 = half the thickness of a floor
def two(m): return join([m, m.turn(rot('z', 180))])      # the same on the other side
def lathed(pts, parts, n, deg=45): m = turned(pts, parts, n, deg); f = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0]); return m if np.sum(f * m.N.mean(1)) > 0 else m.flip()


# ---------- the rail: what sits on the beam (2.6 m wide)
def around(x0, y0, z0, z1, r, col, mat, k=2):      # a sleeve round the beam: half width x0, half height y0
    o = np.array(rounded(x0 * 2, y0 * 2, r, k)); P = np.array([[(x, y, z) for x, y in o] for z in (z0, z1)]); return smooth(grid(P, None, col, mat, True, out=lambda q: q * [1, 1, 0]), 50)


def collar(near):      # over the joint of two beams
    k = 2 if near else 1; m = [around(1.36, 0.41, -0.22, 0.22, 0.16, g(), 'tint', k)]
    for s in (1, -1): a = np.array(rounded(2.72, 0.82, 0.16, k)); b = np.array(rounded(2.60, 0.70, 0.12, k)); P = np.array([[(x, y, s * 0.22) for x, y in a], [(x, y, s * 0.27) for x, y in b]]); m.append(smooth(grid(P, None, WHITE, SH, True, out=lambda q, s=s: q * 0 + [0, 0, s]), 50))
    return join(m)


def hoop(near, R=7.5):      # it floats and holds the beam; the train runs through it, on both sides of the beam
    n = 32 if near else 18; o = ringof(R, 0.30, n, 6 if near else 3, WHITE, SH).turn(rot('x', 90)); q = o.P.mean(1); f = unit(np.cross(o.P[:, 1] - o.P[:, 0], o.P[:, 2] - o.P[:, 0])); inn = np.sum(f * unit(q * [1, 1, 0]), 1) < (-0.6 if near else -2); o.C[inn] = 1; o.m[inn] = MATS.index('way'); m = [o]      # its inner side is a line of light
    for s in (1, -1):
        m.append(tube([(s * 1.30, 0, 0), (s * 2.6, 0, 0), (s * (R - 0.1), 0, 0)], [0.34, 0.20, 0.30], 8 if near else 4, col=WHITE, mat=SH, up=(0, 1, 0), caps=False)); m.extend([rbox(0.34, 0.86, 1.30, 0.12, 1, g(), 'tint').move(s * 1.36, 0, 0)] if near else [])
        m.append(turned([(0, -0.95), (0.34, -0.80), (0.50, -0.2), (0.50, 0.2), (0.34, 0.80), (0, 0.95)] if near else [(0, -0.95), (0.50, 0), (0, 0.95)], [(g(), 'use'), (WHITE, SH), (g(), 'tint'), (WHITE, SH), (g(), 'use')] if near else [(WHITE, SH), (WHITE, SH)], 10 if near else 6, 50).move(s * R, 0, 0))
    return join(m)


def holder(near, R=3.5):      # the small one: two arms that float left and right of the beam; nothing in the way of a camera
    m = []
    for s in (1, -1):
        m.append(tube([(s * 1.30, 0, 0), (s * 2.2, 0, 0), (s * R, 0, 0)], [0.32, 0.17, 0.26], 8 if near else 4, col=WHITE, mat=SH, up=(0, 1, 0), caps=False)); m += [rbox(0.34, 0.86, 1.30, 0.12, 1, g(), 'tint').move(s * 1.36, 0, 0)] if near else []
        m.append(turned([(0, -0.80), (0.30, -0.68), (0.46, -0.18), (0.46, 0.18), (0.30, 0.68), (0, 0.80)] if near else [(0, -0.80), (0.46, 0), (0, 0.80)], [(g(), 'use'), (WHITE, SH), (g(), 'tint'), (WHITE, SH), (g(), 'use')] if near else [(WHITE, SH), (WHITE, SH)], 12 if near else 6, 50).move(s * R, 0, 0))
    return join(m)


def buffer(near):      # the end of a rail: a soft round nose
    b = ball(1.0, 18, 5, lo=-6, col=g(), mat='tint1').turn(rot('x', 90)).scale((1.42, 0.50, 0.60)); return join([b.move(0, 0, 0.12), around(1.46, 0.52, -0.40, 0.14, 0.2, WHITE, SH, 2 if near else 1)] + [ringof(1.0, 0.05, 18, 3, g(), 'use').turn(rot('x', 90)).scale((1.24, 0.44, 1)).move(0, 0, 0.42)] * bool(near))


def hop(near): return join([ringof(3.4, 0.16, 26 if near else 14, 5 if near else 3, g(), 'way').turn(rot('x', 90)), ringof(3.72, 0.13, 26 if near else 14, 4 if near else 3, WHITE, SH).turn(rot('x', 90))])      # a ring to jump through


# ---------- floors: every one has two finished sides, mint on top, sand under it
def edgebox(w, d): return rbox(w - 0.03, T2 * 2, d - 0.03, 0.10, 1, WHITE, SH)
def quad(w, d, col, mat=MA): return tris([[(-w / 2, 0, -d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2)], [(-w / 2, 0, -d / 2), (-w / 2, 0, d / 2), (w / 2, 0, d / 2)]], [[(0, 1, 0)] * 3] * 2, col, mat)      # a flat piece that looks up
def tile(w=4.0, d=4.0): return join([edgebox(w, d), quad(w - 0.36, d - 0.36, MINT).move(0, T2 + 0.012, 0), quad(w - 0.36, d - 0.36, SAND).turn(rot('z', 180)).move(0, -T2 - 0.012, 0)])


def holed(w, r, near=True, n=24, lamp='use'):      # a square floor with a round hole in the middle
    a = 2 * np.pi * np.arange(n) / n; c, s = np.sin(a), np.cos(a); k = 1 / np.maximum(np.abs(c), np.abs(s)); sq = lambda h, y: np.stack([c * k * h, np.full(n, y), s * k * h], 1); ci = lambda q, y: np.stack([c * q, np.full(n, y), s * q], 1); h = w / 2 - 0.015
    up = lambda q: q * 0 + [0, 1, 0]; G = lambda A, B, col, mat, o: grid(np.array([A, B]), None, col, mat, True, out=o); m = []
    for sg, cc in ((1, MINT), (-1, SAND)):
        f = lambda q, sg=sg: q * 0 + [0, sg, 0]; y = sg * T2; m += [G(sq(h - 0.06, y), sq(h - 0.17, y), WHITE, SH, f), G(sq(h - 0.17, y + sg * 0.006), ci(r + 0.30, y + sg * 0.006), cc, MA, f), G(ci(r + 0.30, y + sg * 0.01), ci(r + 0.22, y + sg * 0.05), WHITE, SH, f), G(ci(r + 0.22, y + sg * 0.05), ci(r + 0.08, y + sg * 0.05), g(), lamp, f), G(ci(r + 0.08, y + sg * 0.05), ci(r, y + sg * 0.01), WHITE, SH, f), G(sq(h, y - sg * 0.06), sq(h - 0.06, y), WHITE, SH, lambda q, sg=sg: q * [1, 0, 1] + [0, sg, 0])]
    return join(m + [G(sq(h, -T2 + 0.06), sq(h, T2 - 0.06), WHITE, SH, lambda q: q * [1, 0, 1]), G(ci(r, -T2), ci(r, T2), g(0.8), 'tint', lambda q: q * [-1, 0, -1])])


def window(w=4.0):      # one sees who walks on the other side
    m = [holed(w, 1.42, lamp='tint1')]; d = lambda y, sg: turned([(1.42, y), (0, y)], [(hexc(0xBFF3F2), 'glass')], 24, 60) if sg > 0 else turned([(0, y), (1.42, y)], [(hexc(0xBFF3F2), 'glass')], 24, 60); sh = [join([rbox(w_, 0.012, l, 0.004, 1, WHITE, SH).turn(rot('y', 45)).move(x, sg * (T2 - 0.004), x) for x, w_, l in ((-0.30, 0.20, 1.5), (-0.02, 0.07, 1.8))]) for sg in (1, -1)]; return join(m + sh + [d(T2 - 0.02, 1), d(-T2 + 0.02, -1)])      # (two painted streaks of shine)


def fence(l=4.0):      # a low rail along an edge (at x 0, it runs along z); stands on y 0
    return join([tube([(0, 0.86, -l / 2 + 0.06), (0, 0.86, l / 2 - 0.06)], 0.06, 6, col=g(), mat='tint'), *[quad(0.50, l - 0.5, hexc(0xBFF3F2), 'glass').turn(rot('z', a)).move(0, 0.50, 0) for a in (90, -90)]] + [rbox(0.14, 0.86, 0.14, 0.05, 1, WHITE, SH).move(0, 0.43, z) for z in (-l / 2 + 0.2, l / 2 - 0.2)])


def bridge(): return join([rbox(1.9, 0.16, 2.2, 0.07, 1, WHITE, SH).move(0, 0, 1.0), *[rbox(1.6, 0.02, 1.7, 0.008, 1, c, MA).move(0, s * 0.085, 1.05) for s, c in ((1, MINT), (-1, SAND))], *[rbox(1.7, 0.03, 0.10, 0.012, 1, g(), 'way').move(0, s * 0.085, 2.0) for s in (1, -1)], tube([(-0.98, 0, 0), (0.98, 0, 0)], 0.13, 8, col=g(), mat='tint')])      # a flap: turns round x at its back edge


# ---------- things in the floors
def pin(near=True): n = 18; return two(lathed([(0.72, 0.0), (0.72, 0.62), (0.76, 0.64), (0.76, 0.96), (0.70, 1.16), (0.60, 1.24), (0.50, 1.24), (0.46, 1.21), (0, 1.21)], [(WHITE, SH), (WHITE, SH), (g(), 'tint'), (g(), 'tint'), (WHITE, SH), (g(), 'use'), (g(), 'use'), (g(), 'tint1')], n))      # it goes through: what sinks here comes out there


def cube(near=True):
    k = 0.45; m = [rbox(0.90, 0.90, 0.90, 0.13, 2 if near else 1, WHITE, SH)]
    for a, b in ((0, 0), (0, 90), (0, 180), (0, 270), (90, 0), (-90, 0)): m.append(quad(0.60 if near else 0.64, 0.60, CREAM).turn(rot('x', 90)).move(0, 0, k + 0.008).turn(rot('y', b) @ rot('x', a)))
    for x in (1, -1) if near else ():
        for y in (1, -1):
            for z in (1, -1): m.append(ball(0.135, 6, 3, col=g(), mat='tint').move(x * 0.365, y * 0.365, z * 0.365))
    return join(m)


def spinner():      # it lies in Floor8_hole; four bars to push, two on every side
    top = lathed([(2.44, 0), (2.44, T2 - 0.03), (2.36, T2 + 0.05), (2.10, T2 + 0.05), (1.96, T2 + 0.03), (0.62, T2 + 0.03), (0.52, T2 + 0.16), (0.30, T2 + 0.24), (0, T2 + 0.26)], [(STEEL, SH), (WHITE, SH), (WHITE, SH), (g(), 'tint1'), (STEEL, SH), (WHITE, SH), (g(), 'tint'), (g(), 'use')], 22); m = [top, *[rbox(0.16, 0.03, 0.95, 0.012, 1, g(), 'way').move(0, T2 + 0.04, 1.28).turn(rot('y', a + 45)) for a in (0, 90, 180, 270)]]
    for s in (1, -1): m += [tube([(s * 1.62, T2, 0), (s * 1.62, T2 + 0.74, 0)], [0.07, 0.045], 6, col=STEEL, mat=MT), bar(True).move(s * 1.62, T2 + 0.06 + 0.742, 0)]
    return two(join(m))


# ---------- things that stand
def stalk(h, r0=0.16, r1=0.10, foot=0.45, n=12): return [turned([(foot, 0), (foot, 0.06), (foot * 0.86, 0.15), (r0, 0.24)], [(STEEL, MT), (WHITE, SH), (WHITE, SH)], n, 45), tube([(0, 0.2, 0), (0, h, 0)], [r0, r1], 8, col=WHITE, mat=SH, caps=False)]
def flower(): return join(stalk(1.45, 0.13, 0.085, 0.42) + [ringof(0.30, 0.05, 12, 3, g(), 'use').move(0, 0.17, 0), turned([(0.085, 1.42), (0.30, 1.56), (0.36, 1.74), (0.30, 1.86)], [(g(0.8), 'tint'), (g(), 'tint'), (g(), 'tint')], 12, 60), tube([(0, 0.62, 0.08), (0, 0.80, 0.34), (0, 0.80, 0.62), (0, 0.70, 0.80)], [0.05, 0.15, 0.12, 0.02], 5, col=g(), mat='tint', up=(0, 1, 0), flat=0.3), tube([(0, 0.42, -0.08), (0, 0.60, -0.32), (0, 0.60, -0.56), (0, 0.50, -0.70)], [0.05, 0.13, 0.10, 0.02], 5, col=g(), mat='tint', up=(0, 1, 0), flat=0.3)])
def flowerlight(): return ball(0.27, 12, 6, col=WARMW, mat=GL)
def petals():      # open; scale x and z 0.34, y 1.5 = shut
    m = []
    for i in range(6): Q = smoothpath([(0, 0, 0.18), (0, 0.10, 0.46), (0, 0.30, 0.74), (0, 0.58, 0.88)], 5); m.append(tube(Q, np.interp(np.linspace(0, 1, 5), [0, 0.35, 0.7, 1], [0.12, 0.30, 0.30, 0.05]), 5, col=g(), mat='tint1', up=np.array([[0, 1, -0.6]] * 5), flat=0.22).turn(rot('y', 60 * i + 30)))
    return join(m)


def frame(w, h): o = np.array(rounded(w, h, 0.34, 3)); i = np.array(rounded(w - 0.22, h - 0.22, 0.25, 3)); L = lambda q, z: np.array([(x, y, z) for x, y in q]); G = lambda A, B, c, t, o_: grid(np.array([A, B]), None, c, t, True, out=o_); return smooth(join([G(L(o, 0), L(o, 0.09), g(), 'tint', lambda q: q * [1, 1, 0]), G(L(o, 0.09), L(i, 0.12), g(), 'tint', lambda q: q * 0 + [0, 0, 1]), G(L(i, 0.12), L(i, 0.06), g(), 'way', lambda q: q * [-1, -1, 0])]), 40)
def plate(w, h, z): i = np.array(rounded(w - 0.22, h - 0.22, 0.25, 3)); return tris([[(0, 0, z), (i[k][0], i[k][1], z), (i[(k + 1) % len(i)][0], i[(k + 1) % len(i)][1], z)] for k in range(len(i))], None, CREAM, MA)
def sign(w=2.6, h=1.5): return join(stalk(1.25, 0.10, 0.09, 0.40) + [join([frame(w, h), plate(w, h, 0.06)]).turn(R).move(0, 1.20 + h / 2, 0) for R in (rot('y', 0), rot('y', 180))])


def perch(near):      # a small tower with a round window for a picture or a word; the light of the lamp fills its ring
    n = 20 if near else 10; m = [tube([(0, -3.4, 0), (0, -2.2, 0), (0, -1.0, 0)], [0.62, 0.36, 0.42], 10 if near else 6, col=WHITE, mat=SH), lathed([(0.42, -1.05), (1.5, -0.45), (1.9, -0.12), (1.9, 0.06), (1.7, 0.16), (0, 0.16)] if near else [(0.42, -1.05), (1.9, 0), (0, 0.16)], [(WHITE, SH), (g(), 'tint'), (WHITE, SH), (WHITE, SH), (ROOF, MA)] if near else [(WHITE, SH), (ROOF, MA)], n)]
    d = lathed([(1.86, 0), (1.86, 0.18), (1.62, 0.26), (1.56, 0.16), (0, 0.16)] if near else [(1.86, 0), (1.7, 0.2), (0, 0.16)], [(g(), 'tint'), (g(), 'tint'), (WHITE, SH), (CREAM, MA)] if near else [(g(), 'tint'), (CREAM, MA)], 26 if near else 14).turn(rot('x', 90)); return join(m + [d.turn(R).move(0, 2.05, 0) for R in (rot('y', 0), rot('y', 180))])
def perchring(): return join([ringof(1.99, 0.085, 22, 3, g(), 'use').turn(rot('x', 90)).move(0, 0, s * 0.17) for s in (1, -1)])


def canopy():      # a leaf on a stalk: shade for a station
    n = 24; f = lambda d: 1 + 0.08 * np.cos(np.radians(d * 6)); m = stalk(2.75, 0.13, 0.09, 0.5) + [turned([(2.05, 2.42), (1.98, 2.56), (1.1, 2.90), (0, 3.05)], [(WHITE, SH), (g(), 'tint'), (g(), 'tint')], n, 60, out=f), lathed([(2.04, 2.43), (0.6, 2.78), (0.08, 2.80)], [(CREAM, MA), (CREAM, MA)], n).paint()]; u = turned([(0.08, 2.76), (0.6, 2.74), (2.05, 2.42)], [(CREAM, MA), (CREAM, MA)], n, 60, out=f); f_ = np.cross(u.P[:, 1] - u.P[:, 0], u.P[:, 2] - u.P[:, 0])[:, 1]; u = u if f_.mean() < 0 else u.flip(); return join([*m[:-1], u, ball(0.16, 8, 4, col=g(), mat='tint1').move(0, 3.08, 0)])


def seat(): return join([rbox(1.9, 0.12, 0.52, 0.05, 1, g(), 'tint1').move(0, 0.42, 0), *[turned([(0.26, 0), (0.12, 0.10), (0.12, 0.30), (0.30, 0.38)], [(WHITE, SH)] * 3, 10, 50).move(s * 0.62, 0, 0) for s in (1, -1)]])


def station(near, R=8.0, H=2.21):      # a round house between the two sides: its upper floor and its lower floor lie as high as the decks of the train (1.86 m over the beam)
    n = 32 if near else 20; half = [(R - 0.75, 0.0), (R - 0.75, 0.95), (R - 0.15, 1.35), (R, 1.55), (R, H - 0.26), (R - 0.14, H), (R - 0.50, H), (R - 0.62, H + 0.01), (0, H + 0.01)]; mats = [(GLB_, SH), (WHITE, SH), (WHITE, SH), (g(), 'tint'), (WHITE, SH), (WHITE, SH), (g(), 'way'), (MINT, MA)]
    if not near: half = [half[i] for i in (0, 1, 3, 5, 8)]; mats = [(GLB_, SH), (WHITE, SH), (WHITE, SH), (MINT, MA)]
    a = turned(half, mats, n, 40); i = np.arange(2 * n); c = i // 2; c = np.minimum(c, n - 1 - c); a.C[:2 * n] = np.where((c % 4 == 1)[:, None, None], GLC, np.where((c % 4 == 3)[:, None, None], GLA, GLB_)); b = a.turn(rot('z', 180)); b.C = b.C.copy(); b.C[b.m == MATS.index(MA)] = SAND; return join([a, b])


# ---------- the city: towers with their foot at y 0
def panes(m, n, rows, seed, H):      # painted glass, m = rows of n quads: a pale stripe every few columns, warm windows here and there
    r = np.random.default_rng(seed); i = np.arange(len(m)) // 2; c, w = i % n, i // n; t = (m.P.mean(1)[:, 1] / H)[:, None]; C = GLA * (1 - t) + GLB_ * t; C = np.where(((c % max(4, n // 3)) == 1)[:, None], C * 0.35 + GLC * 0.65, C); lit = r.random((n, rows)) < 0.10; C = np.where(lit[c, w][:, None], CREAM * [1, 0.88, 0.62], C); return M(m.P, m.N, np.repeat(C[:, None], 3, 1), m.m)
def glass(R, H, n, rows, seed, dx=0): return panes(turned([(R, y) for y in np.linspace(0, H, rows + 1)], [(GLA, SH)] * rows, n, 60), n, rows, seed, H)
def disc(R, y, h, n, near=True): e = min(0.28, h * 0.4); return lathed([(R - 0.75, y), (R, y + e), (R, y + h - e * 0.6), (R - 0.80, y + h)] if near else [(R - 0.75, y), (R, y + h * 0.5), (R - 0.80, y + h)], [(WHITE, SH)] * (3 if near else 2), n, 60)
def roof(R, y, n): return lathed([(R, y), (R * 0.7, y + 0.25), (0, y + 0.35)], [(ROOF, MA)] * 2, n, 60)
def bush(L, near): return [ball(r, 8 if near else 6, 5 if near else 3, sy=0.92, col=g(0.92 if i % 2 else 1), mat='tint1' if i % 3 == 2 else 'tint').move(x, y + r * 0.6, z) for i, (x, y, z, r) in enumerate(L)]


def tower(kind, near):
    n = 16 if near else 10
    if kind == 'disc':
        H = 30.0; ys = np.arange(4.3, 29, 5.0) if near else (9.0, 19.0); return join([glass(4.1, H, n, 6 if near else 3, 3), *[disc(4.75, y, 0.7, n, near) for y in ys], disc(5.1, H - 0.1, 1.0, n, near), roof(4.35, H + 0.85, n), *bush([(1.6, H + 1, 1.0, 1.6), (-1.6, H + 1, 0.5, 1.3), (0.3, H + 1, -1.9, 1.1)][:3 if near else 1], near)])
    if kind == 'leaf':
        H = 42.0; t = np.linspace(0, 1, 11 if near else 7); w = 5.2 * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 + 0.05; k = 16 if near else 10; a = 2 * np.pi * (np.arange(k) + 0.5) / k; P = np.stack([np.stack([ww * np.sin(a), np.full(k, y * H), ww * 0.36 * np.cos(a)], 1) for y, ww in zip(t, w)]); m = [panes(smooth(grid(P, None, GLA, SH, True, out=lambda q: q * [1, 0, 1]), 60), k, len(t) - 1, 8, H)]
        for s in (1, -1): m.append(tube(np.stack([s * w * 0.985, t * H, 0 * t], 1), 0.30 if near else 0.36, 5 if near else 3, col=WHITE, mat=SH, up=(0, 0, 1)))
        m += [tube(np.stack([0 * t, t * H * 0.975, s * w * 0.375], 1), 0.22 if near else 0.28, 4 if near else 3, col=WHITE, mat=SH, up=(1, 0, 0)) for s in ((1, -1) if near else ())]
        return join(m)
    if kind == 'pod':      # a round house on a stalk
        H = 30.0; f = [(1.5, 0), (0.95, 6), (0.85, H - 6.0), (1.7, H - 4.2)] if near else [(1.5, 0), (0.9, 8), (1.0, H - 4.6)]; p = [(1.7, H - 4.2), (4.6, H - 2.6), (5.4, H - 1.5), (5.4, H + 0.3), (4.7, H + 1.3), (2.6, H + 2.5), (0, H + 3.0)] if near else [(1.0, H - 4.6), (5.0, H - 1.7), (5.3, H + 0.3), (3.4, H + 2.1), (0, H + 3.0)]
        b = turned(p, [(WHITE, SH), (WHITE, SH), (GLB_, SH), (WHITE, SH), (g(), 'tint'), (g(), 'tint')] if near else [(WHITE, SH), (GLB_, SH), (g(), 'tint'), (g(), 'tint')], n, 55); k = np.abs(b.C[:, 0] - GLB_).sum(-1) < 1e-6; q = b.keep(k).move(0, -(H - 1.7), 0); q = panes(q, n, 1, 5, 2.1).move(0, H - 1.7, 0); m = [turned(f, [(WHITE, SH)] * (len(f) - 1), 10 if near else 6, 60), b.keep(~k), q]
        if near: m += [ringof(5.42, 0.16, 16, 4, g(), 'tint').move(0, H - 1.5, 0), tube([(0, H + 2.9, 0), (0, H + 6.4, 0)], [0.16, 0.06], 5, col=WHITE, mat=SH), ball(0.34, 8, 5, col=g(), mat='use').move(0, H + 6.5, 0), disc(1.75, 11, 0.7, 12)]
        return join(m)
    y = 0.0; m = []      # 'stack': three drums, terraces full of green
    for i, (R, h, dx) in enumerate(((5.2, 11.0, 0.0), (4.2, 9.0, 0.8), (3.1, 7.0, -0.4))):
        m.append(glass(R - 0.4, h, n, 3 if near else 1, 20 + i).move(dx, y, 0)); y += h; m.append(disc(R + 0.35, y - 0.1, 0.9, n, near).move(dx, 0, 0)); m.append(roof(R - 0.4, y + 0.75, n).move(dx, 0, 0)); y += 0.8
        if near and i < 2: m += bush([(dx + (R - 0.55) * np.sin(j * 1.4 + 2.4 + R), y, (R - 0.55) * np.cos(j * 1.4 + 2.4 + R), 0.9) for j in range(3)], True)
    return join(m + bush([(-0.4, y, 0, 1.7)], near))


def grove(near): return join([tube([(x, 0, z), (x, r * 1.3, z)], 0.24, 4 if near else 3, col=hexc(0xC59A6A), mat=MA, caps=False) for x, z, r in GR] + bush([(x, r * 1.1, z, r) for x, z, r in GR], near))
GR = [(0, 0, 2.3), (3.2, 1.4, 1.7), (-2.6, 2.0, 1.9), (0.8, -3.2, 1.5)]


def ground(near, R=92.0):      # a round island of a city: only its upper side, for nobody comes under it
    n = 32 if near else 24; GRS, STR = hexc(0xA9DE9C), hexc(0xF4F0E4); m = lathed([(R, -1.6), (R, 0), (R - 1.6, 0.5), (R - 3, 0.05), (60, 0.05), (56, 0.05), (32, 0.05), (28, 0.05), (0, 0.05)], [(WHITE, SH), (WHITE, SH), (WHITE, SH), (GRS, MA), (STR, MA), (GRS * 0.94, MA), (STR, MA), (GRS, MA)], n)
    st = [tris([[(-1.6, 0.09, 6), (1.6, 0.09, 6), (1.6, 0.09, R - 4)], [(-1.6, 0.09, 6), (1.6, 0.09, R - 4), (-1.6, 0.09, R - 4)]], [[(0, 1, 0)] * 3] * 2, STR, MA).turn(rot('y', 60 * i)) for i in range(6)]
    for x in st: up = np.cross(x.P[:, 1] - x.P[:, 0], x.P[:, 2] - x.P[:, 0])[:, 1] < 0; x.P[up] = x.P[up][:, ::-1]
    return join([m] + st)


def build():
    N = []; add = lambda n, a, b=None, parent=None, at=None: N.extend([dict(name=n, parent=parent, at=at, mesh=a)] + ([dict(name=n + '_far', mesh=b)] if b is not None else []))
    add('Collar', collar(True), collar(False)); add('Hoop', hoop(True), hoop(False)); add('Holder', holder(True), holder(False)); add('Buffer', buffer(True)); add('Jumpring', hop(True), hop(False))
    add('Floor4', tile()); add('Floor4_window', window()); add('Floor4_hole', holed(4.0, 0.80)); add('Floor8_hole', holed(8.0, 2.50, n=40)); add('Fence4', fence()); add('Bridge', bridge())
    add('Pin', pin()); add('Cube', cube(), cube(False)); add('Spinner', spinner())
    for i, (s, u) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))): R = rot('z', 0 if u > 0 else 180) @ rot('y', 0 if s > 0 else 180); N.append(dict(name='Spinner_grip%d' % (i + 1), parent='Spinner', at=[float(v) for v in R @ np.array([1.62, T2 + 0.06, 0])], rot=quat(R)))
    add('Flower', flower()); add('Flower_petals', petals(), None, 'Flower', [0, 1.70, 0]); add('Flower_light', flowerlight(), None, 'Flower', [0, 1.88, 0])
    add('Sign', sign()); N.append(dict(name='Sign_face', parent='Sign', at=[0, 1.95, 0.065])); N.append(dict(name='Sign_back', parent='Sign', at=[0, 1.95, -0.065], rot=quat(rot('y', 180))))
    add('Perch', perch(True), perch(False)); add('Perch_ring', perchring(), None, 'Perch', [0, 2.05, 0]); N.append(dict(name='Perch_face', parent='Perch', at=[0, 2.05, 0.17])); N.append(dict(name='Perch_back', parent='Perch', at=[0, 2.05, -0.17], rot=quat(rot('y', 180))))
    add('Canopy', canopy()); add('Seat', seat()); add('Station', station(True), station(False))
    for k in ('disc', 'leaf', 'pod', 'stack'): add('Tower_' + k, tower(k, True), tower(k, False))
    add('Grove', grove(True), grove(False)); add('Ground', ground(True), ground(False)); return N


if __name__ == '__main__':
    N = build(); write_glb(sys.argv[1] + '/rails.glb', N); print(', '.join('%s %d' % (o['name'], len(o['mesh'])) for o in N if o.get('mesh') is not None))
