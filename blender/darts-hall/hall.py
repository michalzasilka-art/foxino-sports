"""The show hall: tower, stage, lane, ramp, gate, tables, light rigs, moving lamps, wall, tree, trophy. Places are in INFO and go into hall.json (three.js axes: x, height, z; the board's
middle hangs at 0, 1.52, 0 and looks at +z; the stage's floor is height 0, the hall's floor FLOOR)."""
from dh_lib import *

FLOOR, BY = -.90, 1.52
TOWER = (0, 0, -.80)                                           # the tower's axis; its column is .64 thick, the board's drum runs into it
STAGE_Z, STAGE_R = 1.0, 4.4
LINE = 2.37                                                    # the throw line
RAMP = (5.10, 16.4, 1.25)                                      # from, to (z), half its width
GATE_Z = 16.6
SKY = 7.4                                                      # the inner light ring hangs here


def grad(name, z0, z1, a=.25, b=.80, k=1.0):
    return lambda p, n, h, d: (name, a + (b - a) * (p.z - z0) / (z1 - z0) + .10 * n.z, d * k)


def col(name, h=.6, k=1.0):
    return lambda p, n, hh, d: (name, h + .12 * n.z, d * k)


def star(r, depth, name='gold'):
    """a fat five-pointed star, both sides, looks at -y"""
    g = Geo()
    o = shape(3, r)
    for s in (-1, 1):
        m = g.v((0, s * depth, 0), (0, s, 0))
        ring = [g.v((u * .93, s * depth * .42, v * .93), (nu * .55, s, nv * .55)) for u, v, nu, nv in o]
        edge = [g.v((u, 0, v), (nu, s * .3, nv)) for u, v, nu, nv in o]
        g.fan(m, ring), g.strip(ring, edge)
    return g.look(name, fn=lambda p, n, h, d: (name, .55 + .45 * p.z / r, 0), mat='M_ToyShiny')


def tower():
    g = Geo()
    g.add(lathe([(1.24, 0), (1.28, .04), (1.28, .15), (1.24, .20), (1.05, .215), (1.02, .25), (1.02, .37), (.97, .425), (.76, .45), (.69, .50), (.655, .60)], 40)
          .look('violet', fn=lambda p, n, h, d: ('violet' if p.z < .21 else 'indigo', .30 + 1.0 * min(p.z, .5) + .2 * n.z, d), mat='M_ToyShiny'))
    g.add(lathe([(.655, .60), (.63, 1.8), (.63, 2.86)], 40).look('night', fn=grad('night', .5, 2.9, .3, .8)))
    for k in range(12):
        t = 30 * k + 15
        if abs((t + 90 + 180) % 360 - 180) < 40:                # (behind the board)
            continue
        b = rbox(.12, .15, 2.24, .03, 1, tilt=.12).move(loc=(0, -.66, .58)).look('indigo', fn=grad('indigo', .5, 2.9, .35, .85))
        g.add(b.move(rot=(0, 0, t + 90)))
    crown = lathe([(.60, 2.80), (.70, 2.84), (.80, 2.92), (1.08, 3.02), (1.17, 3.05), (1.20, 3.10), (1.20, 3.17), (1.165, 3.185), (1.165, 3.275), (1.20, 3.29), (1.20, 3.36), (1.15, 3.41), (.62, 3.47), (.50, 3.52), (.44, 3.62), (.36, 3.66), (0, 3.68)], 40)
    g.add(crown.look('violet', fn=lambda p, n, h, d: ('night' if 3.18 < p.z < 3.28 else 'violet' if p.z > 3.0 else 'indigo', .35 + .55 * (p.z - 2.8) / .8 + .1 * n.z, d), mat='M_ToyShiny'))
    return g, dict(ground=True, reach=.35)


def tower_glow():
    """upright bars of light between the ribs; the code gives them their colour"""
    g = Geo()
    for k in range(12):
        t = 30 * k
        if abs((t + 90 + 180) % 360 - 180) < 25:
            continue
        g.add(rbox(.075, .05, 2.06, .02, 1, skip='kb').move(loc=(0, -.645, .68)).look('lampw', h=.5, ao=0, mat='M_ToyGlow').move(rot=(0, 0, t + 90)))
    return g, {}


def top_star():
    return star(.46, .15).move(loc=(0, 0, 4.12)).add(lathe([(.10, 3.60), (.07, 3.70), (.07, 3.85)], 10).look('steel', h=.6, mat='M_ToyMetal')), dict(ground=False)


