"""ULTRA: the two rings of light with their masts, and the gate over the start of the in-run. Same places and sizes as in kit.py / kit_big.py."""
from ku_lib import *

RI = 5.0
polar = lambda t, r, y=0.0: V3((r * math.cos(t), y, r * math.sin(t)))


def hoop(P, n, ramp=None, a=.42, up=.36, out=None, t0=0.0, t1=tau):
    """a profile of (radius, y) turned round the ring's axis"""
    rows = [[polar(t0 + (t1 - t0) * k / n, r, y) for r, y in P] for k in range(n + 1)]
    q = skin(rows, out=out or (lambda p: (p[0], 0, p[2])))
    full = abs(t1 - t0 - tau) < 1e-6
    if full:                                                       # its first and last row are the same place: the same normals
        m = len(P)
        for i in range(m):
            q.N[i] = q.N[n * m + i] = (q.N[i] + q.N[n * m + i]).normalized()
    return tone(q, ramp, a, up, ao=.5) if ramp else q


def snowpath(P, w, t, side, seed=0, prof=5, under=True):
    """snow along a bent line of points, thin at its ends"""
    r = random.Random(700 + seed)
    n = len(P) - 1
    PR = {7: [(-.50, -.10), (-.56, .30), (-.36, .84), (0, 1), (.36, .84), (.56, .30), (.50, -.10)], 5: [(-.52, -.10), (-.42, .70), (0, 1), (.42, .70), (.52, -.10)]}[prof]
    rows = []
    for i, p in enumerate(P):
        k = math.sin(pi / 2 * clamp(3.2 * min(i, n - i) / n)) ** .6 if 0 < i < n else 0
        f = r.uniform(.72, 1.2)
        rows.append([V3(p) + V3(side) * x * w * (.5 + .5 * k) + U3 * (z * t * f * k if k else -.02) for x, z in PR] if k else [V3(p) + V3(side) * w * .5 * (-.5 + j / (len(PR) - 1)) - U3 * .02 for j in range(len(PR))])
    q = skin(rows, out=lambda p: (0, 0, 1))
    if under:
        q.add(skin([[a[0], a[-1]] for a in rows], out=lambda p: (0, 0, -1)))
    return q.look('white', ao=0, fn=lambda p, m, _, d: ('white', clamp(.50 + .46 * m.z), 0))


def ring_u():
    n = 56
    g, lp = Geo(), Geo()
    q = hoop([(RI + .30, -.17), (RI + .10, -.16), (RI, -.06), (RI, .06), (RI + .10, .16), (RI + .30, .17)], n, out=lambda p: (-p[0], 0, -p[2]))
    A, C = L('#FFFFFF'), L('#9CCBFF')
    lights(lp, q, lambda p, m: A if V3((p.x, 0, p.z)).length < RI + .08 else C)
    g.add(hoop([(RI + .26, -.165), (RI + .26, -.235), (RI + .40, -.25), (RI + .46, -.14), (RI + .46, .14), (RI + .40, .25), (RI + .26, .235), (RI + .26, .165)], n, 'iron2', .40, .34, out=lambda p: V3(p) - V3((p[0], 0, p[2])).normalized() * (RI + .36)))
    RO, y = RI + 1.0, .30
    for s in (-1, 1):                                              # the truss round it: two hoops, joined to the light's back and to each other
        g.add(bar([polar(tau * k / n, RO, s * y) for k in range(n)] + [polar(0, RO, s * y)], .062, 5, 'steel', .46, .38, dome=False, ao=0))
        for k in range(28):
            a, b = tau * (k + .0) / 28, tau * (k + .5) / 28
            g.add(rod(polar(a if k % 2 else b, RO, s * y), polar(b if k % 2 else a, RI + .43, s * .17), .034, 4, 'steel', ao=0))
    for k in range(28):
        g.add(rod(polar(tau * k / 28, RO, -y), polar(tau * (k + 1) / 28, RO, y), .030, 4, 'steel', ao=0))
    for k in range(8):                                             # where its eight parts are bolted together
        t = tau * (k + .5) / 8
        b = rbox(.70, .74, .13, .03, seg=1).move((0, 0, -.065))
        u, w = polar(t, 1), polar(t + pi / 2, 1)
        c = polar(t, RI + .76)
        b.V = [c + u * p.x + V3((0, 1, 0)) * p.y + w * p.z for p in b.V]
        b.N = [(u * m.x + V3((0, 1, 0)) * m.y + w * m.z).normalized() for m in b.N]
        if (u.cross(V3((0, 1, 0)))).dot(w) < 0:
            b.F = [f[::-1] for f in b.F]
        g.add(tone(b, 'zinc', .40, .34, ao=0))
    A_ = lambda d: math.radians(90 + d)
    g.add(snowpath([polar(A_(d), RO + .05) for d in range(-34, 35, 4)], .80, .17, (0, 1, 0), 1, 7))
    r = random.Random(3)
    for i in range(9):
        d = -28 + 56 * (i + r.uniform(.1, .9)) / 9
        g.add(icicle(polar(A_(d), RO - .03, (-1) ** i * .33), r.uniform(.16, .42), r.uniform(.020, .032)))
    return g, lp


