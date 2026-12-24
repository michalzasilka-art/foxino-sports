# CLOCKWORK SET (Blender D, for planet 8 of TINY TEAM 2, made for any game): a big book whose pages are a floor, a round stand with teeth, small clockwork things and light things for far away.
# python clockset.py <out> writes clockset.glb and clockset.json (triangles, box, tint, moving nodes, places). makeKit() of shared/future/kit.js takes it like parcels.glb; <name>-far = the light form.
# Metres, y up, players walk to +z, +x = left; what has a front looks to -z. Royal blue, warm gold, cream enamel; F_Colour = the one tint of a piece.
import json, sys
import numpy as np
import grump
from worlds import *
from grump import wheel, coil, slab, arch, CREAM, HONEY, INK, BIRD, ROYAL3
from gecko import g

DK, SH, MT, GL, MA, TI = 'dark', 'shell', 'metal', 'glow', 'matt', 'tint'
PAGE, PAGE2, PINKC = [hexc(h) for h in (0xF6E4C1, 0xEBD3A6, 0xFF9C8C)]
BACK, FLAT = rot('y', 180), rot('x', 90)      # BACK: made looking to +z, delivered looking to -z
W, TH, Z = 14.0, 0.5, 4.008                    # a page: 14 m wide, 0.5 thick, 8 m long (and 8 mm more at both ends, or the sky shines through between two pages)


def up(X, y, col, mat=MA, s=1):      # a flat convex piece (x, z), looks up (s = 1) or down
    X = np.asarray(X, float); P = np.stack([X[:, 0], np.full(len(X), float(y)), X[:, 1]], 1); t = np.array([[P[0], P[i], P[i + 1]] for i in range(1, len(P) - 1)]); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 1]; t[f * s < 0] = t[f * s < 0][:, ::-1]; return tris(t, None, col, mat)
def lay(x0, x1, z0, z1, y, col, mat=MA, s=1): return up([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, col, mat, s)
def face(X, z, col, mat, s=-1):      # a flat convex piece (x, y) that looks to -z (s = -1) or +z
    X = np.asarray(X, float); P = np.stack([X[:, 0], X[:, 1], np.full(len(X), float(z))], 1); t = np.array([[P[0], P[i], P[i + 1]] for i in range(1, len(P) - 1)]); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]; t[f * s < 0] = t[f * s < 0][:, ::-1]; return tris(t, None, col, mat)


# ---------- 1. the book
def panel():      # a page: the same from both ends in z
    m = [lay(0, 0.10, -Z, Z, 0, BRASS, SH), lay(0.10, 1.15, -Z, Z, 0, PAGE), lay(1.15, 1.25, -Z, Z, 0, BRASS, SH), lay(1.25, 12.48, -Z, Z, 0, PAGE), lay(12.48, 12.6, -Z, Z, 0, BRASS, SH), lay(12.6, W - 0.08, -Z, Z, 0, ROYAL, SH)]
    m.append(tris([[(W - 0.08, 0, -Z), (W - 0.08, 0, Z), (W, -0.08, Z)], [(W - 0.08, 0, -Z), (W, -0.08, Z), (W, -0.08, -Z)], [(W, -0.08, -Z), (W, -0.08, Z), (W, -TH, Z)], [(W, -0.08, -Z), (W, -TH, Z), (W, -TH, -Z)]], None, BRASS, SH))
    for i in range(8): z = i - 3.5; b = i in (2, 5); m.append(lay(12.86 if b else 13.02, 13.62, z - (0.11 if b else 0.055), z + (0.11 if b else 0.055), 0.012, BRASS, SH))      # the minutes
    for i in range(8): e, l = np.radians(45 * i), 2.9 if i % 2 == 0 else 1.7; q = lambda a, d: (6.86 + d * np.sin(a), d * np.cos(a)); m.append(up([q(e, 0.42), q(e + 0.39, 0.86), q(e, l), q(e - 0.39, 0.86)], 0.012, PAGE2))      # a quiet star: one sees how fast one runs
    return join(m + [lay(0, W, -Z, Z, -TH, ROYAL2, SH, -1)])


def cutend(near, s):      # the cut end of a page: a row of small gold teeth on blue
    z = 0.0; q = 0.02 * -s; m = [face([(0, 0), (12.6, 0), (12.6, -0.10), (0, -0.10)], z, PAGE, SH, s), face([(12.6, 0), (W, 0), (W, -0.10), (12.6, -0.10)], z, ROYAL, SH, s)]
    if not near: return join(m + [face([(0, -0.10), (W, -0.10), (W, -0.28), (0, -0.28)], z, ROYAL2, SH, s), face([(0, -0.28), (W, -0.28), (W, -TH), (0, -TH)], z, BRASS, SH, s)])
    m += [face([(0, -0.10), (W, -0.10), (W, -0.42), (0, -0.42)], q, ROYAL2, SH, s), face([(0, -0.40), (W, -0.40), (W, -TH), (0, -TH)], z, BRASS, SH, s)]
    return join(m + [face([(x - 0.17, -0.40), (x + 0.17, -0.40), (x + 0.10, -0.18), (x - 0.10, -0.18)], z, BRASS, SH, s) for x in np.arange(0.25, W, 0.5)])