def screen():
    """a big screen on the tower above the board; its dark glass is flat at y -.0 (three: z 0) for the sentence or the score"""
    o = round_outline([(-.86, -.27), (.86, -.27), (.86, .27), (-.86, .27)], .10, 5)
    i = round_outline([(-.80, -.21), (.80, -.21), (.80, .21), (-.80, .21)], .06, 4)
    g = extrude(o, .16, .03, back=True).move(loc=(0, -.02, 0)).look('violet', fn=lambda p, n, h, d: ('violet', .5 + 1.2 * p.z, 0), mat='M_ToyShiny')
    g.add(extrude(i, .012, .008, tilt=0).move(loc=(0, -.026, 0)).look('night', fn=lambda p, n, h, d: ('night', .25 + .5 * p.z, 0)))
    for s in (-1, 1):
        g.add(rbox(.10, .34, .16, .02).move(loc=(s * .42, .27, -.08)).look('indigo', h=.4))
    return g, dict(ground=False)


def stage():
    g = Geo()
    n = 48
    # the floor: rings and rays, quiet, so the hero stands out
    R = [(0, 1.30, 'night', 'night'), (1.30, 2.55, 'indigo', 'night'), (2.55, 2.63, 'turq', 'turq'), (2.63, 3.86, 'night', 'indigo'), (3.86, 3.98, 'violet', 'violet'), (3.98, 4.34, 'indigo', 'indigo')]
    for r0, r1, a, b in R:
        for k in range(24):
            nm = a if k % 2 else b
            h = .30 if nm == 'night' else .22 if nm == 'indigo' else .5
            t0, t1 = math.tau * k / 24, math.tau * (k + 1) / 24
            q = Geo()
            A = [q.v((r1 * math.cos(t0 + (t1 - t0) * i / 2), r1 * math.sin(t0 + (t1 - t0) * i / 2), 0), (0, 0, 1)) for i in range(3)]
            if r0 == 0:
                if k % 2 == 0:
                    q.fan(q.v((0, 0, 0), (0, 0, 1)), A, False)
                else:
                    q.fan(q.v((0, 0, 0), (0, 0, 1)), A, False)
            else:
                q.strip(A, [q.v((r0 * math.cos(t0 + (t1 - t0) * i / 2), r0 * math.sin(t0 + (t1 - t0) * i / 2), 0), (0, 0, 1)) for i in range(3)], False)
            g.add(q.look(nm, h=h, ao=0))
    g.add(lathe([(4.20, FLOOR), (4.20, -.30), (4.30, -.24), (4.42, -.22), (4.47, -.18), (4.47, -.05), (4.42, 0), (4.34, 0)], n).look('violet', fn=lambda p, q, h, d: ('night' if p.z < -.25 else 'violet', (.1 + .9 * (p.z - FLOOR) / .6) if p.z < -.25 else .45 + 1.2 * (p.z + .2) + .15 * q.z, d), mat='M_ToyShiny'))
    for k in range(24):                                        # fat pillars round it
        t = 15 * k + 7.5
        g.add(rbox(.26, .12, .60, .04, 1, skip='bk').move(loc=(0, -4.24, FLOOR)).look('indigo', fn=grad('indigo', FLOOR, -.3, .15, .7)).move(rot=(0, 0, t)))
    return g, dict(ground=False, reach=.3)


def stage_glow():
    """a line of light under the stage's edge"""
    return lathe([(4.24, -.300), (4.31, -.292), (4.335, -.268), (4.31, -.244), (4.24, -.238)], 48).look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


def lane():
    """the mat from the tower to the throw line, and the line itself"""
    g = rbox(1.50, 2.62, .022, .010, 1, skip='b').move(loc=(0, -(.50 + 1.31), 0)).look('turq', fn=lambda p, n, h, d: ('turq', .30, 0))
    g.add(rbox(1.38, 2.50, .010, .004, 1, skip='b', z0=.020).move(loc=(0, -(.50 + 1.31), 0)).look('indigo', fn=lambda p, n, h, d: ('indigo', .55 - .2 * (-p.y - .5) / 2.6, 0)))
    for k in range(3):                                         # three arrows, they point at the board
        z = 1.10 + .42 * k
        o = [(-.30, -.16), (0, .06), (.30, -.16), (.30, .02), (0, .24), (-.30, .02)]
        q = Geo()
        T_ = [q.v((u, -(z - v), .036), (0, 0, 1)) for u, v in o]
        S_ = [(-1, -.6), (0, -1), (1, -.6), (1, .4), (0, 1), (-1, .4)]
        B_ = [q.v((u * 1.03, -(z - v * 1.03), .029), (a * 1.5, b * 1.5, .1)) for (u, v), (a, b) in zip(o, S_)]
        q.poly(T_), q.strip(T_, B_)
        g.add(q.look('violet', h=.55 + .12 * (2 - k), ao=0))
    g.add(rbox(1.62, .13, .070, .026, 2, skip='b').move(loc=(0, -(LINE - .02), 0)).look('red', fn=lambda p, n, h, d: ('red', .5 + .3 * n.z, 0), mat='M_ToyShiny'))
    g.add(rbox(1.44, .030, .012, .004, 1, skip='b', z0=.066).move(loc=(0, -(LINE - .02), 0)).look('lampw', h=.5, ao=0, mat='M_ToyGlow'))
    return g, dict(ground=False, reach=.1)


