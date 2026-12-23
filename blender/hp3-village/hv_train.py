"""The red mountain train: a rack railway with a wedge nose, engine and wagons (no marks, no text).
Its frame: y ahead, x to the right, z up from the rails."""
import math

from mathutils import Matrix, Vector

import hv_lib as H
import toy_lib as T
from ex_lib import beam, clamp, lerp, rod
from toy_lib import Geo, lathe, rbox

V3 = Vector
HALF = [(1.04, .50), (1.28, .58), (1.37, .80), (1.39, 1.30), (1.39, 1.90), (1.37, 2.46), (1.31, 2.82), (1.16, 3.07), (.92, 3.20), (.50, 3.28), (.0, 3.31)]
RING = [(-x, z) for x, z in HALF] + [(x, z) for x, z in reversed(HALF[:-1])]      # left foot .. roof .. right foot
CUM = [0.0]
for a, b in zip(RING, RING[1:]):
    CUM.append(CUM[-1] + math.dist(a, b))
TOT = CUM[-1]


def prof(u):
    """u -1 .. 1 round the body, 0 = the middle of the roof"""
    s = (u + 1) / 2 * TOT
    i = max(0, min(len(RING) - 2, next((j - 1 for j, c in enumerate(CUM) if c > s), len(RING) - 2)))
    t = (s - CUM[i]) / (CUM[i + 1] - CUM[i])
    return lerp(RING[i][0], RING[i + 1][0], t), lerp(RING[i][1], RING[i + 1][1], t)


def u_at(z, side):
    """the place on the wall at the height z"""
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(HALF, HALF[1:])):
        if z0 <= z <= z1:
            s = CUM[i] + (z - z0) / (z1 - z0) * (CUM[i + 1] - CUM[i])
            return side * (1 - 2 * s / TOT)
    return side


class Car:
    def __init__(s, L, nose=0.0):
        s.L, s.nose = L, nose

    def S(s, u, y):
        x, z = prof(u)
        t = clamp((y - (s.L - s.nose)) / s.nose) if s.nose else 0
        if t > 0:
            x *= 1 - .30 * t ** 2.2
            top = 3.31 - 1.46 * clamp((t - .10) / .62) - .10 * clamp(t / .10) if t < .72 else 1.75 - .50 * ((t - .72) / .28) ** 2      # a wedge: windscreen, short bonnet, steep front
            z = z if z < .95 else .95 + (z - .95) * (top - .95) / (3.31 - .95)
        e = clamp(1 - min(y, 1e9 if s.nose else s.L - y) / .16)          # rounded ends
        k = 1 - .05 * e * e
        return V3((x * k, y, .9 + (z - .9) * k))

    def N(s, u, y):
        e = 1e-3
        a = s.S(min(1, u + e), y) - s.S(max(-1, u - e), y)
        b = s.S(u, min(s.L - 1e-4, y + e)) - s.S(u, max(1e-4, y - e))
        n = a.cross(b)
        return n.normalized() if n.length > 1e-12 else V3((0, 0, 1))

    ys = ()

    def patch(s, u0, u1, y0, y1, nu, ny, off=.0):
        """a piece of the skin, a little outside; it breaks where the body breaks, so nothing pokes through"""
        g = Geo()
        u0, u1 = min(u0, u1), max(u0, u1)
        us = [u0] + [2 * q / TOT - 1 for q in CUM if u0 + .004 < 2 * q / TOT - 1 < u1 - .004] + [u1]
        Y = [y0] + [y for y in s.ys if y0 + .02 < y < y1 - .02] + [y1]
        ids = [[g.v(s.S(u, y) + s.N(u, y) * off, s.N(u, y)) for u in us] for y in Y]
        nu = len(us) - 1
        for A, B in zip(ids, ids[1:]):
            for i in range(nu):
                g.quad(A[i], A[i + 1], B[i + 1], B[i])
        return g


def body(c, ys):
    g = Geo()
    c.ys = ys
    us = [2 * q / TOT - 1 for q in CUM]
    ids = [[g.v(c.S(u, y), c.N(u, min(max(y, .02), c.L - .02))) for u in us] for y in ys]
    for A, B in zip(ids, ids[1:]):
        for i in range(len(us) - 1):
            g.quad(A[i], A[i + 1], B[i + 1], B[i])

    def fn(p, n, _, d):
        if p.z < .84:
            return "darkm", clamp(.4 + .4 * n.z), d
        return "red", clamp(.44 + .42 * n.z), d
    for y, s in ((ys[0], -1), (ys[-1], 1)):
        ring = [g.v(c.S(u, y), (0, s, 0)) for u in us]
        g.fan(g.v((0, y + s * .02, 1.5 if s < 0 or not c.nose else 1.0), (0, s, 0)), ring, closed=True)
    return g.look("red", ao=.4, fn=fn)


