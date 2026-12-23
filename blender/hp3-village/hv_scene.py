"""The picture for the lead: he flies from roof to roof at blue hour, the street deep below, the red train rushing through under the gap.
  blender -b --factory-startup -P hv_scene.py -- OUT.npz        (a build only, no render: hv_look.py draws it)
World: the lip he left is at y 0, z 12; he flies along +y; the street lies at z 0; the next ridge is 3 m lower and 18 m away."""
import json
import math
import os
import random
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import hv_bake
import hv_lib as H
import hv_train as R
import toy_lib as T
from ex_lib import beam, clamp, lerp, rod
from hv_lib import Kit, noise, place
from toy_lib import Geo, lathe, rbox, rpoly, sstep

V3 = Vector
OUT = sys.argv[sys.argv.index("--") + 1]
t0 = time.time()
rnd = random.Random(7)
kit = Kit()

LIP, GAP, YB, TZ, DEEP = 12.0, 20.0, 21.6, -1.9, 4.2                                    # height of the lip, gap from edge to edge, the next house's gable wall
SL = .58
TA = math.atan2(SL, 1.0)                                          # the track runs from far right to near left
TY = 15.0                                                          # where it crosses his line
trk = lambda x: TY + SL * x
tdist = lambda x, y: (y - trk(x)) / math.hypot(1, SL)             # + = behind the track


# ------------------------------------------------------------------ the ground
def street_x(y):
    return -7.4 + 5.6 * sstep(21, 9, y) + .004 * max(0, y - 30) ** 2 * (1 if y < 75 else 0) + (.004 * 45 ** 2 + .36 * (y - 75) if y >= 75 else 0)


def zg(x, y, fine=True):
    z = -.17 * max(0, y - 14) if y < 74 else -10.2 - .02 * (y - 74)
    if y < 14:
        z = 0
    z += .19 * max(0, y - 120) ** 1.0 * (1 + .25 * noise(x, y, 60, 3)) if y > 120 else 0
    z += .012 * max(0, abs(x) - 14) ** 1.5 if y < 120 else 0
    if y > 60:
        z += noise(x, y, 26, 4) * 1.6 * clamp((y - 60) / 40)
    z -= DEEP * sstep(26, 17, y)
    if fine and y < 80:
        d = abs(x - street_x(y)) if y > 9 else 9
        st = clamp((3.1 - d) / 1.0)                                # the street: pressed flat, banks at its sides
        bank = math.exp(-((d - 3.3) / .75) ** 2) * (.75 + .3 * noise(x, y, 2.2, 8)) if y > 9 else 0
        t = tdist(x, y)
        tr = clamp((2.0 - abs(t)) / .6)
        z += (.30 * noise(x, y, 2.6, 1) + .14 * noise(x, y, 1.0, 2)) * (1 - .85 * max(st, tr)) + .35 * bank * 1.6 * (1 - tr)
        dam = sstep(4.6, 2.0, abs(t)) * (TZ + DEEP - .30)                 # the low dam of the railway
        z += dam + math.exp(-((abs(t) - 2.35) / .55) ** 2) * (.70 + .35 * noise(x, y, 1.5, 9)) * (1 - st)      # snow thrown aside by the plough
        for o in (-.95, .95):                                      # sledge and cart ruts
            z -= .10 * math.exp(-((x - street_x(y) - o - .12 * noise(y, 3, 6, 5)) / .16) ** 2) * st * (1 - tr)
    return z


def near_net():
    xs = [-34, -26, -20, -16, -13.5] + [round(-12 + .42 * i, 2) for i in range(58)] + [13.5, 16, 20, 26, 34]
    ys = [-16, -10, -5, -2] + [round(.0 + .42 * i, 2) for i in range(60)] + [25.2 + .9 * i for i in range(1, 32)] + [56, 60, 66, 74, 84]
    return H.grid([[V3((x, y, zg(x, y))) for x in xs] for y in ys]).look("snow", ao=0, fn=gcol)


def gcol(p, n, _, d):
    y = p.y
    dd = abs(p.x - street_x(y)) if y > 9 else 9
    st = clamp((3.0 - dd) / .9)
    if abs(tdist(p.x, y)) < 1.55:
        return "broken", clamp(.35 + .3 * n.z), 0
    return ("street", clamp(.30 + .30 * n.z), .25 * max(math.exp(-((p.x - street_x(y) - o - .12 * noise(y, 3, 6, 5)) / .2) ** 2) for o in (-.95, .95))) if st > .5 else ("snow", clamp(.2 + .62 * n.z), 0)