def ramp():
    z0, z1, w = RAMP
    L, mid = z1 - z0, -(z0 + z1) / 2
    g = Geo()
    n = 6
    for i in range(n):                                         # the floor in boards, two tones
        a, b = z0 + L * i / n, z0 + L * (i + 1) / n
        q = Geo()
        I = [q.v((x, -z, -.012), (0, 0, 1)) for x, z in ((-w, a), (w, a), (w, b), (-w, b))]
        q.quad(*I)
        g.add(q.look('night', h=.36 if i % 2 else .22, ao=0))
    g.add(rbox(1.30, L - .5, .014, .006, 1, skip='b', z0=-.012).move(loc=(0, mid, 0)).look('red', fn=lambda p, q, h, d: ('red', .30, 0)))
    for i in range(9):                                         # arrows to the stage
        z = z0 + .9 + i * (L - 1.4) / 9
        o = [(-.34, .10), (0, -.12), (.34, .10), (.34, .24), (0, .02), (-.34, .24)]
        q = Geo()
        q.poly([q.v((u, -(z + v), .008), (0, 0, 1)) for u, v in o])
        g.add(q.look('gold', fn=lambda p, q, h, d: ('orange', .72, 0)))
    for s in (-1, 1):                                          # thick edges, dark sides
        g.add(rbox(.24, L, .22, .05, 2, skip='bfk', z0=-.16).move(loc=(s * (w + .06), mid, 0)).look('violet', fn=lambda p, q, h, d: ('violet', .5 + 1.6 * p.z + .1 * q.z, 0), mat='M_ToyShiny'))
        q = Geo()
        q.quad(*[q.v((s * (w + .10), -z, y), (s, 0, 0)) for z, y in ((z0, FLOOR), (z1, FLOOR), (z1, -.12), (z0, -.12))])
        g.add(q.look('night', fn=lambda p, q, h, d: ('night', .1 + .7 * (p.z - FLOOR) / .8, 0)))
        for i in range(6):
            g.add(rbox(.12, .30, .72, .035, 1, skip='bt' + ('l' if s > 0 else 'r')).move(loc=(s * (w + .10), -(z0 + L * (i + .5) / 6), FLOOR)).look('indigo', fn=grad('indigo', FLOOR, -.2, .15, .7)))
    return g, dict(ground=False, reach=.2)


def arch(w, h, sec, ramp_, n=18, mat='M_Toy', base=0.0):
    """a gate shape swept with a closed section [(out, forward)]; w = half the inner width, h = the height where the round part starts"""
    g = Geo()
    P = [((w, base), (1, 0)), ((w, h), (1, 0))] + [((w * math.cos(math.pi * i / n), h + w * math.sin(math.pi * i / n)), (math.cos(math.pi * i / n), math.sin(math.pi * i / n))) for i in range(1, n)] + [((-w, h), (-1, 0)), ((-w, base), (-1, 0))]
    m = len(sec)
    N = []
    for i in range(m):
        a, b = sec[i - 1], sec[(i + 1) % m]
        q = V3((b[1] - a[1], -(b[0] - a[0]), 0)).normalized()
        N.append(q)
    rows = [[g.v((x + d[0] * o, -f, z + d[1] * o), (d[0] * N[k].x, -N[k].y, d[1] * N[k].x)) for k, (o, f) in enumerate(sec)] for (x, z), d in P]
    for a, b in zip(rows, rows[1:]):
        g.strip(a, b)
    return g.look(ramp_, mat=mat)


