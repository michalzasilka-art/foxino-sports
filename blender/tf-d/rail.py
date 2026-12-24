# TINY TEAM 2, planet 4 SKY RAIL CITY: ROUGH pieces for the sheet of two ideas (Blender D). python rail.py <out> writes rail.glb and prints the triangles.
# Metres, y up, everything looks and drives to +z. The rail runs through y 0 of the train: top of the beam = 0. Every piece is neutral: green parts carry the material F_Colour, so another game gives another colour.
import sys
import numpy as np
from worlds import *

GRN, GRN2, LIME, MINTP, GLS, GLS2, GLS3, HONEY, INK, CREAM, WOODY, PINK, YEL, USEC, DARKB, STEEL = [hexc(h) for h in (0x4FB53A, 0x2F8A3A, 0xBDEB62, 0xE4F6E2, 0x3F8FA8, 0x8FD0DC, 0xD6F3F0, 0xF6A91F, 0x10142E, 0xFFF6E2, 0x9A6B3E, 0xFF9C8A, 0xFFC93A, 0x19F0DC, 0x223056, 0xDCE4F2)]
COL, SH, DK, MT, GL = 'colour', 'shell', 'dark', 'metal', 'glow'
NEAR = True


def loft(Z, n, pw=2.4, split=-0.15, cols=((GRN, COL), (WHITE, SH)), deg=60):
    """a soft body along z. Z = rows of (z, half width, height above, depth below, y of the middle); above the line `split` (sine of the angle) the first colour, below it the second"""
    a = 2 * np.pi * np.arange(n) / n; s, c = np.sin(a), np.cos(a); e = 2 / pw; P = []
    for z, w, h, d, y in Z: P.append(np.stack([w * np.sign(c) * np.abs(c) ** e, y + np.where(s > 0, h, d) * np.sign(s) * np.abs(s) ** e, np.full(n, z)], 1))
    P = np.array(P); m = grid(P, None, WHITE, SH, True, out=lambda q: q * [1, 1, 0]); caps = [tris([[P[i, j], P[i, (j + 1) % n], P[i].mean(0)] for j in range(n)]) for i in (0, -1)]
    for k, q in enumerate(caps): caps[k] = q if (np.cross(q.P[:, 1] - q.P[:, 0], q.P[:, 2] - q.P[:, 0])[:, 2].sum() > 0) == (k == 1) else q.flip()
    m = smooth(join([m] + caps), deg); mid = np.interp(m.P[..., 2].mean(1), [z[0] for z in Z], [z[4] for z in Z]) + split; up = m.P[..., 1].mean(1) > mid
    A, B = m.keep(up).paint(*cols[0]), m.keep(~up).paint(*cols[1]); return join([A, B])


def foot(s, z=0):      # a gecko foot: a short leg that goes round the beam, four round toes with a pad of light
    m = [tube([(s * 1.05, 0.72, z), (s * 1.75, 0.62, z + 0.10), (s * 1.62, 0.10, z + 0.25)], [0.34, 0.30, 0.24], 8 if NEAR else 5, col=GRN, mat=COL), ball(0.42, 10, 5, sy=0.45, col=GRN2, mat=COL).move(s * 1.55, -0.10, z + 0.30)]
    for a in (-52, -16, 20, 56) if NEAR else (-30, 30): d = np.array([np.sin(np.radians(a)) * 0.55 - s * 0.25, 0, np.cos(np.radians(a)) * 0.62]); m.append(ball(0.21, 8, 4, sy=0.6, col=LIME, mat=COL).move(s * 1.55 + d[0], -0.16, z + 0.30 + d[2]))
    return join(m)


def spots(L): return [turned([(r, 0), (r * 0.8, 0.05), (0, 0.06)], [(LIME, COL)] * 2, 9, 60).turn(to(d)).move(*p) for r, p, d in L]