kit.geo(near_net(), "ground", ao=False, spec=.04)
xs = [-150 + 10 * i for i in range(31)]
ys = [84 + 9 * i for i in range(26)]
kit.geo(H.grid([[V3((x * (.55 + y / 300), y, zg(x * (.55 + y / 300), y, False))) for x in xs] for y in ys]).look("snow", ao=0, fn=lambda p, n, _, d: ("snow", clamp(.2 + .6 * n.z), 0)), "hill", ao=False, cast=0)

# ------------------------------------------------------------------ the roof he left: its snow lip breaks off behind him
LA, WA = 11.0, 4.4
HE = 13.35
heA = LIP - .80 - .15 - WA * .445
EDGE = [(-9, -.10), (-1.05, -.10), (-.86, -.16), (-.74, -.30), (-.60, -.26), (-.46, -.47), (-.30, -.43), (-.16, -.60), (.02, -.52), (.16, -.63), (.32, -.46), (.47, -.50), (.60, -.27), (.76, -.31), (.92, -.14), (1.2, -.10), (9, -.10)]


def edge(x):
    for (a, p), (b, q) in zip(EDGE, EDGE[1:]):
        if a <= x <= b:
            return lerp(p, q, (x - a) / (b - a)) + (.05 * noise(x, 1, .13, 5) if abs(x) < .95 else .03 * noise(x, 1, .9, 5))
    return -.1


OUTB = .68                                                          # the bare timber edge of the roof sticks out from under the snow
A = H.farmhouse(kit, place((0, OUTB - (LA + 1.75), 0)), W=WA, L=LA, He=heA, Hg=3.0, front=False, back=True, ride=1.35, lip=.45, seed=5, chimney=(2.9, 4.0), name="roofA", foot=5.6, step=(.085, .40), bite=lambda x: OUTB - edge(x), crisp=.05, land=lambda x, y: -.10 * math.exp(-((x + .05) / .15) ** 4) + .05 * math.exp(-((abs(x + .05) - .27) / .07) ** 2) - .05 * abs(noise(x, y, .30, 21)) * sstep(LA + .2, LA + 1.2, y))


k = random.Random(3)                                               # where the snow has gone the old boards of the roof show
g = Geo()
for s in (-1, 1):
    for j in range(9):
        x0, x1 = .006 + .18 * j, .172 + .18 * j
        z = lambda x: LIP - .65 - .445 * x + .035
        up = V3((s * .445, 0, 1)).normalized()
        e = OUTB - .02 - k.uniform(0, .07)
        P = [(x0, -1.5), (x1, -1.5), (x1, e), (x0, e)]
        q = Geo()
        q.quad(*(q.v((s * x, y, z(x)), up + V3((s * t * .5, 0, 0))) for (x, y), t in zip(P, (-1, 1, 1, -1))))
        q.quad(*(q.v((s * x1, y, z(x1) - h), (s, 0, .2)) for y, h in ((-1.5, 0), (-1.5, .05), (e, .05), (e, 0))))
        g.add(q.look("log", ao=0, h=.60 + k.uniform(-.20, .20)))
kit.geo(g, "roofA_boards", ao=False, two=1)


def slab(P, th, dye=None):
    """a broken plate of pressed snow: outline P (x, y), its top at z 0; the edges a little rounded, the sides fresh and blue"""
    g = Geo()
    cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
    rows = []
    for ins, z, nz in ((.06, 0, 1.0), (.0, -.025, .55), (.03, -th * .5, .0), (.12, -th, -.7)):
        rows.append([g.v((x + (cx - x) * ins, y + (cy - y) * ins, z + .02 * noise(x, y, .2, 3)), ((x - cx) * (1 - abs(nz)) * 3, (y - cy) * (1 - abs(nz)) * 3, nz)) for x, y in P])
    for a, b in zip(rows, rows[1:]):
        g.strip(a, b)
    g.fan(g.v((cx, cy, .01), (0, 0, 1)), rows[0])
    g.fan(g.v((cx, cy, -th), (0, 0, -1)), rows[-1])
    top = set(rows[0] + rows[1] + [len(g.V) - 2])
    for i in range(len(g.V)):
        c = "broken"
        if i in top:
            c = "dye" if dye and dye(g.V[i]) else "pack"
        g.M[i] = (c, None, None, 0, 1.0, .8 if i in top else clamp(.35 + .4 * g.N[i].z), None)
    return g