def sect(t, f0, f1, r):
    """a rounded section: t thick (outwards), from depth f0 to f1 (forward), corners r"""
    return [(r, f0), (t - r, f0), (t, f0 + r), (t, f1 - r), (t - r, f1), (r, f1), (0, f1 - r), (0, f0 + r)]


def gate():
    """the walk-on gate, on the ramp's end; its front looks at -y here: turn it round so it looks at the stage"""
    g = Geo()
    top = 5.2
    f = lambda nm, a=.3, b=.85: (lambda p, n, h, d: (nm, a + (b - a) * (p.z - FLOOR) / top - .1 * (n.y > .5), d))
    A = arch(1.80, 2.30, sect(.62, -.55, .30, .10), 'violet', mat='M_ToyShiny', base=FLOOR)
    g.add(A.look(None)), None
    for i in range(len(g.V)):
        g.M[i] = ('violet', None, None, 1.0, 1.0, None, f('violet'))
    B = arch(1.52, 2.30, sect(.30, -.95, -.10, .07), 'indigo', base=FLOOR)
    B.M = [('indigo', None, None, 1.0, 1.0, None, f('indigo', .3, .8))] * len(B.V)
    C = arch(1.28, 2.30, sect(.26, -1.35, -.50, .06), 'night', base=FLOOR)
    C.M = [('night', None, None, 1.0, 1.0, None, f('night', .35, .8))] * len(C.V)
    g.add(B), g.add(C)
    for s in (-1, 1):                                          # two fat feet, coral like the board's clamps
        g.add(rbox(.90, 1.05, .80, .10, 2, taper=.9, skip='b', z0=FLOOR).move(loc=(s * 2.11, .12, 0)).look('red', fn=grad('red', FLOOR, 0, .3, .8), mat='M_ToyShiny'))
        g.add(lathe([(.36, -.10), (.36, .02), (.32, .07), (.0, .09)], 16).move(loc=(s * 2.11, .12, 0)).look('steel', h=.7, mat='M_ToyMetal'))
    # the dark behind: soft violet curtain in folds, closed
    q = Geo()
    n = 18
    U, D = [], []
    for i in range(n + 1):
        x = -1.5 + 3.0 * i / n
        y = 1.30 + .06 * (i % 2)
        U.append(q.v((x, y, 4.0), (.5 if i % 2 else -.5, -1, 0))), D.append(q.v((x, y, FLOOR), (.5 if i % 2 else -.5, -1, 0)))
    q.strip(U, D, False)
    g.add(q.look('pink', fn=lambda p, n, h, d: ('pink', .02 + .30 * (p.z - FLOOR) / 5, .35 if p.y > 1.33 else .1)))
    return g, dict(ground=False, reach=.5)


def gate_star():
    """the gate's star shines by itself (the gate looks away from the hall's light): its light and shade are painted"""
    g = star(.66, .22).move(loc=(0, -.46, 4.44))
    g.M = [('gold', None, None, 0, 1.0, None, lambda p, n, h, d: ('gold', .52 + .26 * n.z + .16 * n.x - .14 * (n.y > -.6), 0))] * len(g.V)
    return g.look('gold', mat='M_ToyGlow'), {}


def gate_glow():
    g = Geo()
    for w, f0 in ((1.80, .02), (1.52, -.38), (1.28, -.78)):
        g.add(arch(w - .055, 2.30, sect(.075, f0 - .05, f0 + .03, .02), 'lampw', mat='M_ToyGlow', base=0.0).look('lampw', h=.5, ao=0))
    g.M = [('lampw', None, None, 0, 1.0, .5, None)] * len(g.V)
    return g, {}


# ------------------------------------------------------------------ the tables
TL, TW, TH = 3.5, .78, .64                                     # high tables: people (.74 of their size here) stand at them


def box(sx, sy, sz, z0=0.0, skip='b'):
    """a plain box for far away: hard edges, no bottom"""
    g = Geo()
    x, y = sx / 2, sy / 2
    for c, n, q in (('t', (0, 0, 1), ((-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz))), ('f', (0, -1, 0), ((-x, -y, 0), (x, -y, 0), (x, -y, sz), (-x, -y, sz))), ('k', (0, 1, 0), ((x, y, 0), (-x, y, 0), (-x, y, sz), (x, y, sz))),
                    ('r', (1, 0, 0), ((x, -y, 0), (x, y, 0), (x, y, sz), (x, -y, sz))), ('l', (-1, 0, 0), ((-x, y, 0), (-x, -y, 0), (-x, -y, sz), (-x, y, sz)))):
        if c not in skip:
            g.quad(*[g.v((p[0], p[1], p[2] + z0), n) for p in q])
    return g