RH = TH - 0.008
def roll(z0, z1, n, col, r=RH):      # the under half of a round bar
    a = np.radians(np.linspace(-180, 0, n + 1)); P = np.array([[(r * np.cos(b), r * np.sin(b), z) for b in a] for z in (z0, z1)]); N = np.array([[(np.cos(b), np.sin(b), 0) for b in a]] * 2); return grid(P, N, col, SH)
def hinge(near): return join([roll(-4 + 2 * i, -2 + 2 * i, 7, (BRASS, BRASS2)[i % 2]) for i in range(4)]) if near else roll(-4, 4, 5, BRASS)
def hingeend(near):
    n = 8 if near else 5; a = np.radians(np.linspace(-180, 0, n + 1)); d = lambda r, z, c: face([(r * np.cos(b), r * np.sin(b)) for b in a], z, c, SH); return join([d(RH, 0, BRASS)] + [d(RH * 0.62, -0.012, ROYAL)] * near)


# ---------- his round stand
def stand(near):
    n = 20 if near else 12; R = 8.0; t = 0.055
    if near:
        m = [wheel(R, n, [(6.8, -0.62, BRASS2, SH), (R, -0.56, BRASS, SH), (R, -0.07, BRASS, SH), (R - 0.07, 0, BRASS, SH), (7.12, 0, BRASS, SH)], t)]; k = 40
        m.append(turned([(7.2, -0.012), (5.72, -0.012), (5.56, -0.012), (2.62, -0.012), (2.48, -0.012), (0, -0.012)], [(ROYAL, SH), (BRASS, SH), (PAGE, MA), (BRASS, SH), (PAGE, MA)], k, 60))
        for i in range(12): b = i % 3 == 0; w, r0, r1 = (0.17, 5.88, 6.66) if b else (0.09, 6.12, 6.66); m.append(lay(-w, w, r0, r1, 0.0, BRASS if b else CREAM, SH).turn(rot('y', 30 * i)))      # the hours: strokes, no figures
        m.append(turned([(0, -2.24), (1.0, -2.20), (2.6, -1.86), (5.4, -1.04), (6.9, -0.6)], [(ROYAL2, SH), (ROYAL2, SH), (ROYAL, SH), (ROYAL, SH)], 20, 60))
        m += [gear(2.7, 0.44, 11, BRASS, ROYAL3, False, SH, 0.16).move(0, -2.36, 0), gear(1.7, 0.34, 9, CREAM, ROYAL, False, SH, 0.18).move(0, -2.72, 0), turned([(0, -3.10), (0.42, -3.02), (0.62, -2.78)], [(hexc(0xFFE6B0), GL)] * 2, 10, 60)]
        for x, zz, r in ((3.0, -5.9, 1.30), (-3.3, -5.7, 1.05), (3.3, 5.7, 1.05), (-3.0, 5.9, 1.30)): m.append(gear(r, 0.36, 9, BRASS, ROYAL, False, SH, 0.18).turn(FLAT).turn(rot('y', np.degrees(np.arctan2(x, zz)))).move(x * 0.985, -0.14 - r, zz * 0.985))      # half inside his body
        return join(m)
    k = 2 * n; m = [wheel(R, 20, [(R, -0.56, BRASS, SH), (R, 0, BRASS, SH), (7.12, 0, BRASS, SH)], t, 2), turned([(7.25, -0.02), (5.64, -0.02), (0, -0.02)], [(ROYAL, SH), (PAGE, MA)], 20, 60)]
    for i in range(12): b = i % 3 == 0; w, r0, r1 = (0.17, 5.88, 6.66) if b else (0.09, 6.12, 6.66); m.append(lay(-w, w, r0, r1, 0.0, BRASS if b else CREAM, SH).turn(rot('y', 30 * i)))
    return join(m + [turned([(0, -2.9), (2.6, -2.2), (7.6, -0.5)], [(BRASS, SH), (ROYAL, SH)], 12, 60)])