def head():
    b = loft([(-2.3, 1.05, 0.95, 0.42, 0.72), (-1.4, 1.22, 0.98, 0.46, 0.74), (-0.3, 1.62, 1.02, 0.52, 0.78), (0.7, 1.86, 0.98, 0.56, 0.80), (1.7, 1.66, 0.80, 0.54, 0.78), (2.5, 1.12, 0.56, 0.44, 0.74), (2.95, 0.52, 0.28, 0.26, 0.70)], 20 if NEAR else 10)
    t = np.linspace(-1, 1, 15); a = t * 1.32; m = [b, tube(np.stack([1.80 * np.sin(a), 0.66 + 0.30 * np.abs(t) ** 2.2, 0.72 + 2.22 * np.cos(a)], 1), 0.055, 5, col=DARKB, mat=DK, up=(0, 1, 0))]
    for s in (1, -1):
        m.append(ball(0.09, 7, 4, col=DARKB, mat=DK).move(s * 0.26, 1.02, 2.86)); m.append(turned([(0.74, -0.35), (0.76, 0.10), (0.60, 0.26)], [(GRN2, COL)] * 2, 14, 60).turn(to((s * 0.72, 0.42, 0.55))).move(s * 1.26, 1.52, 0.98))
    m += spots([(0.30, (0.0, 1.76, 0.1), (0, 1, 0)), (0.20, (0.45, 1.74, -0.55), (0.2, 1, 0)), (0.20, (-0.45, 1.74, -0.55), (-0.2, 1, 0)), (0.16, (0, 1.66, 1.2), (0, 1, 0.25))]); m += [foot(1, -0.9), foot(-1, -0.9)]
    # where VOLT stands: a round deck behind the head with a low rim
    m.append(turned([(0.0, 1.66), (0.98, 1.66), (1.0, 1.80), (1.12, 1.80), (1.14, 1.40)], [(STEEL, SH), (WHITE, SH), (WHITE, SH), (WHITE, SH)], 18, 40).move(0, 0, -1.35)); return join(m)


def eye(): return join([ball(0.62, 16, 9, col=HONEY, mat=COL), turned([(0.40, 0.475), (0.30, 0.56), (0, 0.635)], [(INK, DK)] * 2, 14, 60).turn(rot('x', 90)), turned([(0.13, 0.62), (0, 0.66)], [(WHITE, GL)], 7, 80).turn(rot('x', 66)).turn(rot('y', 14))])


def lid():      # a peel that turns round the x axis of the eye: 0 = shut, back = open
    l = np.radians(np.linspace(4, 176, 13)); T = np.radians(np.linspace(0, 150, 7)); r = 0.67; P = np.array([[(r * np.cos(x), r * np.sin(x) * np.sin(t), r * np.sin(x) * np.cos(t)) for x in l] for t in T])
    return join([smooth(grid(P, None, GRN, COL, out=lambda q: q), 60), tube(P[0], 0.05, 5, col=GRN2, mat=COL, up=(0, 1, 0))])


def lamp():      # VOLT's big lamp on a fork; its light side looks to +z
    return join([tube([(0, -0.55, 0), (0, 0, 0)], 0.09, 6, col=STEEL), turned([(0.12, -0.42), (0.34, -0.30), (0.42, 0.10), (0.46, 0.24), (0.40, 0.26)], [(DARKB, DK), (WHITE, SH), (hexc(0xF0382C), COL), (WHITE, SH)], 14, 45).turn(rot('x', 90)), turned([(0.40, 0.24), (0, 0.26)], [(USEC, GL)], 14, 80).turn(rot('x', 90))])


def body():      # the middle waggon: a glass belly for the words of the group, open above
    b = loft([(-1.95, 0.80, 0.72, 0.40, 0.72), (-1.5, 1.18, 0.95, 0.46, 0.74), (0, 1.30, 0.98, 0.50, 0.76), (1.5, 1.18, 0.95, 0.46, 0.74), (1.95, 0.80, 0.72, 0.40, 0.72)], 18 if NEAR else 9); m = [b, foot(1), foot(-1)]
    m.append(turned([(1.02, 1.66), (1.10, 1.92), (1.00, 1.98), (0.94, 1.74), (0, 1.74)], [(WHITE, SH), (WHITE, SH), (WHITE, SH), (DARKB, DK)], 20, 40).scale((1, 1, 1.45))); return join(m + spots([(0.18, (1.22, 1.15, 1.0), (1, 0.4, 0)), (0.18, (-1.22, 1.15, 1.0), (-1, 0.4, 0)), (0.18, (1.22, 1.15, -1.0), (1, 0.4, 0)), (0.18, (-1.22, 1.15, -1.0), (-1, 0.4, 0))]))