def legs_u():
    g = Geo()
    for sd in (-1, 1):
        C = [(6.55, 0, 1.60), (7.45, -.38, .85), (7.45, .38, .85)]
        P = lambda i, z: V3((sd * C[i % 3][0], C[i % 3][1], z))
        for i in range(3):
            g.add(bar([P(i, -24), P(i, C[i][2])], .078, 8, 'steel', .46, .36, ao=0))
            for z in (-18, -12, -6):
                g.add(collar(P(i, z), U3, .12, .20, 6, 'zinc', .44, 0, .078))
            g.add(disc(P(i, C[i][2] - .02), U3, .13, .12, 7, 'white', .6, .4, .5, ao=0, under=True))
        n = 15
        for i in range(3):
            for k in range(n):
                a, b = (i, i + 1) if k % 2 else (i + 1, i)
                g.add(rod(P(a, -24 + 24.5 * k / n), P(b, -24 + 24.5 * (k + 1) / n), .036, 4, 'steel', ao=0))
        for y in (-.30, .30):                                      # the fork that holds the ring, with its pin
            g.add(box(.78, .07, .30, (sd * 6.28, y, -.15), .02, 1, 'zinc', .42, .34, ao=0))
        g.add(bar([(sd * 6.0, -.40, 0), (sd * 6.0, .40, 0)], .085, 8, 'iron2', .46, .3, ao=0))
        g.add(rod((sd * 6.60, -.36, 0), (sd * 6.60, .36, 0), .07, 6, 'iron2', ao=0))
    return g