def table_far():
    g = box(TL, TW, .06, TH - .06).look('wood', fn=col('wood', .62), mat='M_ToyWood')
    g.add(box(TL - .5, .30, .008, TH + .002, 'bfklr').look('red', fn=col('red', .45, .3)))
    for s in (-1, 1):
        g.add(box(.10, .52, TH - .06, 0, 'bt').move(loc=(s * (TL / 2 - .42), 0, 0)).look('bark', fn=grad('bark', 0, TH, .2, .6), mat='M_ToyWood'))
        b = lathe([(.06, 0), (.10, .09), (0, .135)], 6).look('cream', fn=lambda p, n, h, d, s=s: ('red' if s > 0 else 'turq', .6, 0) if p.z < .1 and p.z > .01 or p.z < .01 else ('cream', .85, 0))
        g.add(b.move(loc=(s * 1.05, 0, TH + .006)))
    g.add(lathe([(.045, 0), (.045, .13), (0, .15)], 6).look('gold', h=.9, ao=0, mat='M_ToyGlow').move(loc=(0, 0, TH + .006)))
    return g, dict(ground=True, reach=.3)


def table(low=False):
    g = Geo()
    g.add(rbox(TL, TW, .06, .02, 1, z0=TH - .06, skip='b' if low else '').look('wood', fn=col('wood', .62), mat='M_ToyWood'))
    g.add(box(TL - .5, .30, .008, TH, 'b').look('red', fn=col('red', .45, .3)))
    for s in (-1, 1):
        if low:
            g.add(rbox(.10, .56, TH - .06, .02, 1, skip='bt').move(loc=(s * (TL / 2 - .42), 0, 0)).look('bark', fn=grad('bark', 0, TH, .2, .6), mat='M_ToyWood'))
        else:
            for q in (-1, 1):
                g.add(rbox(.09, .09, TH - .05, .02, 1, skip='bt').deform(lambda p, q=q: (p.x, p.y + q * (.30 - .36 * p.z), p.z)).move(loc=(s * (TL / 2 - .42), 0, 0)).look('bark', fn=grad('bark', 0, TH, .2, .6), mat='M_ToyWood'))
            g.add(rbox(.07, .56, .07, .02, 1, z0=.14).move(loc=(s * (TL / 2 - .42), 0, 0)).look('bark', h=.45, mat='M_ToyWood'))
    # on the table: popcorn, lemonade, a little lantern
    import random
    R = random.Random(4)
    for k, x in enumerate((-1.05, 1.05)):
        b = lathe([(.05, 0), (.095, .085), (.105, .09)], 6 if low else 10).look('red' if k else 'turq', fn=col('red' if k else 'turq', .6), mat='M_ToyShiny')
        b.add(lathe([(.10, .078), (.07, .115), (0, .135)], 6 if low else 10).look('cream', h=.8, ao=.4))
        g.add(b.move(loc=(x, .02 * (k * 2 - 1), TH + .006)))
    for k in range(6 if not low else 4):
        x, y = -1.5 + 3.0 * (k + .5) / (6 if not low else 4) + R.uniform(-.1, .1), (.22 if k % 2 else -.22)
        nm = ('gold', 'pink', 'turq')[k % 3]
        c = lathe([(.032, 0), (.042, .10)], 6 if low else 8).look('ice', h=.75, ao=0, mat='M_ToyShiny')
        c.add(lathe([(.040, .098), (0, .1005)], 6 if low else 8).look(nm, h=.65, ao=0))
        if not low:
            c.add(tube([(.012, 0, .06), (.03, .008, .17)], .0065, 5).look('red', h=.6, ao=0))
        g.add(c.move(loc=(x, y, TH)))
    l = lathe([(.055, 0), (.055, .02), (.04, .03)], 6 if low else 8).look('bark', h=.4, ao=0)
    l.add(lathe([(.040, .03), (.046, .08), (.032, .135), (0, .15)], 6 if low else 8).look('gold', h=.9, ao=0, mat='M_ToyGlow'))
    g.add(l.move(loc=(0, 0, TH + .006)))
    return g, dict(ground=True, reach=.3)