def under(L, axles):
    g = Geo()
    g.add(rbox(1.9, L - .5, .5, .06, 1, z0=.0).look("darkm", ao=.4, h=.35).move((0, L / 2, .32)))
    for y in axles:
        for s in (-1, 1):
            w = lathe([(0, -.05), (.40, -.05), (.43, .0), (.36, .03), (.34, .07), (.12, .07), (.10, .10), (0, .10)], 18).move((0, 0, 0), (0, 90 * s, 0)).move((s * .78, y, .43))
            g.add(w.look("track", ao=.2, h=.6))
        g.add(rod((-.8, y, .43), (.8, y, .43), .07, 6, "darkm"))
    for s in (-1, 1):
        for y in {round(sum(axles[i:i + 2]) / 2, 2) for i in range(0, len(axles), 2)}:
            g.add(rbox(.14, 2.1, .34, .05, 1).look("darkm", ao=.3, h=.5).move((s * 1.0, y, .34)))
    return g


def windows(c, kit, M, name, ys, w, z0, z1, side=(-1, 1), lights=True):
    fr = Geo()
    for sd in side:
        a, b = u_at(z0, sd), u_at(z1, sd)
        e = (u_at(z0 - .07, sd), u_at(z1 + .07, sd))
        for i, y in enumerate(ys):
            fr.add(c.patch(*e, y - w / 2 - .07, y + w / 2 + .07, 3, 1, .012).look("darkm", ao=0, h=.5))
            gl = c.patch(a, b, y - w / 2, y + w / 2, 3, 2, .028)
            gl.C = [T.unlab(T.mix(T.oklab(T.s2l(T.hexrgb("#FFA54A"))), T.oklab(T.s2l(T.hexrgb("#FFF0C4"))), clamp((v.z - z0) / (z1 - z0) * 1.0 + .15))) for v in gl.V]
            kit.glow(gl, name + "_win", M=M)
        if lights:
            for q in range(2):
                y = lerp(ys[0], ys[-1], .22 + .56 * q)
                kit.light(V3((sd * 1.9, y, 2.0)), power=3.2, n=V3((sd, 0, -.55)).normalized(), R=8, M=M, col=(1, .66, .32))
    kit.geo(fr, name, M=M, spec=.4)


def wagon(kit, M, L=7.2, name="wagon"):
    c = Car(L)
    g = body(c, [0, .05, .16, L / 3, 2 * L / 3, L - .16, L - .05, L])
    for sd in (-1, 1):
        g.add(c.patch(u_at(1.22, sd), u_at(1.38, sd), .12, L - .12, 1, 2, .012).look("creamt", ao=0, h=.55))
        for y in (.62, L - .62):                                   # doors: a dark joint round them, a lit pane
            for a, b in ((y - .47, y - .43), (y + .43, y + .47)):
                g.add(c.patch(u_at(.9, sd), u_at(2.62, sd), a, b, 4, 1, .010).look("redd", ao=0, h=.1))
    g.add(roof(L))
    g.add(under(L, (1.2, 2.3, L - 2.3, L - 1.2)))
    g.add(rbox(1.9, .62, 2.2, .1, 1).look("darkm", ao=.4, h=.3).move((0, -.30, .85)))        # the bellows to the next one
    kit.geo(g, name, M=M, spec=.35)
    windows(c, kit, M, name, [1.55 + (L - 3.1) * i / 3 for i in range(4)], (L - 3.1) / 3 - .22, 1.62, 2.42)
    windows(c, kit, M, name, [.62, L - .62], .50, 1.62, 2.42, lights=False)


def roof(L, y1=None):
    g = Geo()
    y1 = y1 or L
    g.add(rbox(.92, y1 - .7, .07, .03, 1, skip="b").look("roofm", ao=.2, h=.6).move((0, y1 / 2, 3.30)))
    for y in [1.1 + (y1 - 2.2) * i / 2 for i in range(3)]:
        g.add(rbox(.70, .95, .24, .07, 1, taper=.85, skip="b").look("roofm", ao=.3, h=.7).move((0, y, 3.35)))
    return g