# ---------- 2. things of the game
def cushion(near):      # a fat pillow with four tassels; it lies on y 0
    n, k = (9, 7) if near else (5, 5); a, b, h = 0.74, 0.54, 0.30; U = np.sin(np.linspace(-1, 1, n) * np.pi / 2); V_ = np.sin(np.linspace(-1, 1, k) * np.pi / 2)
    if n > 6: U[1], U[-2], V_[1], V_[-2] = -0.86, 0.86, -0.84, 0.84
    u, v = np.meshgrid(U, V_, indexing='ij'); x = a * u * (1 - 0.13 * (1 - v ** 2)); z = b * v * (1 - 0.15 * (1 - u ** 2)); y = h * (np.maximum((1 - u ** 2) * (1 - v ** 2), 0)) ** 0.36; dent = 0.10 * np.exp(-(u ** 2 + v ** 2) / 0.05) * near; m = []
    for s in (1, -1): P = np.stack([x, s * (y - dent), z], -1); q_ = grid(P, None, g(), TI, out=lambda q, s=s: q * 0 + [0, s, 0]); m.append(smooth(q_.keep(np.abs(q_.P[:, :, 1]).max(1) > 1e-6), 75))
    c = np.linspace(-1, 1, 6 if near else 3); E = np.array([(u_, v_) for u_, v_ in [(t, -1) for t in c[:-1]] + [(1, t) for t in c[:-1]] + [(-t, 1) for t in c[:-1]] + [(-1, -t) for t in c[:-1]]]); Q = np.stack([a * E[:, 0] * (1 - 0.13 * (1 - E[:, 1] ** 2)), E[:, 0] * 0, b * E[:, 1] * (1 - 0.15 * (1 - E[:, 0] ** 2))], 1)
    m.append(tube(Q, 0.040, 4 if near else 3, True, BRASS, SH, up=(0, 1, 0)))
    for i in (1, -1):
        for j in (1, -1):
            d = unit((i * 0.72, -0.35, j * 0.70)); p = np.array([i * a, 0, j * b]); T = [(0, -0.03), (0.055, 0.02), (0.035, 0.07), (0.075, 0.17), (0, 0.18)] if near else [(0, -0.03), (0.07, 0.17), (0, 0.17)]; m.append(turned(T, [(BRASS, SH)] * (len(T) - 1), 6 if near else 3, 50).turn(to(d)).move(*p))
    if near: m += [ball(0.075, 7, 3, sy=0.6, lo=0, col=BRASS, mat=SH).scale((1, s, 1)).move(0, s * (h - 0.125), 0) for s in (1, -1)]
    return join(m).move(0, h, 0)


def spring(near):      # hops: scale y, it grows from its foot
    m = [turned([(0.35, 0), (0.35, 0.05), (0.27, 0.12), (0, 0.13)], [(ROYAL, SH)] * 3, 14, 45) if near else turned([(0.35, 0), (0.33, 0.10), (0, 0.13)], [(ROYAL, SH)] * 2, 8, 45), coil(0.215, 0.046, 0.13, 0.76, 3.3 if near else 3, 12 if near else 6, 4 if near else 3, BRASS, SH)]
    return join(m + ([turned([(0.17, 0.735), (0.25, 0.755), (0.25, 0.80), (0.15, 0.87), (0, 0.90)], [(CREAM, SH), (CREAM, SH), (g(), TI), (g(), TI)], 12, 50)] if near else [turned([(0.24, 0.74), (0.24, 0.80), (0, 0.90)], [(CREAM, SH), (g(), TI)], 7, 50)]))


def roller(near):      # a fat wheel, its axle along x, its middle at the origin
    R, h, k = 0.90, 0.35, 9; q = [(0.60, -h + 0.02), (0.80, -h), (R, -h + 0.11), (R, h - 0.11), (0.80, h), (0.60, h - 0.02)] if near else [(0.60, -h + 0.02), (R, -h + 0.04), (R, h - 0.04), (0.60, h - 0.02)]
    m = [wheel(R, k, [(r, y, g(), TI) for r, y in q], 0.12, 4 if near else 2)]
    if near:
        for s in (1, -1):
            o = [turned([(0.63, h - 0.05), (0.22, h - 0.02), (0.20, h + 0.0), (0, h)], [(CREAM, SH), (BRASS, SH), (BRASS, SH)], 14, 40)] + [turned([(0.085, h - 0.04), (0.06, h + 0.0), (0, h + 0.0)], [(ROYAL, SH)] * 2, 6, 60).move(0.42 * np.sin(a), 0, 0.42 * np.cos(a)) for a in np.radians([0, 120, 240])]; o = join(o); m.append(o if s > 0 else o.turn(rot('x', 180)))
    else: m += [turned([(0.62, h - 0.03), (0.2, h)] + [(0, h)], [(CREAM, SH), (BRASS, SH)], 9, 40).turn(rot('x', a)) for a in (0, 180)]
    return join(m).turn(rot('z', 90))