# ------------------------------------------------------------------ the light rigs and the moving lamps
def rig(R, n, sides):
    """a round light rig: two fat rings, struts between them, round knots"""
    g = Geo()

    def torus(r, z, t, nm):
        q = Geo()
        m = sides * 2
        rows = [[q.v(((r + t * math.cos(b)) * math.cos(a), (r + t * math.cos(b)) * math.sin(a), z + t * math.sin(b)), (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))) for b in [math.tau * j / 6 for j in range(6)]] for a in [math.tau * i / m for i in range(m)]]
        for i in range(m):
            q.strip(rows[i], rows[(i + 1) % m])
        return q.look(nm, fn=lambda p, n_, h, d: (nm, .45 + .3 * n_.z, 0), mat='M_ToyMetal' if nm == 'steel' else 'M_Toy')
    g.add(torus(R, 0, .075, 'steel')), g.add(torus(R - .02, .62, .065, 'steel'))
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + .5) / n
        c = math.tau * (i + 1) / n
        for q0, q1 in ((a, b), (c, b)):
            g.add(tube([(R * math.cos(q0), R * math.sin(q0), 0), ((R - .02) * math.cos(q1), (R - .02) * math.sin(q1), .62)], .036, 5, dome=False).look('steel', h=.42, ao=0, mat='M_ToyMetal'))
    return g, dict(ground=False)


def yoke():
    """a moving lamp's fork, hangs from 0 downward; the head turns round (0, -.30)"""
    g = lathe([(.0, -.13), (.15, -.11), (.15, 0)], 8).look('night', fn=lambda p, n, h, d: ('night', .7, 0))
    for s in (-1, 1):
        g.add(box(.045, .13, .28, -.37, '').move(loc=(s * .165, 0, 0)).look('indigo', h=.6, ao=0))
    return g, dict(ground=False)


def head():
    """its head: shines along -z (straight down) here; pivot at 0"""
    g = lathe([(.155, -.21), (.155, -.13), (.125, -.10), (.125, .06), (.085, .165), (0, .19)], 10).look('violet', fn=lambda p, n, h, d: ('night' if p.z > .03 else 'violet', .6 + .2 * n.z, 0), mat='M_ToyShiny')
    return g, dict(ground=False)


def head_glow():
    return lathe([(0, -.228), (.155, -.208)], 10).look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


# ------------------------------------------------------------------ the hall round it
WALL_R, WALL_H = 23.0, 11.0


def wall():
    g = Geo()
    n = 48
    n = 36
    P = [(WALL_R, FLOOR), (WALL_R, 3.1), (WALL_R - .5, 3.3), (WALL_R - .5, 3.75), (WALL_R + .1, 3.95), (WALL_R + .1, WALL_H - 2), (WALL_R - 3.5, WALL_H), (0, WALL_H + 1.2)]
    q = lathe(P, n)
    q.F = [(a, c, b) for a, b, c in q.F]                       # we stand inside
    q.N = [-v for v in q.N]
    q.look('night', fn=lambda p, k, h, d: ('indigo' if 3.05 < p.z < 3.97 else 'night', (.42 if 3.05 < p.z < 3.97 else .30) - .034 * max(0, p.z - 3), 0))
    g.add(q)
    for i in range(24):                                        # pillars on the wall
        t = 15 * i
        g.add(rbox(.9, .5, 3.6, .08, 1, skip='bk', z0=FLOOR).move(loc=(0, WALL_R - .28, 0)).look('indigo', fn=grad('indigo', FLOOR, 3, .05, .5)).move(rot=(0, 0, t)))
    return g, dict(ground=False)


def ground():
    """the hall's floor: light near the stage, dark at the wall"""
    g = Geo()
    R = [3.9, 6.5, 10, 15, 23.3]
    n = 40
    rows = [[g.v((r * math.cos(math.tau * k / n), r * math.sin(math.tau * k / n), FLOOR), (0, 0, 1)) for k in range(n)] for r in R]
    for a, b in zip(rows, rows[1:]):
        g.strip(a, b)
    return g.look('night', fn=lambda p, q, h, d: ('night', .62 - .55 * sstep_(3.9, 17, math.hypot(p.x, p.y)), 0)), {}


sstep_ = T.sstep


def bar():
    """an upright bar of light on the wall, 3 m"""
    return box(.16, .10, 3.0, 0, 'bkt').look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