def rear():      # the last part with PIX and the engine; the tail begins at z -2.2
    b = loft([(-2.4, 0.62, 0.55, 0.36, 0.72), (-1.6, 1.02, 0.85, 0.44, 0.74), (0, 1.30, 0.98, 0.50, 0.76), (1.4, 1.18, 0.95, 0.46, 0.74), (1.9, 0.80, 0.72, 0.40, 0.72)], 18 if NEAR else 9); m = [b, foot(1, -0.2), foot(-1, -0.2)]
    m.append(turned([(0.0, 1.66), (0.98, 1.66), (1.0, 1.80), (1.12, 1.80), (1.14, 1.40)], [(STEEL, SH), (WHITE, SH), (WHITE, SH), (WHITE, SH)], 18, 40).move(0, 0, 0.05))
    for s in (1, -1): m.append(turned([(0.20, -0.75), (0.40, -0.70), (0.46, 0.2), (0.30, 0.55), (0.0, 0.60)], [(DARKB, DK), (WHITE, SH), (WHITE, SH), (GRN2, COL)], 12, 45).turn(rot('x', 90)).move(s * 1.42, 1.05, -1.0)); m.append(turned([(0.34, -0.72), (0, -0.60)], [(YEL, GL)], 12, 80).turn(rot('x', 90)).flip().move(s * 1.42, 1.05, -1.02))
    return join(m)


def lever(): return join([tube([(0, 0, 0), (0, 0.62, 0)], 0.055, 6, col=STEEL), ball(0.15, 10, 6, col=USEC, mat=GL).move(0, 0.70, 0), turned([(0.26, -0.05), (0.26, 0.05), (0, 0.07)], [(hexc(0x2A62F0), COL)] * 2, 12, 40)])


def tail(k):      # three joints of the tail, each 1.6 m long, thinner and thinner
    r = [0.62, 0.44, 0.28, 0.06]; return join([loft([(-1.6, r[k + 1], r[k + 1] * 0.95, r[k + 1] * 0.7, 0), (-0.8, (r[k] + r[k + 1]) / 2 * 1.04, (r[k] + r[k + 1]) / 2, (r[k] + r[k + 1]) / 2 * 0.75, 0), (0.12, r[k], r[k] * 0.95, r[k] * 0.7, 0)], 12 if NEAR else 6)] + spots([(0.13 - 0.03 * k, (0, r[k] * 0.86, -0.55), (0, 1, 0))]))


# ---------- the city: glass is PAINTED (a gradient, bright floors and slanting strips of light), no reflections
def glassy(m, h, seed=0, strips=3):
    P = m.P.mean(1); A = np.arctan2(P[:, 0], P[:, 2]); g = (sst(0, h, P[:, 1]))[:, None]; C = GLS * (1 - g) + GLS2 * g; q = (A * 1.6 + P[:, 1] * 0.10 + seed) % (2 * np.pi / strips * 1.6); C = np.where((q < 0.42)[:, None], C * 0.35 + GLS3 * 0.65, C); return M(m.P, m.N, np.repeat(C[:, None], 3, 1), m.m)


def plate(R, h, y, n, col=WHITE, r=0.35): return turned([(0, y), (R - r, y), (R, y + r), (R, y + h - r), (R - r, y + h), (0, y + h)], [(col, SH)] * 5, n, 40)