# the cuckoo box (made looking to +z, turned round at the end)
BX = dict(w=1.06, h=1.04, d=0.62, y=0.10, zf=0.31, dw=0.52, dy=0.36, dh=0.40)      # body, door
def boxbody(near):
    b = BX; o = [(-b['w'] / 2, 0), (b['w'] / 2, 0), (b['w'] / 2, 0.74), (0, 1.26), (-b['w'] / 2, 0.74)]; m = [slab(np.array(o) + [0, b['y']], -b['zf'], b['zf'], 0.03 if near else 0, CREAM, SH, True)]
    m.append(rbox(1.22, 0.12, 0.78, 0.04, 1, ROYAL, SH).move(0, 0.06, 0) if near else rbox(1.22, 0.12, 0.78, 0.01, 1, ROYAL, SH).move(0, 0.06, 0))
    for s in (1, -1): L = 0.90; c = np.array([s * 0.325, 1.155 + 0.03]); m.append((rbox(L, 0.09, 0.80, 0.035, 1, ROYAL, SH) if near else rbox(L, 0.09, 0.80, 0.01, 1, ROYAL, SH)).turn(rot('z', -s * 44.5)).move(c[0], c[1] + 0.045, 0))      # the roof
    dy = b['dy']; A = arch(b['dw'] / 2, dy, dy + b['dh'], 9 if near else 5); m.append(face(A, b['zf'] + 0.004, INK, DK, 1))
    if near: X = np.array([(x, y, b['zf'] + 0.005) for x, y in arch(b['dw'] / 2 + 0.035, dy - 0.02, dy + b['dh'], 9)]); m += [tube(X, 0.034, 5, True, BRASS, SH, up=(0, 0, 1)), turned([(0.085, 0), (0.06, 0.035), (0, 0.04)], [(BRASS, SH)] * 2, 8, 50).turn(FLAT).move(0, 1.115, b['zf'])] + [ball(0.05, 7, 4, col=BRASS, mat=SH).move(s * 0.44, y, b['zf']) for s in (1, -1) for y in (0.26,)]
    return join(m).turn(BACK)
def boxdoor(near):      # hinge at x 0, the leaf lies at -x (seen from ahead: it opens to the left)
    b = BX; A = arch(b['dw'] / 2 - 0.012, 0.012, b['dh'], 9 if near else 5) + [b['dw'] / 2, 0]; m = [slab(A, 0.012, 0.055, 0.018 if near else 0, g(), TI, near)]
    if near: m += [slab(arch(b['dw'] / 2 - 0.09, 0.09, b['dh'], 7) + [b['dw'] / 2, 0], 0.052, 0.064, 0, g(0.80), TI, False), ball(0.038, 6, 4, col=BRASS, mat=SH).move(b['dw'] - 0.09, 0.27, 0.075)]
    return join(m).turn(BACK)
def bird(near):      # his small cousin; behind it the coil box-spring
    if not near: return join([ball(0.20, 6, 4, col=BIRD, mat=SH), tube([(0, 0, 0.14), (0, -0.02, 0.32)], [0.075, 0.01], 3, col=HONEY, mat=SH, caps=False), ball(0.045, 4, 2, col=INK, mat=DK).move(0.09, 0.09, 0.15), ball(0.045, 4, 2, col=INK, mat=DK).move(-0.09, 0.09, 0.15)]).turn(BACK)
    grump.Q = 1; c = grump.cuckoo(); w = grump.wing().turn(rot('z', -38)).move(*grump.WING); grump.Q = 0; c = join([c.keep(c.P.mean(1)[:, 2] > -0.52), w]); c.m[c.m == MATS.index('colour')] = MATS.index('shell'); return c.scale(0.40).turn(BACK)
SQ = 0.12
def boxspring(near): return coil(0.085, 0.020, 0, 1.0, 5 if near else 4, 7 if near else 4, 3, BRASS, SH).turn(rot('x', -90)).scale((1, 1, SQ))      # pressed together: 0.12 m; scale z 8.33 = 1 m long