stripe = lambda p: abs(abs(p.x) - 1.23) < .14 or -.62 < p.y < -.30
top_z = lambda x: LIP + .40 - .45 * max(0, abs(x) - 1.45)
k = random.Random(12)
for x, y, z, w, l, tip, rol, yaw_ in ((.86, -.20, 12.06, .46, .32, -26, 12, -14), (1.12, .30, 11.75, .26, .20, -62, 30, 25), (-.92, -.22, 12.02, .32, .25, -34, -18, 12), (-1.14, .35, 11.70, .24, .17, -80, -30, 40),
                                       (-.70, .10, 11.70, .17, .13, 40, 24, 70), (.62, .12, 11.80, .16, .12, 30, 44, 10)):
    P = [(math.cos(a) * w / 2 * q, math.sin(a) * l / 2 * q) for a, q in ((.45, 1.15), (1.2, .85), (2.45, 1.2), (3.4, .9), (4.2, 1.1), (5.3, 1.0))]
    q = slab(P, k.uniform(.055, .085), dye=None)
    kit.geo(q.move((0, 0, 0), (tip, rol, yaw_)).move((x, y + .55, z)), "lipslab", ao=False)
# ------------------------------------------------------------------ the farmhouse he lands on
MB = place((0, YB, -.17 * (YB - 14)))
B = H.farmhouse(kit, MB, W=4.35, L=11.5, He=6.75, Hg=2.4, ride=1.35, lip=.55, seed=11, chimney=(-3.0, 7.6), name="houseB", foot=5.6, step=(.42, .5), dye=2.4, stone=DEEP - 1.25)

# ------------------------------------------------------------------ neighbours
# right beside the gap: the corner of the next roof, icicles, a hanging lantern
E_ = H.farmhouse(kit, place((7.35, -7.4, 0)), W=3.8, L=12.6, He=HE, Hg=3.0, front=False, back=True, seed=23, chimney=None, name="houseE", foot=1, step=(.5, .7), lamps=False, balcony=0, snow=.50)
H.farmhouse(kit, place((-15.6, 24.5, zg(-13, 26, False)), -90 + 14), W=4.0, L=9, He=5.4, Hg=2.7, seed=31, chimney=(1.8, 5), name="houseC", foot=4, near=0, balcony=1, shut="redd")
for i, (x, y, yaw, w, l, s) in enumerate(((-13.6, 41, -70, 4.2, 9, 3), (-15.5, 56, -78, 4.4, 10, 4), (-3.0, 47, 8, 4.0, 9, 5), (12.6, 36, 74, 4.3, 9, 6), (8.2, 51, 20, 4.4, 10, 8), (-5.0, 66, -14, 4.6, 10, 9), (19.0, 58, 60, 4.4, 10, 12),
                                                     (-22, 76, -30, 4.6, 10, 13), (3.5, 82, 5, 4.6, 10, 14), (22, 84, 30, 4.6, 10, 15), (-9, 92, 10, 4.8, 10, 16), (14, 104, -20, 4.8, 10, 17), (-30, 112, 20, 4.8, 10, 18),
                                                     (-46, 168, 20, 5, 10, 21), (38, 176, -20, 5, 10, 22), (-18, 196, 5, 5, 10, 23), (62, 214, -25, 5, 10, 24), (6, 226, 5, 5, 10, 25), (-70, 232, 30, 5, 10, 26))):
    H.simple_house(kit, place((x, y, zg(x, y, False) - .2), yaw), W=w, L=l, seed=s, name="far%d" % i, lamp=y < 60)