def tower(kind, near=True):
    n = 20 if near else 8; m = []
    if kind == 'round':      # floors like coins, glass between them, a garden on the roof
        H, R = 30.0, 4.6; m.append(glassy(turned([(R - 0.5, y) for y in np.linspace(0, H, 11 if near else 3)], [(GLS, SH)] * (10 if near else 2), n, 60), H))
        for y in np.arange(0, H - 1, 5.0 if near else 15): m.append(plate(R, 0.7, y + 4.3, n))
        m.append(plate(R + 0.5, 1.0, H, n)); m.append(turned([(R - 0.4, H + 1.0), (R - 1.2, H + 1.35), (0, H + 1.5)], [(GRN, 'matt')] * 2, n, 60))
        for x, z, r in ((1.6, 1.0, 1.5), (-1.5, 0.6, 1.2), (0.3, -1.8, 1.0)) if near else ((0, 0, 2.2),): m.append(ball(r, 10 if near else 5, 6 if near else 3, sy=1.05, col=GRN if r > 1.1 else LIME, mat=COL).move(x, H + 1.6 + r * 0.8, z))
    elif kind == 'leaf':      # a leaf that stands: thin, pointed, a bright rib in the middle
        H = 44.0; t = np.linspace(0, 1, 13 if near else 5); w = 5.4 * np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)) ** 0.8 + 0.05; k = 16 if near else 6; a = 2 * np.pi * np.arange(k) / k; P = np.stack([np.stack([ww * np.cos(a), np.full(k, y * H), ww * 0.34 * np.sin(a)], 1) for y, ww in zip(t, w)]); m.append(glassy(smooth(grid(P, None, GLS, SH, True, out=lambda q: q * [1, 0, 1]), 60), H, 1.0, 2))
        for s in (1, -1): m.append(tube(np.stack([0 * t, t * H, s * w * 0.35], 1), 0.30, 5 if near else 3, col=WHITE, mat=SH, up=(0, 0, 1)))
        if near:
            for f in (0.26, 0.42, 0.58, 0.74):
                ww = float(np.interp(f, t, w))
                for s in (1, -1): m.append(tube([(0, f * H - 2.6, s * ww * 0.35), (ww * 0.6, f * H - 0.7, s * ww * 0.27), (ww * 0.97, f * H + 0.8, 0)], 0.16, 4, col=WHITE, mat=SH)); m.append(tube([(0, f * H - 2.6, s * ww * 0.35), (-ww * 0.6, f * H - 0.7, s * ww * 0.27), (-ww * 0.97, f * H + 0.8, 0)], 0.16, 4, col=WHITE, mat=SH))
    else:      # 'stack': three drums, each turned a little to the side, terraces full of green
        y = 0.0
        for R, h, dx in ((5.4, 11.0, 0.0), (4.4, 9.0, 0.9), (3.2, 7.0, -0.5)):
            g = turned([(R - 0.4, v) for v in np.linspace(0, h, 5 if near else 2)], [(GLS, SH)] * (4 if near else 1), n, 60); m.append(glassy(g, h, R).move(dx, y, 0)); y += h; m.append(plate(R + 0.4, 0.8, y, n).move(dx, 0, 0)); y += 0.8
            if near: m += [ball(0.85, 8, 5, col=GRN if i % 2 else LIME, mat=COL).move(dx + (R - 0.6) * np.sin(i * 1.26 + R), y + 0.5, (R - 0.6) * np.cos(i * 1.26 + R)) for i in range(5)]
    return join(m)


def wordtower(): return join([turned([(1.1, -22), (0.9, -4), (2.6, -1.0)], [(GLS2, SH), (WHITE, SH)], 14, 40), plate(4.2, 1.0, -1.0, 24), turned([(3.9, 0.02), (3.5, 0.05), (0, 0.05)], [(YEL, GL), (GRN, 'matt')], 24, 60)])


def post(): return join([tube([(0, -0.6, 0), (0, -30, 0)], [0.34, 0.5], 8, col=WHITE, mat=SH, caps=False), turned([(0.36, -1.5), (1.0, -0.62), (1.05, -0.45), (0, -0.42)], [(WHITE, SH), (GRN, COL), (GRN, COL)], 12, 45)])


def switch():      # a flower of glass on a stalk: VOLT's light opens it, then the points move
    m = [tube([(0, 0, 0), (0, 1.5, 0)], [0.16, 0.10], 7, col=WHITE, mat=SH), turned([(0.45, 0), (0.42, 0.14), (0.14, 0.22)], [(WHITE, SH)] * 2, 12, 45), turned([(0.0, 1.50), (0.30, 1.62), (0.34, 1.84), (0, 1.98)], [(DARKB, DK), (USEC, GL), (USEC, GL)], 12, 60)]
    for i in range(5): a = 72 * i; m.append(tube([(0, 1.55, 0.22), (0, 1.75, 0.62), (0, 2.15, 0.80)], [0.10, 0.24, 0.05], 5, col=GRN, mat=COL, up=(0, 1, 0), flat=0.4).turn(rot('y', a)))
    return join(m)


def cube(): return join([rbox(1.3, 1.3, 1.3, 0.16, 2, CREAM, SH)] + [ringof(0.72, 0.06, 4, 4, YEL, GL).turn(rot('y', 45)).scale((0.98, 1, 0.98)).move(0, s * 0.665, 0) for s in (1, -1)])


def pin(): return join([turned([(0.75, -2.2), (0.75, 1.95), (0.62, 2.1), (0, 2.1)], [(STEEL, SH), (WHITE, SH), (USEC, GL)], 18, 45), turned([(0, -2.35), (0.62, -2.35), (0.75, -2.2)], [(USEC, GL), (WHITE, SH)], 18, 45)])