def fence(near):      # golden half wheels between two posts, the same from both sides; it sinks into the floor
    m = []; c = [1.86 + 2.57 * i for i in range(5)]
    for x in c:
        k = 14 if near else 7; a = np.pi * np.arange(k + 1) / k; o = 1.10 * (1 - 0.13 * (np.arange(k + 1) % 2 == 1)) if near else np.full(k + 1, 1.05); i_ = np.full(k + 1, 0.74); y0 = 0.16; h = 0.055; pt = lambda r, z: np.stack([x + r * np.cos(a), y0 + r * np.sin(a), np.full(k + 1, z)], 1)
        for s in (1, -1): m.append(grid(np.array([pt(i_, s * h), pt(o, s * h)]), None, BRASS, SH, out=lambda q, s=s: q * 0 + [0, 0, s]))
        if near: ax = np.array([x, y0, 0]); m += [grid(np.array([pt(o, -h), pt(o, h)]), None, BRASS, SH, out=lambda q: (q - ax) * [1, 1, 0]), grid(np.array([pt(i_, -h), pt(i_, h)]), None, BRASS2, SH, out=lambda q: (ax - q) * [1, 1, 0])]
        for d in (45, 90, 135) if near else (90,): e = np.array([np.cos(np.radians(d)), np.sin(np.radians(d)), 0]); m.append(tube([ax + e * 0.2, ax + e * 0.78] if near else [(x, y0, 0), (x, y0 + 0.78, 0)], 0.045, 4 if near else 3, col=BRASS, mat=SH, caps=False))
        m.append(turned([(0.27, -0.09), (0.27, 0.09), (0, 0.11)], [(ROYAL, SH), (ROYAL, SH)], 10, 40, a0=-90, a1=90).turn(FLAT).move(x, y0, 0) if False else slab([(x + 0.27 * np.cos(t), y0 + 0.27 * np.sin(t)) for t in np.pi * np.arange(6 if near else 4) / (5 if near else 3)], -0.09, 0.09, 0, ROYAL, SH, True))
    m += [rbox(13.2, 0.10, 0.16, 0.03, 1, BRASS, SH).move(7, 0.13, 0)] if near else [tube([(0.5, 0.13, 0), (13.5, 0.13, 0)], 0.09, 4, col=BRASS, mat=SH, caps=False)]
    for x in (0.34, 13.66): m += [turned([(0.27, 0), (0.25, 0.10), (0.15, 0.17), (0.13, 1.0), (0.20, 1.05), (0.20, 1.12), (0.07, 1.14)], [(BRASS, SH), (BRASS, SH), (ROYAL, SH), (BRASS, SH), (BRASS, SH), (BRASS, SH)], 9, 45).move(x, 0, 0), ball(0.145, 9, 6, col=CREAM, mat=SH).move(x, 1.255, 0)] if near else [turned([(0.20, 0), (0.14, 1.1), (0.16, 1.25), (0, 1.4)], [(ROYAL, SH), (CREAM, SH), (CREAM, SH)], 5, 45).move(x, 0, 0)]
    return join(m)


def gongpost(near):      # the post stands behind (+z), its arm reaches over the bell
    m = [turned([(0.36, 0), (0.34, 0.07), (0.16, 0.14), (0.10, 0.2)], [(BRASS, SH)] * 3, 12 if near else 6, 45).move(0, 0, 0.30), tube(smoothpath([(0, 0.16, 0.30), (0, 0.80, 0.34), (0, 1.24, 0.30), (0, 1.43, 0.12), (0, 1.40, -0.06)], 9 if near else 4), np.linspace(0.095, 0.06, 9 if near else 4), 8 if near else 4, col=ROYAL, mat=SH)]
    return join(m + ([turned([(0.12, -0.03), (0.135, 0), (0.12, 0.03)], [(BRASS, SH)] * 2, 10, 50).move(0, 0.52, 0.327), ringof(0.05, 0.018, 8, 4, BRASS, SH).turn(FLAT).move(0, 1.335, -0.06)] if near else []))
def gongbell(near):      # hangs at the origin
    p = [(0.235, -0.36), (0.30, -0.44), (0.30, -0.40), (0.20, -0.22), (0.165, -0.08), (0.10, 0.0), (0, 0.02)] if near else [(0.30, -0.43), (0.18, -0.12), (0, 0.02)]
    m = [turned(p, [(BRASS2, SH), (BRASS, SH), (BRASS, SH), (BRASS, SH), (BRASS, SH), (BRASS, SH)][:len(p) - 1], 16 if near else 7, 60), turned([(0, -0.30), (0.25, -0.38)] if near else [(0, -0.35), (0.28, -0.42)], [(BRASS2, DK)], 16 if near else 7).flip() if False else turned([(0, -0.34), (0.262, -0.385)], [(BRASS2, DK)], 16 if near else 7)]
    return join(m + ([turned([(0.196, -0.215), (0.188, -0.165)], [(ROYAL, SH)], 16, 60).scale((1.02, 1, 1.02))] if near else []))
def gongknob(near): return join([tube([(0, 0.17, 0), (0, 0.05, 0)], 0.022, 5 if near else 3, col=ROYAL2, mat=SH, caps=False), ball(0.11, 12 if near else 6, 8 if near else 4, col=g(), mat='use')])