# ------------------------------------------------------------------ the church: a slender spire
def church(M):
    g, sn, gl = Geo(), Geo(), Geo()
    g.add(rbox(5.0, 5.0, 23, .15, 1, taper=.94).look("plaster", ao=.3, fn=lambda p, n, _, d: ("plaster", .52 + .1 * noise(p.x + p.y, p.z, 3, 2), d)).move((0, 0, -4)))
    for z in (8.6, 14.8, 18.6):
        g.add(rbox(5.35, 5.35, .32, .08, 1).look("found", ao=.2).move((0, 0, z)))
    g.add(rbox(8.4, 15, 13, .12, 1).look("plaster", ao=.3, h=.5).move((0, 9.5, -4)))
    for s in (-1, 1):
        q = Geo()
        q.quad(*(q.v(p, (s * .75, 0, .66)) for p in ((0, 2.2, 15.2), (s * 4.9, 2.2, 8.6), (s * 4.9, 17.6, 8.6), (0, 17.6, 15.2))))
        sn.add(q.look("snow", ao=0, h=.72))
    g.add(Geo())
    sp = lathe([(3.2, 18.9), (2.55, 20.0), (1.75, 23.0), (1.05, 28.0), (.50, 34.5), (.06, 40.5)], 8, phase=math.pi / 8)
    k = {}

    def fn(p, n, _, d):
        a = math.atan2(p.y, p.x)
        return ("snow", clamp(.5 + .3 * n.z), 0) if (math.sin(a * 2 + 1.2) + .6 * noise(a * 2, p.z, 2.4, 3) > .25) else ("shingle", .42, 0)
    sn.add(sp.look("snow", ao=0, fn=fn))
    g.add(lathe([(0, 40.2), (.28, 40.5), (.28, 40.8), (0, 41.1)], 8).look("creamt", ao=0))
    g.add(rod((0, 0, 41), (0, 0, 42.8), .06, 5, "darkm"))
    kit.geo(g, "church", M=M)
    kit.geo(sn, "church_snow", M=M)
    gl.C = []
    for d, u in ((V3((0, -1, 0)), V3((1, 0, 0))), (V3((-1, 0, 0)), V3((0, -1, 0))), (V3((1, 0, 0)), V3((0, 1, 0)))):
        for z, w, h in ((16.0, .85, 2.0), (10.6, .5, 1.3)):
            for s in (-1, 1) if z > 12 else (0,):
                c = d * (2.52 - z * .006) + u * s * .95 + V3((0, 0, z))
                P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h * .28), (w * .26, h * .46), (0, h * .52), (-w * .26, h * .46), (-w / 2, h * .28)]
                gl.poly([gl.v(c + u * a + V3((0, 0, b)), d) for a, b in P])
                gl.C += [T.s2l(T.hexrgb("#FFC468"))] * 7
    kit.glow(gl, "church_win", M=M)
    kit.light((0, -4, 1), power=16, R=20, n=(0, .5, .8), M=M)


church(place((-9.5, 74, zg(-9, 74, False)), 10))

# ------------------------------------------------------------------ the train
yaw = 90 + math.degrees(TA)                                        # +y of the train turned to run down to the left
ang = math.degrees(math.atan2(-SL, -1.0)) - 90
d = V3((-1, -SL, 0)).normalized()
nose = V3((-3.0, trk(-3.0), TZ))


def on_track(back):
    return Matrix.Translation(nose - d * back) @ Matrix.Rotation(math.radians(ang), 4, 'Z')


LE, LW = 7.4, 7.2
R.engine(kit, on_track(LE), LE)
for i in range(3):
    R.wagon(kit, on_track(LE + (i + 1) * (LW + .62)), LW, "wagon%d" % (i + 1))
R.track(kit, V3((-13, trk(-13), TZ)), V3((30, trk(30), TZ)))
# snow whirled up by the train, lit by its windows
sd = V3((d.y, -d.x, 0))
for i in range(110):                                               # the wake: low beside the wheels, rolling up behind each coupling
    t = rnd.random() ** .8 * 30
    s = rnd.choice((-1, 1))
    p = nose - d * (t + .8) + sd * s * (1.55 + rnd.uniform(0, .5) + .05 * t) + V3((0, 0, rnd.uniform(-.1, .35) + .018 * t))
    kit.sprites.append(dict(k="puff", p=tuple(p), r=rnd.uniform(.35, .75) + .014 * t, c=(1, .95, .95), a=rnd.uniform(.35, .7), s=rnd.randrange(8), rot=rnd.random() * 6, st=1.6, g=1.35))
for i in range(130):                                               # the bow wave: two wings of snow thrown up and back by the plough
    s = 1 if i % 2 else -1
    t = rnd.random() ** .75
    q = nose - d * (2.9 * t - .45) + sd * s * (.90 + 2.5 * t ** .8 + rnd.gauss(0, .16)) + V3((0, 0, -.05 + 3.7 * t * (1 - .74 * t) + rnd.gauss(0, .13)))
    kit.sprites.append(dict(k="puff", p=tuple(q), r=rnd.uniform(.18, .32) + .44 * t, c=(1, .98, .96), a=rnd.uniform(.55, .9) * (1 - .66 * t), s=rnd.randrange(8), rot=rnd.random() * 6, st=1.25, g=1.55))