def engine(kit, M, L=7.4, name="engine", beamlen=16):
    c = Car(L, nose=2.7)
    n0 = L - 2.7
    g = body(c, [0, .05, .16, 2.4, n0 - .02, n0 + .27, n0 + .70, n0 + 1.2, n0 + 1.70, n0 + 1.94, n0 + 2.1, n0 + 2.4, n0 + 2.6, L])
    for sd in (-1, 1):
        g.add(c.patch(u_at(1.22, sd), u_at(1.38, sd), .12, L - .5, 1, 12, .014).look("creamt", ao=0, h=.55))
        for i in range(4):                                          # louvres of the machine room
            g.add(c.patch(u_at(1.60, sd), u_at(2.40, sd), .45 + i * .20, .56 + i * .20, 3, 1, .014).look("darkm", ao=0, h=.35))
        pass
    windows(c, kit, M, name, [n0 - .42], .78, 1.66, 2.44, lights=False)
    windows(c, kit, M, name, [1.85, 2.72, 3.59], .66, 1.66, 2.44, lights=True)
    # the windscreen: dark glass over the whole nose, a thin cream frame
    us = u_at(2.42, 1)
    fr = c.patch(-us, us, n0 + .36, n0 + 1.84, 12, 5, .012).look("darkm", ao=0, h=.04)
    g.add(fr)
    g.add(c.patch(-.012, .012, n0 + .36, n0 + 1.84, 1, 5, .035).look("red", ao=0, h=.4))        # the post in the middle of the glass
    for s in (-1, 1):                                              # a cold gleam of the sky on it
        g.add(c.patch(s * us * .28, s * us * .40, n0 + .50, n0 + 1.70, 1, 5, .02).look("slate", ao=0, h=.4))
    g.add(roof(L, n0 - .1))
    g.add(under(L, (1.2, 2.3, L - 3.2, L - 2.1)))
    # snow plough: a steel wedge under the nose
    p = Geo()
    a, b, t1, t2 = V3((-1.35, L - .9, .10)), V3((0, L + .75, .06)), V3((-1.10, L - .75, .95)), V3((0, L + .22, 1.0))
    for s in (1, -1):
        f = lambda v: V3((v.x * s, v.y, v.z))
        n = (V3((-.75, .62, .25)))
        n = V3((n.x * s, n.y, n.z)).normalized()
        p.quad(*(p.v(f(q), n) for q in (a, b, t2, t1)))
        p.quad(*(p.v(f(q) + V3((0, -.25, 0)), -n) for q in (a, b, t2, t1)))
    g.add(p.look("track", ao=.2, fn=lambda q, m, _, d: ("track", clamp(.35 + .5 * q.z), d)))
    kit.geo(g, name, M=M, spec=.45)
    # lamps
    for x, z, r in ((-.70, 1.18, .15), (.70, 1.18, .15), (0, 1.52, .11)):
        y = L - .42 if z < 1.5 else L - 1.45
        u = min((abs(c.S(q / 60, yy).x - x) + abs(c.S(q / 60, yy).z - z), q / 60, yy) for q in range(-60, 61) for yy in [L - .75 + .025 * k for k in range(1, 30)])
        q, n = c.S(u[1], u[2]), c.N(u[1], u[2])
        n = (n + V3((0, 1.4, 0))).normalized()
        R = n.to_track_quat('Z', 'Y').to_matrix()
        d = lathe([(r * 1.35, -.06), (r * 1.35, .05), (r * 1.05, .07)], 14).look("track", ao=0, h=.7)
        for g_, col in ((d, 0),):
            for i, v in enumerate(g_.V):
                g_.V[i], g_.N[i] = R @ v + q, R @ g_.N[i]
            kit.geo(g_, name, M=M, spec=.5)
        k = Geo()
        k.fan(k.v(R @ V3((0, 0, .09)) + q, n), [k.v(R @ V3((r * math.cos(math.tau * i / 14), r * math.sin(math.tau * i / 14), .06)) + q, n) for i in range(14)])
        k.C = [T.s2l(T.hexrgb("#FFFFF0"))] + [T.s2l(T.hexrgb("#FFF0B8"))] * 14
        kit.glow(k, name + "_lamp", M=M, gain=1.3)
        w = M @ (q + n * .15)
        kit.sprites.append(dict(k="glow", p=tuple(w), r=1.3 if r > .13 else .8, c=(1, .84, .55), a=.8))
        if r > .13:
            e = M @ (q + V3((x * .8, beamlen, -.6)))
            kit.sprites.append(dict(k="beam", p=tuple(w), q=tuple(e), r=.12, r1=2.4, c=(1, .80, .50), a=.42))
    kit.light(V3((0, L + .6, 1.2)), col=(1, .80, .50), power=9, n=(0, 1, -.12), R=24, M=M)


def track(kit, A, B, z=.0, snowy=True):
    """rails, sleepers and the toothed rack between them, half under snow, from A to B"""
    A, B = V3(A), V3(B)
    d = (B - A)
    L = d.length
    d.normalize()
    s = V3((d.y, -d.x, 0))
    g = Geo()
    for i in range(int(L / .62)):
        p = A + d * (.3 + i * .62)
        g.add(beam(p - s * 1.05 + V3((0, 0, -.16)), p + s * 1.05 + V3((0, 0, -.16)), .24, .14, "log2", q=0, tone=.1 * (-1) ** i))
    for o, w, h, r in ((-.60, .07, .14, "track"), (.60, .07, .14, "track"), (0, .10, .12, "track")):
        g.add(beam(A + s * o + V3((0, 0, -.05)), B + s * o + V3((0, 0, -.05)), w, h, r, q=0, tone=.25))
    for i in range(int(L / .22)):                                    # the teeth of the rack
        p = A + d * (.1 + i * .22)
        g.add(rbox(.09, .09, .07, .015, 1, skip="b").look("track", ao=0, h=.8).move(p + V3((0, 0, .0))))
    kit.geo(g, "track", spec=.5)