AX = 1.05
def crank(near):      # the post for the hand wheel of touch.glb: its axle at y 1.05 looks to -z
    c = [(0.34, 0), (0.33, 0.07), (0.17, 0.15), (0.125, 0.30), (0.10, 0.86), (0.10, 0.99)]; n = 12 if near else 6
    m = [turned(c, [(BRASS, SH), (BRASS, SH), (g(), TI), (CREAM, SH), (CREAM, SH)], n, 40).move(0, 0, 0.26) if near else turned([c[0], c[2], c[5]], [(BRASS, SH), (CREAM, SH)], n, 40).move(0, 0, 0.26)]
    H = [(0, -0.20), (0.13, -0.17), (0.17, -0.04), (0.17, 0.06), (0.12, 0.14), (0.055, 0.155), (0.055, 0.24)] if near else [(0, -0.20), (0.17, 0), (0.06, 0.15), (0.055, 0.24)]; m.append(turned(H, [(g(), TI)] * 4 + [(CREAM, SH), (BRASS, SH)] if near else [(g(), TI), (g(), TI), (BRASS, SH)], n, 40).turn(rot('x', -90)).move(0, AX, 0.27))
    return join(m + ([turned([(0.075, 1.17), (0.085, 1.20), (0.07, 1.27), (0, 1.30)], [(BRASS, SH), (g(), 'use'), (g(), 'use')], 9, 60).move(0, 0, 0.27)] if near else []))
def crankstep(near): return turned([(0.46, 0), (0.45, 0.20), (0.41, 0.25), (0, 0.25)], [(ROYAL, SH), (BRASS, SH), (CREAM, SH)], 16 if near else 8, 40)      # to stand on: the wheel is made for hands 0.80 over the feet


def lostwheel(near):      # that hand wheel alone, bigger, its axle along z
    n = 24 if near else 12; a = 2 * np.pi * np.arange(n) / n; Q = np.stack([0.475 * np.sin(a), 0.475 * np.cos(a), 0 * a], 1); r = tube(Q, 0.075, 7 if near else 3, True, g(), TI, up=(0, 0, 1)); q = r.P.mean(1); th = np.degrees(np.arctan2(q[:, 0], q[:, 1])) % 120
    if near: d = (th > 45) & (th < 75); r.C[d] = CREAM; r.m[d] = MATS.index('shell')
    m = [r]
    for i in range(3): e = np.array([np.sin(np.radians(120 * i)), np.cos(np.radians(120 * i)), 0]); m.append(tube([e * 0.1, e * 0.46], [0.055, 0.042], 5 if near else 3, col=BRASS, mat=SH, caps=False))
    for s in (1, -1) if near else (1,): m.append(turned([(0.17, 0), (0.15, 0.075), (0.09, 0.10), (0.07, 0.125), (0, 0.13)], [(g(), TI), (g(), TI), (CREAM, SH), (CREAM, SH)], 12, 50).turn(rot('x', 90 * s)))
    return join(m if near else m[:-1] + [turned([(0, -0.10), (0.17, 0), (0, 0.10)], [(g(), TI)] * 2, 6, 50).turn(FLAT)])