for i in range(120):                                               # and its spray
    s = 1 if i % 2 else -1
    t = rnd.random()
    q = nose - d * (2.6 * t - .5) + sd * s * (.9 + 2.5 * t + rnd.gauss(0, .2)) + V3((0, 0, 3.4 * t * (1 - .70 * t) + rnd.gauss(0, .2)))
    e = (-d * 1.0 + sd * s * .9 + V3((0, 0, 1.1 - 1.6 * t))) * rnd.uniform(.12, .40)
    kit.sprites.append(dict(k="streak", p=tuple(q), q=tuple(q + e), r=rnd.uniform(.012, .034), c=(1, .97, .92), a=.95))
for i in range(60):                                                # flakes torn along beside it
    t = rnd.uniform(0, 26)
    p = nose - d * t + sd * rnd.choice((-1, 1)) * rnd.uniform(1.6, 3.2) + V3((0, 0, rnd.uniform(.3, 4.2)))
    kit.sprites.append(dict(k="streak", p=tuple(p), q=tuple(p - d * rnd.uniform(.5, 1.5)), r=rnd.uniform(.012, .028), c=(1, .90, .78), a=.75))

# ------------------------------------------------------------------ lanterns
for y, s in ((23.5, 1), (33, -1), (42, 1), (52, -1), (63, 1)):
    x = street_x(y) + s * 2.9
    H.lantern(kit, (x, y, zg(x, y)), dirx=-s, power=8, name="lantern")
for x, y, s in ((-5.0, 18.6, -1), (4.4, 10.0, 1)):
    H.lantern(kit, (x, y, zg(x, y)), dirx=s * -1, power=7, name="lantern")
kit.light((2.5, .5, LIP + 1.7), power=.45, R=5)                    # the lamp on the ridge pole beside him: it lights the lip
kit.light((.3, 1.6, LIP + 2.9), col=(1, .97, .94), power=7.5, R=-6)                   # the lip is one of the three brightest things: in the game this is painted on (R < 0: it does not reach him or the powder)
kit.light((2.6, 6.2, HE - 2.2), power=5.5, R=8)                      # a lit window under that eave

# ------------------------------------------------------------------ trees
for x, y, h, r, s in ((-6.4, 7.4, 9.8, 2.1, 1), (-8.6, 5.6, 11.6, 2.5, 2), (-10.6, 13.9, 9.6, 2.2, 3)):
    if abs(tdist(x, y)) > 1.0:
        kit.geo(H.spruce(h, r, 7, 8, s), "spruce", M=place((x, y, zg(x, y) - .3), s * 40), reach=.7)
for x, y, h, r, s in ((8.6, 25.5, 8.5, 2.1, 4), (10.8, 29, 10, 2.4, 5), (-12.0, 34, 9, 2.2, 6), (7.0, 41, 9.5, 2.3, 7), (-11, 49, 10, 2.4, 8), (15, 45, 10, 2.4, 9), (1.5, 60, 10, 2.4, 10), (17, 66, 11, 2.6, 11)):
    kit.geo(H.spruce(h, r, 7, 7, s), "spruce", M=place((x, y, zg(x, y) - .3), s * 40), reach=.7)
fs = [H.far_spruce(1, .29, s) for s in range(5)]
g = Geo()
n = 0
for i in range(2600):
    y = rnd.uniform(92, 262)
    x = rnd.uniform(-1, 1) * (30 + y * .42)
    if noise(x, y, 34, 6) + .25 * noise(x, y, 11, 7) < (-.05 if y > 130 else .22) or n > 620:
        continue
    n += 1
    h = rnd.uniform(8, 13.5)
    q = Geo()
    q.add(fs[i % 5])
    g.add(q.move((x, y, zg(x, y, False) - .5), (0, 0, rnd.random() * 90), h))
kit.geo(g, "forest", ao=False, cast=0)

# ------------------------------------------------------------------ what broke off under his board
def lump(r, s):
    k = random.Random(s)
    P = [(V3((math.cos(i * 2.4 + s) * math.sqrt(1 - z * z), math.sin(i * 2.4 + s) * math.sqrt(1 - z * z), z)), k.uniform(.70, 1.0)) for i in range(12) for z in [1 - 2 * (i + .5) / 12]]
    return rpoly(P, .13, 1, tilt=.12).move((0, 0, 0), (k.random() * 360, k.random() * 360, 0), (r * k.uniform(.8, 1.5), r, r * k.uniform(.45, .8)))