# ================================================================ the gate
def gate_u(at, y, GS, ground):
    """at(s, d, height) -> Blender, as kit_big.py's frame_at; ground(s, d) = the snow there"""
    g, lp = Geo(), Geo()
    top = 13.0
    r = random.Random(12)
    for sd in (-1, 1):
        F = [(-1.1, 5.7), (-1.1, 8.3), (1.1, 8.3), (1.1, 5.7)]
        B = [at(GS + a, sd * d, y - 2.2) for a, d in F]
        E = [at(GS + a, sd * d, y + top) for a, d in ((-.7, 5.5), (-.7, 7.1), (.7, 7.1), (.7, 5.5))]
        P = lambda i, t: B[i % 4].lerp(E[i % 4], t)
        for i in range(4):
            g.add(bar([P(i, 0), P(i, 1)], .15, 9, 'iron2', .40, .34, dome=False, ao=.5))
            for t in (.40, .70):                                   # bolted joints
                g.add(collar(P(i, t), P(i, 1) - P(i, 0), .215, .26, 8, 'zinc', .42, .4, .15))
            a, d = F[i]                                            # snow blown up against its feet, on the side away from him
            a, d = a * 1.0, d + (.55 if i in (0, 3) else .1)
            z = ground(GS + a, sd * d)
            c = at(GS + a, sd * d, z)
            k = r.uniform(.44, .54)
            m = lathe([(k * 1.25, -.14), (k * .92, .08), (k * .55, .22), (.10, .30)], 10).move(c)
            g.add(m.look('white', ao=0, fn=lambda p, n, _, q: ('white', clamp(.46 + .5 * n.z), 0)))
        n = 6
        for i in range(4):
            for k in range(n):
                a, b = .12 + .88 * k / n, .12 + .88 * (k + 1) / n
                g.add(rod(P(i, a), P(i + 1, b), .055, 5, 'steel', ao=0)), g.add(rod(P(i + 1, a), P(i, b), .055, 5, 'steel', ao=0))
                g.add(rod(P(i, b), P(i + 1, b), .070, 5, 'iron2', ao=0))
        c = (E[0] + E[2]) / 2                                      # the platform with its rail
        X_, Y_ = (E[1] - E[0]) / 2, (E[3] - E[0]) / 2
        K = [c + X_ * u * 1.25 + Y_ * v * 1.25 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        q = Geo()
        up = [q.v(p + U3 * .07, U3) for p in K]
        dn = [q.v(p - U3 * .07, -U3) for p in K]
        flip = (K[1] - K[0]).cross(K[2] - K[1]).z < 0
        q.poly(up[::-1] if flip else up), q.poly(dn if flip else dn[::-1])
        for i in range(4):
            a, b = K[i], K[(i + 1) % 4]
            m = ((a + b) / 2 - c).normalized()
            f = [q.v(p, m) for p in (a - U3 * .07, b - U3 * .07, b + U3 * .07, a + U3 * .07)]
            q.quad(*(f if (b - a).cross(U3).dot(m) > 0 else f[::-1]))
        g.add(tone(q, 'zinc', .36, .30, ao=0))
        for i in range(4):
            a, b = K[i].lerp(c, .05), K[(i + 1) % 4].lerp(c, .05)
            g.add(rod(a, a + U3 * .62, .030, 5, 'zinc', ao=0))
            for z in (.34, .62):
                g.add(rod(a + U3 * z, b + U3 * z, .026, 5, 'zinc', ao=0))
        o = c + U3 * -.03                                          # the bowl: round, with a thick rim, coals that glow
        w = 20
        bo = lathe([(.16, 0), (.52, .10), (.90, .36), (1.13, .68), (1.17, .74), (1.12, .79), (1.02, .75), (.72, .46), (0, .34)], w).move(o)
        g.add(bo.look('iron2', ao=0, fn=lambda p, m, _, d, o=o: ('iron2', clamp(.34 + .42 * m.z + (.10 if p.z > o.z + .70 else 0)), 0)))
        g.add(collar(o + U3 * .52, U3, 1.075, .09, w, 'rail', .44, 0, 1.0))
        for i in range(9):
            t = tau * i / 9 + r.uniform(-.2, .2)
            R_ = .52 if i % 3 else .16
            s = r.uniform(.17, .25)
            q = lathe([(0, -s * .6), (s, -s * .1), (s * .7, s * .55), (0, s * .75)], 5).move(o + V3((R_ * math.cos(t), R_ * math.sin(t), .50)))
            lights(lp, q, lambda p, m, a=L('#FFC24A'), b=L('#F0502A'), z=o.z + .50: a if p.z > z + .05 else b)
    H = lambda a, h: (at(GS + a, -6.2, y + h), at(GS + a, 6.2, y + h))
    for a in (-.55, .55):                                          # the girder: four chords, all sides braced
        for h in (9.4, 10.6):
            g.add(bar(H(a, h), .095, 8, 'iron2', .42, .36, ao=0))
            for d in (-2.1, 2.1):
                g.add(collar(at(GS + a, d, y + h), at(GS, 1, y) - at(GS, 0, y), .14, .22, 7, 'zinc', .44, 0, .095))
    n = 12
    D = lambda k: -6.2 + 12.4 * k / n
    for k in range(n):
        q = (9.4, 10.6) if k % 2 else (10.6, 9.4)
        for a in (-.55, .55):
            g.add(rod(at(GS + a, D(k), y + q[0]), at(GS + a, D(k + 1), y + q[1]), .045, 5, 'steel', ao=0))
        for h in (9.4, 10.6):
            g.add(rod(at(GS - .55, D(k), y + h), at(GS + .55, D(k + 1), y + h), .034, 4, 'steel', ao=0))
    LD = (-4.6, -2.76, -.92, .92, 2.76, 4.6)
    ax = V3((0, 1, -.45)).normalized()
    Rm = X.frame(ax, (0, 0, 1))
    for i, d in enumerate(LD):                                     # six round lamps on brackets, looking up the hill
        c = at(GS - .72, d, y + 9.35)
        g.add(tone(X.aim(lathe([(0, -.40), (.17, -.38), (.33, -.24), (.45, -.02), (.50, .03), (.50, .09), (.455, .09), (.45, .02)], 18), c, Rm), 'iron2', .34, .36, ao=0))
        lights(lp, X.aim(lathe([(.452, .015), (.30, .055), (0, .075)], 18), c, Rm), lambda p, m, c=c: L('#FFFFFF') if ((p - c) - ax * (p - c).dot(ax)).length < .4 else L('#FFF0C8'))
        for s in (-1, 1):
            u = Rm @ V3((s * .53, 0, 0))
            g.add(rod(c + u, at(GS - .55, d, y + 9.4) + u * .9, .032, 5, 'zinc', ao=0)), g.add(disc(c + u * .92, u, .055, .06, 6, 'zinc', .5, .3, ao=0))
        if i:
            a, b = at(GS - .56, LD[i - 1], y + 9.33), at(GS - .56, d, y + 9.33)
            g.add(bar([a.lerp(b, k / 6) - U3 * (.22 * 4 * k / 6 * (1 - k / 6)) for k in range(7)], .018, 3, 'tar', .4, .3, dome=False, ao=0))
    e = (at(GS, 1, y) - at(GS, 0, y)).normalized()
    sd_ = (at(GS + 1, 0, y) - at(GS, 0, y)).normalized()
    for a, d0, d1, s in ((-.55, -5.0, -2.5, 1), (.55, -3.4, .6, 2), (-.55, -.9, 2.0, 3), (.55, 1.9, 4.9, 4), (-.55, 3.1, 4.7, 5)):
        m = 9
        g.add(snowpath([at(GS + a, lerp(d0, d1, k / m), y + 10.675) for k in range(m + 1)], .27, .12, sd_, s))
        if a < 0:
            for k in range(3):
                g.add(icicle(at(GS + a, lerp(d0, d1, (k + r.uniform(.2, .8)) / 3), y + 10.53), r.uniform(.14, .34), r.uniform(.018, .028)))
    return g, lp