def slab_(): return join([rbox(18, 1.4, 11, 0.35, 2, WHITE, SH), *[rbox(17.0, 0.06, 10.0, 0.02, 1, MINTP, 'matt').move(0, s * 0.70, 0) for s in (1, -1)]])


def station(): return join([plate(9.0, 1.2, -1.2, 40), turned([(8.6, 0.01), (8.2, 0.04), (3.0, 0.04)], [(YEL, GL), (MINTP, 'matt')], 40, 60), turned([(3.0, 0.04), (2.8, 0.10), (0, 0.10)], [(WHITE, SH), (GRN, COL)], 28, 60), turned([(1.4, -26), (1.2, -5), (4.5, -1.2)], [(GLS2, SH), (WHITE, SH)], 18, 40)])


def spinner(): return join([turned([(0, -0.35), (2.3, -0.35), (2.45, -0.2), (2.45, 0.0), (2.3, 0.12), (0, 0.12)], [(DARKB, DK), (WHITE, SH), (WHITE, SH), (WHITE, SH), (GRN, COL)], 26, 45)] + [rbox(0.35, 0.10, 1.5, 0.04, 1, WHITE, SH).move(0, 0.16, 1.35).turn(rot('y', 90 * i)) for i in range(4)])


def island(R=95.0):      # the ground of a city: a flat dish, green squares, white streets
    n = 48; m = [turned([(0, -9), (R * 0.72, -6.5), (R, -1.5), (R + 1, 0), (R - 1.5, 0.6), (R - 3, 0.2), (0, 0.2)], [(STEEL, 'matt'), (STEEL, 'matt'), (WHITE, SH), (WHITE, SH), (GRN, COL), (hexc(0xBFE3B4), 'matt')], n, 40)]
    for r in (22, 46, 70): m.append(ringof(r, 1.6, 48, 4, CREAM, 'matt', flat=0.12).move(0, 0.32, 0))
    return join(m)


def build(near=True):
    global NEAR
    NEAR = near; f = '' if near else '_far'; N = []
    N += [dict(name='Geck' + f, mesh=None), dict(name='Head' + f, parent='Geck' + f, at=[0, 0, 0], mesh=head()), dict(name='Lamp' + f, parent='Head' + f, at=[0, 2.55, -0.35], mesh=lamp())]
    for s, k in ((1, 'L'), (-1, 'R')): R = quat(to((0, 1, 0), (s * 0.55, 0, 1))); p = [s * 1.28, 1.56, 1.02]; N += [dict(name='Eye' + k + f, parent='Head' + f, at=p, rot=R, mesh=eye()), dict(name='Lid' + k + f, parent='Head' + f, at=p, rot=R, mesh=lid())]
    N += [dict(name='Body' + f, mesh=body()), dict(name='Rear' + f, mesh=rear()), dict(name='Lever' + f, parent='Rear' + f, at=[0, 1.66, 0.95], mesh=lever())]
    for k in range(3): N.append(dict(name='Tail%d' % (k + 1) + f, parent='Rear' + f if k == 0 else 'Tail%d' % k + f, at=[0, 0.75, -2.3] if k == 0 else [0, 0, -1.55], mesh=tail(k)))
    for k in ('round', 'leaf', 'stack'): N.append(dict(name='Tower_' + k + f, mesh=tower(k, near)))
    if near: N += [dict(name=k, mesh=v()) for k, v in (('Wordtower', wordtower), ('Post', post), ('Switch', switch), ('Cube', cube), ('Pin', pin), ('Slab', slab_), ('Station', station), ('Spinner', spinner), ('Island', island))]
    return N


if __name__ == '__main__':
    A, B = build(True), build(False); write_glb(sys.argv[1] + '/rail.glb', A + B); cnt = lambda L: {o['name']: len(o['mesh']) for o in L if o.get('mesh') is not None}
    a, b = cnt(A), cnt(B); print(a); print(b); tr = lambda d: sum(v for k, v in d.items() if k.split('_')[0] in ('Head', 'Lamp', 'EyeL', 'EyeR', 'LidL', 'LidR', 'Body', 'Rear', 'Lever', 'Tail1', 'Tail2', 'Tail3')); print('the train near', tr(a), 'far', tr(b))