g = Geo()
k = random.Random(4)
for i in range(120):
    big = i < 14
    t = k.uniform(.05, .95) if big else k.random() ** .7 * 1.1
    x0, w = ((1.15, .55), (-.95, .38), (.2, 1.3))[i % 3 if big else k.choice((0, 0, 1, 1, 2))]
    p = V3((x0 + k.uniform(-w, w) * (1 + .5 * t), -.15 + t * k.uniform(1.6, 4.6), LIP - .15 - 4.9 * t * t + k.uniform(-.1, .1)))
    if abs(p.x) < .32 and t < .5:
        p.x += math.copysign(.4, p.x)
    far = (p - V3((0, -2.3, 14.6))).length / 4.2
    g.add(lump((k.uniform(.030, .055) if big else k.uniform(.010, .034)) * min(1.6, far), i).move(p))
kit.geo(g.look("broken", ao=0, fn=lambda p, n, _, d: ("snow", clamp(.80 + .3 * n.z), 0)), "broken", ao=False)
for i in range(34):                                                # powder rolling off the broken edge, thinning out as it falls
    x0, w = ((1.35, .5), (-1.25, .4), (1.2, .8))[i % 3]
    t = rnd.random() ** 1.3
    p = V3((x0 + rnd.uniform(-w, w), -.25 + 1.9 * t, LIP - .05 - 3.4 * t * t))
    kit.sprites.append(dict(k="puff", p=tuple(p), r=rnd.uniform(.10, .22) + .26 * t, c=(.92, .94, 1), a=rnd.uniform(.25, .55) * (1 - .55 * t), s=rnd.randrange(8), rot=rnd.random() * 6, st=1.25, g=1.6))
for i in range(34):                                                # the plume his board tears off the lip: thick at the lip, thin at the tail of the board
    t = rnd.random() ** 1.1 * .42
    p = V3((-.05 - .55 * (t - .5) * t + rnd.gauss(0, .05 + .24 * t), lerp(2.12, -.15, t), lerp(13.38, LIP + .20, t ** .75) + rnd.uniform(-.05, .04 + .08 * t)))
    kit.sprites.append(dict(k="puff", p=tuple(p), r=rnd.uniform(.07, .12) + .24 * t, c=(1, 1, 1), a=rnd.uniform(.16, .34) * (1 - 2.0 * t), s=rnd.randrange(8), rot=rnd.random() * 6, st=1.15, g=1.8))
for i in range(230):                                                # crystals
    t = rnd.random() ** 1.3
    p = V3((rnd.gauss(0, .12 + .42 * t), lerp(2.15, -.1, t) + rnd.uniform(-.1, .2), lerp(13.32, LIP + .1, t ** .8) + rnd.gauss(0, .10 + .16 * t)))
    kit.sprites.append(dict(k="streak", p=tuple(p), q=tuple(p + V3((rnd.gauss(0, .03), -rnd.uniform(.02, .07), rnd.uniform(-.03, .03)))), r=rnd.uniform(.003, .0075), c=(1, .97, .95), a=.9))
for i in range(24):                                                # snow in the wind of his ride: thin lines towards the point he flies to, only at the edges of the picture
    a = rnd.uniform(.97, 2.03) * math.pi
    rr = rnd.uniform(1.7, 2.7)
    p = V3((math.cos(a) * rr, rnd.uniform(-1.0, 7.5), 13.4 + math.sin(a) * rr * 1.7))
    kit.sprites.append(dict(k="streak", p=tuple(p), q=tuple(p + V3((0, rnd.uniform(.5, 1.5), -.10))), r=rnd.uniform(.003, .007), c=(.85, .90, 1), a=rnd.uniform(.15, .42)))
# the wind tears snow off the ridges
for (x0, y0_, z0), (x1, y1_, z1), n, r in (((0, YB - 1.4, 9.0), (0, YB + 11, 9.0), 26, .55), ((1.95, 4.0, HE + .3), (1.95, 6.8, HE + .3), 9, .22), ((-9.5, 74, 20), (-9.5, 74, 27), 5, 1.3)):
    for i in range(n):
        t, u = rnd.random(), rnd.random()
        p = V3((lerp(x0, x1, t) + 2.6 * u * r / .55, lerp(y0_, y1_, t) - .5 * u, lerp(z0, z1, t) + .15 + .35 * u * r))
        kit.sprites.append(dict(k="puff", p=tuple(p), r=r * (.5 + .9 * u), c=(.95, .97, 1), a=.34 * (1 - .75 * u), s=rnd.randrange(8), rot=rnd.random() * 6, st=1.9))
hv_bake.save(kit, OUT)