def tree(low=False):
    """the Christmas tree, 5 m; bulbs (the code's) at INFO.tree.bulbs"""
    g = lathe([(.30, 0), (.24, .75)], 8).look('bark', fn=grad('bark', 0, .8, .2, .5), mat='M_ToyWood')
    g.add(lathe([(.62, 0), (.70, .05), (.70, .32), (.62, .40), (0, .42)], 14).look('red', fn=grad('red', 0, .4, .3, .8), mat='M_ToyShiny'))
    n = 9 if low else 14
    for k, (z, r, h) in enumerate(((.62, 1.62, 1.55), (1.55, 1.30, 1.40), (2.40, .98, 1.25), (3.18, .68, 1.10))):
        q = lathe([(r * .34, z + .20), (r * .96, z - .02), (r, z + .05), (r * .60, z + h * .45), (0, z + h)], n * 2)
        for i, p in enumerate(q.V):                            # boughs: every second one hangs lower
            a = math.atan2(p.y, p.x)
            w = math.cos(a * n)
            rr = math.hypot(p.x, p.y)
            if rr > r * .5:
                q.V[i] = V3((p.x * (1 + .09 * w), p.y * (1 + .09 * w), p.z - .07 * w * rr / r))
        g.add(q.look('pine', fn=lambda p, m, hh, d, z=z, r=r, h=h: ('pine', .25 + .75 * min(1, math.hypot(p.x, p.y) / r) * .6 + .35 * (p.z - z) / h, d)))
    return g, dict(ground=True, reach=.6)


TREE_BULBS = [(round((1.60 - .335 * z) * math.cos(z * 7.3 + .4), 3), round(.72 + z, 3), round((1.60 - .335 * z) * math.sin(z * 7.3 + .4), 3)) for z in [3.35 * (i / 33) ** 1.15 for i in range(34)]]


def tree_star():
    return star(.36, .12).move(loc=(0, 0, 4.52)), dict(ground=False)


def bulb_far():
    """a lamp for the chains that are never close"""
    return lathe([(1.0, 0), (.80, .62), (0, 1.0)], 6).look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