# ---------- 3. far behind him: never nearer than 30 m, one form each, they look to -z
def peg(w, h, d, col): m = grid(np.array([[(x, y, z) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))] for z in (-d, d)]), None, col, SH, True, out=lambda q: q * [1, 1, 0]); return join([m, face([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -d, col, SH)])
def skyring(R=20.0):
    n = 72; a = 2 * np.pi * np.arange(n) / n; m = [tube(np.stack([R * np.sin(a), R * np.cos(a), 0 * a], 1), 0.36, 3, True, BRASS, SH, up=(0, 0, -1), phase=0.0, flat=0.8)]
    for i in range(12): b = i % 3 == 0; m.append(peg(0.80 if b else 0.46, 2.4 if b else 1.5, 0.45, CREAM if b else BRASS).move(0, R - 0.2, 0).turn(rot('z', 30 * i)))
    return join(m)
def lash(x, y, w, r, z, n=6, d=1): t = np.linspace(-1, 1, n); return tube(np.stack([x + w * t, y - d * w * 0.55 * (1 - t ** 2), np.full(n, z) - 0.10 * (1 - t ** 2)], 1), [r * 0.5] + [r] * (n - 2) + [r * 0.5], 4, col=INK, mat=DK)
def skysun():
    m = [ball(2.12, 18, 8, sz=0.55, col=hexc(0xFFC83D), mat=GL)]
    for i in range(12): L = 3.0 if i % 2 == 0 else 2.7; m.append(tris([[(-0.42, 2.0, 0), (0, L, 0), (0.42, 2.0, 0)], [(0.42, 2.0, 0), (0, L, 0), (0, 2.0, 0.3)], [(-0.42, 2.0, 0), (0, 2.0, 0.3), (0, L, 0)]], None, hexc(0xFFA11E), GL).flip().turn(rot('z', 30 * i)))
    for s in (1, -1): m += [lash(s * 0.78, 0.22, 0.40, 0.085, -1.03), ball(0.30, 8, 3, sz=0.4, sy=0.75, col=hexc(0xFF8A5C), mat=GL).move(s * 1.22, -0.42, -0.90)]
    return join(m + [lash(0, -0.42, 0.34, 0.075, -1.06)])
def skymoon():      # a thin sleeping moon with a night cap
    n = 17; a = np.radians(np.linspace(-128, 128, n)); t = np.linspace(-1, 1, n); r = 0.88 * np.maximum(1 - np.abs(t) ** 2.2, 0) ** 0.75 + 0.03; Q = np.stack([0.42 + 1.42 * np.cos(np.pi - a), 1.42 * np.sin(np.pi - a), 0 * a], 1); C = hexc(0xF8DC92); m = [tube(Q, r, 7, False, C, GL, up=(0, 0, 1), flat=0.62)]
    m += [lash(-0.86, 0.16, 0.30, 0.08, -0.51), ball(0.21, 8, 3, sz=0.4, sy=0.75, col=PINKC, mat=GL).move(-0.62, -0.46, -0.52), lash(-0.18, -0.52, 0.15, 0.06, -0.36, 5)]
    K = smoothpath([(-0.30, 1.05, 0), (-0.62, 1.62, 0), (-0.62, 2.20, 0), (0.0, 2.52, 0), (0.75, 2.40, 0), (1.28, 1.92, 0)], 8); m.append(tube(K, [0.90, 0.86, 0.68, 0.50, 0.36, 0.24, 0.14, 0.06], 9, col=ROYAL3, mat=SH, up=(0, 0, 1), flat=0.72, caps=False)); d = unit(K[1] - K[0])
    m += [ringof(0.90, 0.15, 14, 4, CREAM, SH).scale((1, 1, 0.76)).turn(to(d)).move(*(K[0] + d * 0.16)), ball(0.26, 8, 5, col=BRASS, mat=GL).move(1.34, 1.74, 0)]
    return join(m).scale(0.90)
def skywheel(R, k, col):      # a flat wheel, only its front and its rim
    n = k * 2; a = 2 * np.pi * np.arange(n) / n; o = R * (1 - 0.13 * (np.arange(n) % 2)); p = lambda r, z: np.stack([r * np.sin(a), r * np.cos(a), np.full(n, float(z))], 1); d = R * 0.055; ax = lambda q: q * [1, 1, 0]
    m = [grid(np.array([p(np.full(n, R * 0.70), -d), p(o, -d)]), None, col, SH, True, out=lambda q: q * 0 + [0, 0, -1]), grid(np.array([p(o, -d), p(o, d)]), None, col * 0.8, SH, True, out=ax)]
    for i in range(3): w = R * 0.07; m.append(face([(-w, -R * 0.72), (w, -R * 0.72), (w, R * 0.72), (-w, R * 0.72)], -d * (0.9 - 0.2 * i), col, SH).turn(rot('z', 60 * i)))
    return join(m + [face([(R * 0.2 * np.sin(b), R * 0.2 * np.cos(b)) for b in np.radians(np.arange(0, 360, 45))], -d * 1.1, ROYAL3, SH)])
def hourglass():      # 9 m, painted glass, the sand still lies above
    n = 12; PG, PG2, SN = hexc(0xCFEFFF), hexc(0x9AD2F6), hexc(0xFFC86A); m = [turned([(1.9, 0.8), (2.15, 1.5), (1.95, 2.5), (1.0, 3.7), (0.26, 4.5), (1.0, 5.3), (1.95, 6.5), (2.15, 7.5), (1.9, 8.2)], [(SN, SH), (PG2, SH), (PG, SH), (PG, SH), (SN, SH), (SN, SH), (PG2, SH), (PG, SH)], n, 60)]
    for y0 in (0, 8.2): m.append(turned([(0, y0), (2.7, y0), (2.7, y0 + 0.8), (0, y0 + 0.8)], [(BRASS2, SH), (ROYAL, SH), (BRASS, SH)], n, 40))
    return join(m + [tube([(2.38 * np.sin(b), 0.7, 2.38 * np.cos(b)), (2.38 * np.sin(b), 8.3, 2.38 * np.cos(b))], 0.16, 4, col=BRASS, mat=SH, caps=False) for b in np.radians([45, 135, 225, 315])])
def pendulum():      # hangs at the origin, 14 m down
    d = turned([(1.62, 0), (1.62, 0.22), (1.20, 0.34), (1.12, 0.30), (0.45, 0.30), (0, 0.42)], [(BRASS, SH), (BRASS, SH), (ROYAL, SH), (ROYAL, SH), (BRASS, SH)], 16, 40).turn(rot('x', -90)).move(0, -12.38, 0.1); b = turned([(0, 0), (1.62, 0)], [(BRASS2, SH)], 16).turn(rot('x', -90)).move(0, -12.38, 0.1)
    return join([tube([(0, 0, 0.2), (0, -11, 0.2)], [0.10, 0.16], 4, col=BRASS, mat=SH, caps=False), d, b, turned([(0, -0.3), (0.42, 0), (0, 0.3)], [(ROYAL, SH), (BRASS, SH)], 8, 40).move(0, 0, 0.2)])


# ---------- the list
def lister():      # N = the nodes of the file, J = the table; add() puts a piece into both
    N, J = [], {}
    def add(name, make, far=True, kids=(), moves=(), spots=None, note=None):
        J[name] = {}
        for q in (True, False)[:1 + bool(far)]:
            t = name + ('' if q else '-far'); N.append(dict(name=t, mesh=None if make is None else make(q) if far else make()))
            for kn, at, mk, par in kids:
                if mk is None: continue
                N.append(dict(name=t + '-' + kn, parent=t + ('-' + par if par else ''), at=at, mesh=mk(q) if far else mk()))
        if kids: J[name]['kids'] = {name + '-' + k[0]: list(k[1]) for k in kids}
        if moves: J[name]['moves'] = [list(m) for m in moves]
        if spots: J[name]['spots'] = spots
    return N, J, add
def build():
    N, J, add = lister()
    add('panel', panel, False)
    for i, s in ((1, -1), (2, 1)): add('panel-end-%d' % i, lambda q, s=s: cutend(q, s))
    add('hinge', hinge); add('hinge-end', hingeend); add('stand', stand)
    add('cushion', cushion); add('spring', spring, moves=[('spring', 'scale', 'y', 1, 0.45)]); add('roller', None, kids=[('wheel', (0, 0.9, 0), roller, None)], moves=[('roller-wheel', 'rotation', 'x', 0, 6.283)])
    b = BX; add('box', boxbody, kids=[('door', (b['dw'] / 2, b['dy'], -b['zf']), boxdoor, None), ('bird', (0, 0.66, 0.02), bird, None), ('spring', (0, 0.66, 0.27), boxspring, None)], moves=[('box-door', 'rotation', 'y', 0, -2.1), ('box-bird', 'position', 'z', 0.02, -0.8), ('box-spring', 'scale', 'z', 1.0, round(1 / SQ, 2))], spots={'over': [0, 1.95, 0], 'in front of': [0, 0, -1.1], 'behind': [0, 0, 1.0], 'next to': [1.2, 0, 0]})
    add('fence', fence, moves=[('fence', 'position', 'y', 0, -1.45)])
    add('gong', gongpost, kids=[('bell', (0, 1.32, -0.06), gongbell, None), ('knob', (0, -0.54, 0), gongknob, 'bell')], moves=[('gong-bell', 'rotation', 'x', -0.4, 0.4)], spots={'in front of': [0, 0, -0.75]})
    add('crank', crank, kids=[('step', (0, 0, -0.54), crankstep, None)], spots={'axle': [0, AX, 0], 'feet': [0, 0.25, -0.54]}); add('lost-wheel', lostwheel, moves=[('lost-wheel', 'rotation', 'z', 0, 6.283)])
    add('sky-ring', skyring, False, moves=[('sky-ring', 'rotation', 'z', 0, 6.283)], spots={'on it, above': [0, 20, 0]}); add('sky-sun', skysun, False); add('sky-moon', skymoon, False); add('sky-wheel-1', lambda: skywheel(5.0, 13, BRASS), False); add('sky-wheel-2', lambda: skywheel(9.0, 13, ROYAL3), False)
    add('hourglass', hourglass, False); add('pendulum', pendulum, False, moves=[('pendulum', 'rotation', 'z', -0.35, 0.35)])
    return N, table(N, J)
def table(N, J):
    at = {o['name']: o for o in N}
    def place(o): p = np.zeros(3) if o.get('at') is None else np.array(o['at'], float); return p + (place(at[o['parent']]) if o.get('parent') else 0)
    T = {}
    for name in list(J):
        for t in (name, name + '-far'):
            if t not in at: continue
            L = [o for o in N if (o['name'] == t or o['name'].startswith(t + '-')) and o.get('mesh') is not None and (t.endswith('-far') or '-far' not in o['name']) and (o['name'] == t or o.get('parent'))]; P = np.concatenate([o['mesh'].P.reshape(-1, 3) + place(o) for o in L]); mm = np.concatenate([o['mesh'].m for o in L])
            T[t] = dict(tris=sum(len(o['mesh']) for o in L), min=[round(float(v), 3) for v in P.min(0)], max=[round(float(v), 3) for v in P.max(0)], tint=['color'] if (mm == MATS.index(TI)).any() else [], **(J[name] if t == name else {}))
    return T
def save(out, file, N, T):
    write_glb(out + '/%s.glb' % file, N)
    with open(out + '/%s.json' % file, 'w', newline='\n') as h: h.write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(k), json.dumps(v)) for k, v in T.items()) + '\n}\n')
    for k, v in T.items(): print('%-16s %5d  %s .. %s %s' % (k, v['tris'], v['min'], v['max'], v['tint']))


if __name__ == '__main__':
    save(sys.argv[1], 'clockset', *build())