def garland(low=False):
    """a fir garland that hangs between two points 3 m apart (x -1.5 .. 1.5), .42 deep"""
    n = 8 if low else 14
    P = [(-1.5 + 3 * i / n, 0, -.42 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    r = [.075 + .022 * (i % 2) for i in range(n + 1)]
    return tube(P, r, 5 if low else 6).look('pine', fn=lambda p, q, h, d: ('pine', .55 + .35 * q.z, 0)), dict(ground=False)


def bow():
    """two loops, two ends, a knot: fat, few faces"""
    g = Geo()
    for s in (-1, 1):
        for o, d, y in (([(0, -.035), (.21, -.14), (.24, 0), (.21, .13), (0, .035)], .085, -.02), ([(.0, 0), (.06, -.28), (.17, -.31), (.09, 0)], .05, -.01)):
            o = [(s * u, v) for u, v in o]
            if s < 0:
                o.reverse()
            q = Geo()
            T_ = [q.v((u * .82 + .02 * s, y - d, v * .82), (u * 1.2, -1, v * 1.2)) for u, v in o]
            B_ = [q.v((u, y, v), (u, -.25, v)) for u, v in o]
            q.poly(T_), q.strip(T_, B_)
            g.add(q)
    g.add(rbox(.11, .12, .12, .03, 1, skip='k').move(loc=(0, -.06, -.06)))
    return g.look('red', fn=lambda p, n, h, d: ('red', .62 + .9 * p.z - .15 * (n.y > -.3), 0), mat='M_ToyShiny'), dict(ground=False, reach=.1)


def trophy():
    """the cup, 0.62 m, on its own foot"""
    g = lathe([(.17, 0), (.18, .015), (.18, .075), (.165, .095), (.13, .105), (.125, .12), (.125, .165), (.11, .18), (.05, .19)], 20).look('indigo', fn=lambda p, n, h, d: ('indigo' if p.z < .1 else 'violet', .4 + 2 * p.z, d), mat='M_ToyShiny')
    g.add(lathe([(.075, .186), (.070, .200), (.034, .225), (.028, .265), (.042, .285), (.046, .295), (.030, .305), (.060, .330), (.130, .385), (.168, .455), (.180, .545), (.186, .605), (.180, .618), (.170, .612), (.164, .55), (.150, .47), (.10, .40), (0, .375)], 24)
          .look('gold', fn=lambda p, n, h, d: ('gold', .35 + .9 * (p.z - .18) / .44 - .25 * (math.hypot(p.x, p.y) < .172 and n.dot(V3((p.x, p.y, 0))) < 0), d), mat='M_ToyMetal'))
    for s in (-1, 1):
        g.add(tube([(s * .165, 0, .575), (s * .225, 0, .590), (s * .275, 0, .550), (s * .275, 0, .485), (s * .225, 0, .425), (s * .140, 0, .400)], [.017, .021, .023, .023, .021, .016], 8).look('gold', fn=lambda p, n, h, d: ('gold', .55 + .3 * n.z, 0), mat='M_ToyMetal'))
    g.add(star(.075, .030, 'red').move(loc=(0, -.178, .500)))
    return g, dict(ground=False, reach=.15, bias=.003)


def column():
    """a round stand for the cup, 0.85 m"""
    g = lathe([(.36, 0), (.38, .02), (.38, .09), (.35, .12), (.24, .14), (.215, .18), (.205, .70), (.225, .74), (.30, .76), (.32, .785), (.32, .835), (.30, .85), (0, .85)], 24)
    return g.look('indigo', fn=lambda p, n, h, d: ('violet' if p.z > .73 or p.z < .13 else 'indigo', .35 + .5 * p.z + .12 * n.z, d), mat='M_ToyShiny'), dict(ground=True, reach=.3)


PIECES = dict(tower=tower, tower_glow=tower_glow, top_star=top_star, screen=screen, stage=stage, stage_glow=stage_glow, lane=lane, ramp=ramp, gate=gate, gate_star=gate_star, gate_glow=gate_glow, table=table, table_LOD1=table_far,
              rig_in=lambda: rig(4.6, 16, 16), rig_out=lambda: rig(11.0, 24, 24), yoke=yoke, head=head, head_glow=head_glow, wall=wall, ground=ground, bar=bar, tree=tree, tree_LOD1=lambda: tree(True), tree_star=tree_star,
              bulb_far=bulb_far, garland=garland, garland_LOD1=lambda: garland(True), bow=bow, trophy=trophy, column=column)

# ------------------------------------------------------------------ places
ang = lambda a, r, y=FLOOR: (round(r * math.sin(a), 3), y, round(STAGE_Z + r * math.cos(a), 3))      # a = 0: toward the gate (+z), round the stage's middle
TABLES = []
for r, n, off in ((7.55, 14, .5), (12.1, 22, .5)):
    for k in range(n):
        a = math.tau * (k + off) / n
        x, _, z = ang(a, r)
        if abs(x) < 2.6 and z > 0:                             # the ramp runs here
            continue
        TABLES.append([x, FLOOR, z, round(a + math.pi / 2, 4)])      # its long side points at the stage
MOVERS = [dict(at=[*ang(math.tau * (k + .5) / 8, 4.6, SKY - .06)], up=0) for k in range(8)] + [dict(at=[*ang(math.tau * (k + .5) / 10, 11.0, SKY + 1.34)], up=0) for k in range(10)]
BULBS = dict(board=[[round(.703 * math.cos(math.tau * i / 20), 4), round(BY + .703 * math.sin(math.tau * i / 20), 4), .134, 0, 0, 1, .0165] for i in range(20)],
             crown=[[round(TOWER[0] + 1.165 * math.sin(math.tau * i / 22), 3), 3.23, round(TOWER[2] + 1.165 * math.cos(math.tau * i / 22), 3), round(math.sin(math.tau * i / 22), 3), 0, round(math.cos(math.tau * i / 22), 3), .036] for i in range(22)],
             ramp=[[s * (RAMP[2] + .06), .058, round(5.75 + .82 * i, 3), 0, 1, 0, .045] for i in range(13) for s in (-1, 1)],
             gate=[[round(2.11 * math.cos(t), 3), round(2.30 + 2.11 * math.sin(t), 3), GATE_Z - .30, 0, 0, -1, .06] for t in [math.pi * (i + .5) / 11 for i in range(11)]] + [[s * 2.11, round(.55 + .42 * i, 3), GATE_Z - .30, 0, 0, -1, .06] for i in range(5) for s in (-1, 1)])
TREES = [[*ang(math.radians(128), 10.0), .0, 1.0], [*ang(math.radians(-133), 15.6), 0, 1.15]]
INFO = dict(floor=FLOOR, board=[0, BY, 0], tower=TOWER, line=LINE, stage=[STAGE_Z, STAGE_R], ramp=RAMP, gate=[0, 0, GATE_Z], screen=[0, 2.62, .03], rigs=[[0, SKY, STAGE_Z], [0, SKY + 1.4, STAGE_Z]], tables=TABLES, table=[TL, TW, TH], movers=MOVERS, bulbs=BULBS,
            trees=TREES, tree_bulbs=TREE_BULBS, trophy=[-1.75, 0, -.30], stands=dict(r=16.0, rows=6, depth=.72, rise=.42, base=.0), wall=[WALL_R, WALL_H])
