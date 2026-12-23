"""TINY TEAM 2, the heads of the fourteen gadgets. Every head is written round its own foot (0, 0, 0 = the top of the pot, y up, z ahead, x to his left); gad_build.py makes it HK times bigger and sets it on the pot.
A head gives back: K = pieces that stay on the pot, H = pieces of the pop that do not move, moves = [(name, place, mesh)], move = [[name, what, axis, at rest, at work]] (positions = steps from the place), tip = (where the light comes out, which way), screen, loose = the thing that wobbles.
A round head has a face to the front and to the back: the lens is behind him."""
import numpy as np
from gad_lib import *
UP = Z2Y; O = np.array([0, .133, 0])      # the middle of a round head
def sign(*lines):   # the picture on the screen, in its own node: x to the right as he sees it, y up, 1 = 5 cm
    M = Mesh()
    for line in lines: M.flat('glow', np.asarray(line) * .051)
    return M
def neck(q, K, H, top=.045, m='shell'):   # metal cuff on the pot (K), a short stem on the head (H)
    K.lathe('metal', [(.044, -.016), (.057, .002), (.033, .021)] if q else [(.052, -.014), (.050, .020), (0, .021)], 12 if q else 5, Z2Y); H.tube(m, [[0, -.008, 0], [0, top, 0]], .034, 9 if q else 4, (None, None), up=(0, 0, 1.))
def bar(a, b, w): a, b = np.array(a, float), np.array(b, float); d = U(b - a); n = np.array([-d[1], d[0]]) * w / 2; return [a - n, b - n, b + n, a + n]
def tri(r, a): return turn2(np.array([(0, r), (-.95 * r, -.62 * r), (.95 * r, -.62 * r)]), a)
def arc(r0, r1, a0, a1, n): t = np.radians(np.linspace(a0, a1, n)); return np.r_[np.c_[np.cos(t), np.sin(t)] * r1, (np.c_[np.cos(t), np.sin(t)] * r0)[::-1]]

def grab(q):
    K, H, F, T = Mesh(), Mesh(), Mesh(), Mesh(); K.lathe('metal', [(.054, -.018), (.069, .004), (.048, .027)] if q else [(.060, -.014), (.062, .024)], 10 if q else 6, Z2Y)      # the cuff
    H.ball('shell', 1, 9 if q else 6, 4 if q else 2, Z2Y, [0, .072, .002], (.080, .040, .066), lo=-64, hi=70)
    if q: H.lathe('glow', [(.037, .031), (.027, .042), (0, .0465)], 7, None, [0, .072, 0])
    for x, a, l in ((-.058, 17, .104), (0, 0, .122), (.058, -17, .104)):      # three fat fingers on one hinge
        p = [rz(a) @ np.array([0, y * l, z]) + [x, 0, 0] for y, z in ((-.04, 0), (.60, .003), (1, .026))]; two(F, 'shell', 'glow', p, 1, [.0285, .0285, .0275] if q else .031, 8 if q else 4, ('flat' if q else None, 'dome' if q else 'flat'))
    p = [np.array(v) for v in ((-.018, -.006, -.004), (.034, .012, .004), (.062, .046, .016))]; two(T, 'shell', 'glow', p, 1, [.029, .029, .0275] if q else .029, 8 if q else 4, (None, 'dome' if q else 'flat'))
    hand = [(-.5, -.8), (.5, -.8), (.62, .0), (.62, .8), (.32, .8), (.3, .2), (.16, .2), (.14, .95), (-.14, .95), (-.16, .2), (-.3, .2), (-.32, .8), (-.62, .8), (-.62, .0)]
    return dict(K=K, H=H, screen=sign(hand, bar((-.55, -.6), (-1.0, -.02), .27)), pop=.075, moves=[('move', [0, .112, -.004], F), ('move2', [.066, .054, .008], T)], tip=([0, .077, .05], [0, 0, 1]),
        move=[['move', 'rotation', 'x', 0, 1.25], ['move2', 'rotation', 'z', 0, -1.2]], loose='antenna', word='a big hand that closes')

def spring(q):
    K, C, P = Mesh(), Mesh(), Mesh(); A = rx(26); s = 16 if q else 8; L = .112
    K.lathe('shell', [[(.060, -.024), (.073, -.004), (.071, .012), (.060, .022)], [(.060, .022), (0, .020)]] if q else [(.068, -.020), (.062, .022), (0, .022)], 12 if q else 6, A @ Z2Y, [0, -.004, .010])
    R = lambda t: .050 + .006 * np.cos(np.pi * t)
    if q: C.tube('metal', [(R(t) * np.cos(TAU * 2.25 * t), R(t) * np.sin(TAU * 2.25 * t), L * t) for t in np.linspace(0, 1, 16)], .0155, 4, (None, None))
    else: C.lathe('metal', [(.060, 0), (.040, L * .5), (.054, L)], 4)
    P.torus('shell', .134, .025, s, 5 if q else 3, wide=1.05, turn=0 if q else 90); P.lathe('dark', [(.118 if q else .126, .010), (0, .002)], s)      # the mat, a little hollow
    if q: P.lathe('glow', [(.092, .0095), (.050, .0067)], s)
    P.lathe('glow', [(0, -.018), (.120, -.010)], s)      # its underside glows: that is what the lens behind him sees
    zig = [bar((-.62, .66), (.62, .66), .3), [(-.60, .40), (.60, .14), (.60, -.02), (-.24, -.21), (.60, -.40), (.60, -.56), (-.60, -.29), (-.60, -.13), (.24, .06), (-.60, .24)], bar((-.62, -.78), (.62, -.78), .24)]
    return dict(K=K, screen=sign(*zig), pop=.05, frame=(A @ [0, .010, 0] + [0, 0, .010], A @ Z2Y), moves=[('move2', [0, 0, 0], C), ('move', [0, 0, L + .010], P)], tip=(A @ [0, .15, 0], A @ [0, 1, 0]),
        move=[['move', 'position', 'z', 0, -.080], ['move2', 'scale', 'z', 1, .32]], loose='propeller', word='a small trampoline on a spring')

def spin(q, blades, hubm='shell'):   # a wheel on a hub: sun, snowflake
    K, H, W = Mesh(), Mesh(), Mesh(); neck(q, K, H, .080); s = 10 if q else 6
    if q: H.lathe(hubm, [(0, -.050), (.034, -.046), (.056, -.032), (.060, -.012)], s, None, O); H.lathe('dark', [(.060, .010), (.059, .028), (.047, .037)], s, None, O); H.lathe('glow', [(.048, .034), (.030, .046), (0, .051)], s, None, O)
    else: H.lathe(hubm, [(0, -.044), (.058, -.014)], s, None, O); H.lathe('glow', [(.054, .014), (0, .046)], s, None, O)
    blades(W); return K, H, W

def sun(q):
    pet = [(-.030, .098), (-.022, .118), (0, .126), (.022, .118), (.030, .098)] if q else [(-.022, .120), (.022, .120)]; n = 8 if q else 6; P = []
    for i in range(n): P += [*turn2(np.array(pet), -360 / n * i), turn2(np.array([(0, .070 if q else .062)]), -360 / n * (i + .5))[0]]
    K, H, W = spin(q, lambda W: W.slab('glow', P, .036))
    return dict(K=K, H=H, screen=sign(circle(.42, 10), *[bar(turn2([(0, .62)], a)[0], turn2([(0, 1.02)], a)[0], .24) for a in range(0, 360, 45)]), pop=.06, moves=[('move', O, W)], tip=(O + [0, 0, .06], [0, 0, 1]),
        move=[['move', 'rotation', 'y', 0, TAU]], glow='#ffc93c', loose='flap', word='a sun wheel that turns')

def frost(q):
    def arms(W):
        for i in range(6 if q else 3):
            P = lambda x, y: [*turn2(np.array([(x, y)]), -60 * i)[0], 0]
            if q:
                W.tube('glow', [P(0, .040), P(0, .134)], .0175, 6, (None, 'flat'), up=(0, 0, 1.))
                for x in (-1, 1): W.tube('glow', [P(0, .070), P(x * .042, .102)], .0155, 4, (None, 'flat'), up=(0, 0, 1.))
            else: W.slab('glow', [turn2(np.array([v]), -60 * i)[0] for v in ((-.018, -.130), (.018, -.130), (.018, .130), (-.018, .130))], .030 + .004 * i)
    K, H, W = spin(q, arms); ar = np.array([(-.12, .46), (-.38, .74), (-.29, .94), (-.12, 1.08), (.12, 1.08), (.29, .94), (.38, .74), (.12, .46)])
    fl = np.concatenate([np.r_[turn2(ar, -60 * i), turn2(np.array([(0, .2)]), -60 * i - 30)] for i in range(6)])
    return dict(K=K, H=H, screen=sign(fl), pop=.06, moves=[('move', O, W)], tip=(O + [0, 0, .06], [0, 0, 1]), move=[['move', 'rotation', 'y', 0, TAU]], glow='#a8ecff', loose='antenna', word='a big snowflake that turns')

def scan(q):
    K, H, B = Mesh(), Mesh(), Mesh(); neck(q, K, H, .03); c = O + [0, .004, 0]; r = .102; P = soft([(-r, -r), (r, -r), (r, r), (-r, r)], .042, 2)
    if not q: P = np.array([(-r, -r), (r, -r), (r, r), (-r, r)])
    H.tube('shell', np.c_[P, np.zeros(len(P))] + c, .0225 if q else .026, 8 if q else 4, closed=True, up=(0, 0, 1.), turn=22.5 if q else 45)
    if q:
        for x in (-1, 1): H.tube('dark', [c + [x * r, -.052, 0], c + [x * r, .052, 0]], .0265, 8, ('flat', 'flat'), up=(0, 0, 1.), turn=22.5)      # the rails the bar runs in
    B.tube('glow', [[-.092, 0, 0], [.092, 0, 0]], .0190, 8 if q else 4, (None, None), up=(0, 0, 1.))
    L = lambda a: turn2(np.array([(-1., 1.), (-1., .42), (-.72, .42), (-.72, .72), (-.42, .72), (-.42, 1.)]) * .84, a)
    return dict(K=K, H=H, screen=sign(*[L(a) for a in (0, 90, 180, 270)], bar((-.72, 0), (.72, 0), .26)), pop=.06, moves=[('move', c, B)], tip=(c + [0, 0, .03], [0, 0, 1]),
        move=[['move', 'position', 'z', .046, -.046]], loose='propeller', word='a frame with a bar of light that travels up and down')

def magnet(q):
    K, H, A = Mesh(), Mesh(), Mesh(); neck(q, K, H, .034); T = rx(12); c = np.array([0, .110, .004]); r = .078; W3 = lambda p: np.array(p, float) @ T.T + c; n = 9 if q else 5; w = .036; s = 8 if q else 4; up = T @ [0, 0, 1.]
    H.tube('shell', W3([(-r, .046, 0), *[(r * np.cos(a), r * np.sin(a), 0) for a in np.radians(np.linspace(180, 360, n))], (r, .046, 0)]), w, s, (None, None), up=up)
    for x in (-r, r):
        if q: H.tube('dark', W3([(x, .030, 0), (x, .050, 0)]), w + .004, s, ('flat', 'flat'), up=up); H.tube('glow', W3([(x, .050, 0), (x, .078, 0)]), w, s, (None, 'round'), up=up)
        else: H.tube('glow', W3([(x, .046, 0), (x, .090, 0)]), w, s, (None, 'flat'), up=up)
    zig = [(-r, 0, 0), (-r * .5, .050, 0), (-r * .12, .012, 0), (r * .16, .058, 0), (r * .5, .014, 0), (r, .004, 0)]; A.tube('glow', np.array(zig if q else [(-r, 0, 0), (0, .046, 0), (r, 0, 0)]) @ T.T, .0115 if q else .013, 5 if q else 4, ('flat', 'flat'), up=up)
    uu = arc(.36, .88, 180, 360, 9); uu = np.concatenate([[(-.88, .30)], uu[:9], [(.88, .30), (.36, .30)], uu[9:], [(-.36, .30)]]) - [0, .14]
    return dict(K=K, H=H, screen=sign(uu, bar((-.88, .50), (-.36, .50), .40), bar((.36, .50), (.88, .50), .40)), pop=.06, moves=[('move', W3((0, .092, 0)), A)], tip=(W3((0, .13, 0)), T @ [0, .6, .8]),
        move=[['move', 'scale', 'z', .45, 1.25]], loose='antenna', word='a fat horseshoe magnet with a spark between its feet')

def switch(q):
    K, H, A = Mesh(), Mesh(), Mesh(); neck(q, K, H, .040); y = .050; X = .118; H.tube('shell', [[-X, y, 0], [X, y, 0]], .027, 8 if q else 4, (None, None), up=(0, 0, 1.))
    for x in (-X, X): H.lathe('dark', [(.034, -.030), (.041, -.010), (.034, .012)] if q else [(.038, -.026), (.038, .010)], 10 if q else 5, Z2Y, [x, y, 0]); H.ball('glow', .034, 10 if q else 5, 3 if q else 1, Z2Y, [x, y + .012, 0], lo=0, hi=90)      # two lamps
    P = np.array([(-.140, 0), (-.030, .092), (-.030, .042), (.112, .042), (.112, -.042), (-.030, -.042), (-.030, -.092)]); A.pillow('dark', soft(P, [.036, .024, 0, .024, .024, 0, .024], 2) if q else P, .058, .009 if q else .010); g = P * [.72, .64] + [-.008, 0]
    for sg in (1, -1): A.flat('glow', g if sg > 0 else g * [-1, 1], None if sg > 0 else ry(180), [0, 0, .0302 * sg])
    A.tube('metal', [[0, -.095, 0], [0, -.020, 0]], .020, 7 if q else 4, (None, None)); ar = lambda d, y: np.array([(-1.0, 0), (-.40, .42), (-.40, .16), (.95, .16), (.95, -.16), (-.40, -.16), (-.40, -.42)]) * [d, .95] + [0, y]
    return dict(K=K, H=H, screen=sign(ar(1, .44), ar(-1, -.44)), pop=.06, moves=[('move', [0, .164, 0], A)], tip=([0, .16, .05], [0, 0, 1]), move=[['move', 'rotation', 'z', 0, np.pi]], loose='flap', word='a fat arrow that flips between two lamps')

def speed(q):
    K, H, A = Mesh(), Mesh(), Mesh(); neck(q, K, H, .034); c = np.array([0, .050, 0]); r = .140; n = 12 if q else 6; t = np.radians(np.linspace(-6, 186, n)); D = np.c_[np.cos(t), np.sin(t)]
    H.slab('dark', D * r, .034, None, c); H.tube('shell', np.c_[D * r, np.zeros(n)] + c, .0235, 5 if q else 3, ('round' if q else None, 'round' if q else None), up=(0, 0, 1.))
    for sg in (1, -1):
        for i, a in enumerate((152, 111, 69, 28) if q else ()): j = i if sg > 0 else 3 - i; H.flat('glow', arc(.092 - .011 * (3 - j), .116, a - 17, a + 17, 4), None if sg > 0 else ry(180), c + [0, 0, .0181 * sg])      # four fields of light, slow = small, fast = big
        if not q: H.flat('glow', arc(.070, .112, 15, 165, 5), None if sg > 0 else ry(180), c + [0, 0, .0181 * sg])
    A.tube('metal', [[0, 0, -.036], [0, 0, .036]], .030, 8 if q else 5, ('flat', 'flat')); Z = .031
    for z in (-Z, Z) if q else (-Z,): A.tube('shell', [[0, 0, z], [0, .120, z], [0, .178, z * .3]] if q else [[0, 0, z], [0, .192, z]], [.0150, .0140, .013] if q else .015, 5 if q else 3, (None, None), up=(1., 0, 0))
    A.ball('glow', .042, 9 if q else 5, 5 if q else 2, Z2Y, [0, .196, 0]); gz = [np.array(arc(.62, 1.05, a - 19, a + 19, 3)) - [0, .42] for a in (158, 113, 68, 23)]
    return dict(K=K, H=H, screen=sign(*gz, [(-.20, -.46), (-.12, -.63), (.06, -.68), (.20, -.56), (.35, .02), (.21, .09)]), pop=.06, moves=[('move', c, A)], tip=(c + [0, .08, .05], [0, 0, 1]), move=[['move', 'rotation', 'y', -.95, .95]], loose='flap', word='a big lever on a half round speed clock')

def net(q):
    K, H, B = Mesh(), Mesh(), Mesh(); neck(q, K, H, .030); T = rx(-8); c = O + [0, .012, .022]; r = .124; H.torus('shell', r, .0215, 16 if q else 8, 5 if q else 3, T, c); dep = -.125
    if q: H.lathe('dark', [(.040, .014), (.042, .030), (.026, .046)], 8, Z2Y)
    def rib(ax, off):   # an arc of the bag: from rim to rim over the bottom
        half = np.sqrt((r - .004) ** 2 - off ** 2); m = 6 if q else 4; t = np.linspace(-1, 1, m); u = t * half; z = dep * np.sqrt(np.maximum(0, 1 - (off / r) ** 2)) * (1 - np.abs(t) ** 2.4)
        P = np.stack([u, np.full(m, off), z], 1) if ax == 0 else np.stack([np.full(m, off), u, z * .96], 1); B.tube('glow', P @ T.T, .0105 if q else .013, 4 if q else 3, (None, None), up=(.3, .3, .9))
    for ax in (0, 1):
        for off in (-.050, .050) if q else (0,): rib(ax, off)
    rg = [arc(.62, .92, a, a + 72, 3) * .86 + [.0, .26] for a in range(0, 360, 72)]
    return dict(K=K, H=H, screen=sign(*rg, bar((-.36, .26), (.36, .26), .15), bar((0, -.60), (0, -1.12), .3)), pop=.06, moves=[('move', c, B)], tip=(c + [0, 0, .02], [0, 0, 1]), move=[['move', 'scale', 'y', .35, 1]], loose='antenna', word='a landing net of light, the bag fills')

def bubble(q):
    K, H, B, S = Mesh(), Mesh(), Mesh(), Mesh(); neck(q, K, H, .030); c = np.array([0, .100, 0]); r = .080; H.torus('dark', r, .0215, 14 if q else 8, 5 if q else 3, None, c)
    R1 = .098; b = np.array([0, .052, .020]); B.ball('shell', R1, 11 if q else 7, 6 if q else 3, Z2Y, b)
    if q: B.lathe('glow', [(.040, .0905), (.024, .0975), (0, .1010)], 8, look(U([-.42, .55, -.85])), b)      # a spot of light on it
    for i, (p, k) in enumerate((((-.140, .205, .002), .036), ((.134, .232, -.010), .028), ((.142, .130, .004), .019))[:2]): S.ball('glow', k, (8, 7)[i] if q else 4, 4 if q else 2, Z2Y, np.array(p) - c)
    return dict(K=K, H=H, screen=sign(circle(.56, 10, (-.22, -.22)), circle(.30, 7, (.62, .42)), circle(.19, 5, (.02, .80))), pop=.06, moves=[('move', c, B), ('move2', c, S)], tip=(c + [0, .05, .12], [0, .3, 1]),
        move=[['move', 'scale', 'xyz', .72, 1], ['move2', 'position', 'z', -.025, .045]], loose='propeller', word='a ring that blows a big bubble')

def goo(q):
    K, A, D = Mesh(), Mesh(), Mesh(); K.lathe('metal', [(.046, -.022), (.052, .004), (.044, .020), (.020, .022)] if q else [(.048, -.018), (.044, .020), (0, .021)], 11 if q else 5, Z2Y); A.tube('metal', [[0, -.02, 0], [0, .070, 0]], .023, 8 if q else 4, (None, None), up=(0, 0, 1.))
    A.lathe('shell', [(.036, .056), (.062, .062), (.070, .082), (.056, .104), (0, .112)] if q else [(.055, .060), (.066, .090), (0, .110)], 14 if q else 6, Z2Y); p = [np.array(v, float) for v in ((0, .083, .030), (0, .092, .104), (0, .080, .146), (0, .044, .164))]
    if q: two(A, 'shell', 'dark', p, 2, [.031, .030, .029, .031], 9, (None, 'flat'), up=(1., 0, 0))
    else: A.tube('shell', [p[0], p[1], p[3]], .031, 4, (None, 'flat'), up=(1., 0, 0))
    D.lathe('glow', [(0, -.052), (.018, -.047), (.030, -.026), (.022, .000), (.006, .028)] if q else [(0, -.050), (.028, -.024), (.008, .024)], 9 if q else 4, Z2Y); drop = np.r_[arc(0, .60, 160, 380, 11)[:11], [(0, 1.02)]] - [0, .18]
    return dict(K=K, jelly=16 if q else 8, screen=sign(drop), pop=.04, moves=[('move', [0, 0, 0], A), ('move2', [0, .008, .172], D)], tip=([0, .03, .165], [0, -.6, .8]),
        move=[['move', 'position', 'z', 0, -.032], ['move2', 'position', 'z', 0, -.070]], loose='flap', word='a pudding pot with a pump and a fat drop')

def fan(q):
    K, H, W = Mesh(), Mesh(), Mesh(); neck(q, K, H, .030); r = .130; c = O + [0, .014, 0]; H.torus('shell', r, .0180, 17 if q else 8, 5 if q else 3, None, c, wide=1.7)
    H.lathe('dark', [(0, -.054), (.026, -.048), (.033, -.026)] if q else [(0, -.046), (.030, -.026)], 8 if q else 4, None, c); H.tube('dark', [c + [0, 0, -.036], c + [0, -.062, -.036], c + [0, -.116, -.006]] if q else [c + [0, 0, -.036], c + [0, -.112, -.006]], .0150, 4 if q else 3, (None, None), up=(1., 0, 0))
    W.lathe('dark', [(.034, -.024), (.036, .012), (.024, .034), (0, .040)] if q else [(.034, -.020), (0, .038)], 8 if q else 5)
    L = [(-.012, .024), (.016, .024), (.046, .052), (.050, .090), (.022, .110), (-.016, .108), (-.032, .080)] if q else [(-.016, .02), (.044, .05), (.036, .106), (-.026, .102)]
    for i in range(4): W.slab('glow' if i % 2 == 0 else 'shell', L, .018, rz(90 * i) @ (ry(24) if q else np.eye(3)))
    bl = np.array([(-.10, .16), (.22, .24), (.62, .62), (.44, 1.04), (-.12, 1.06), (-.26, .62)])
    return dict(K=K, H=H, screen=sign(*[turn2(bl, a) for a in (0, 120, 240)]), pop=.06, moves=[('move', c, W)], tip=(c + [0, 0, .05], [0, 0, 1]), move=[['move', 'rotation', 'y', 0, TAU]], loose='antenna', word='a fan with four fat blades')

def steerx(q):
    K, H, W = Mesh(), Mesh(), Mesh(); neck(q, K, H, .040); c = O + [0, .004, 0]; r = .098; X = .176; H.tube('dark', [[0, .02, .034], c + [0, 0, .034]], .020, 6 if q else 3, (None, 'round' if q else None), up=(0, 0, 1.))
    H.tube('dark', [c + [-X, 0, .034], c + [X, 0, .034]], .0150, 6 if q else 3, (None, None), up=(0, 0, 1.))      # the bar behind the wheel carries the two arrows
    for sg in (-1, 1): H.slab('glow', soft(tri(.060, -90 * sg), .014, 2) if q else tri(.058, -90 * sg), .040, None, c + [sg * (X + .004), 0, .030])
    W.torus('dark', r, .0225, 16 if q else 8, 6 if q else 3)
    for a in (90, 210, 330): d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0]); W.tube('shell', [d * .02, d * (r - .010)], .0165, 5 if q else 3, (None, None), up=(0, 0, 1.))
    for sg in (1, -1): W.lathe('shell' if sg > 0 else 'glow', [(.040, 0), (.034, .020), (0, .027)] if q else [(.040, 0), (0, .026)], 9 if q else 4, None if sg > 0 else ry(180))
    return dict(K=K, H=H, screen=sign(tri(.52, 90) + [-.60, 0], tri(.52, -90) + [.60, 0]), pop=.06, moves=[('move', c, W)], tip=(c + [0, 0, .05], [0, 0, 1]), move=[['move', 'rotation', 'y', -.8, .8]], loose='propeller', word='a small steering wheel between two arrows, left and right')

def steery(q):
    K, H, W = Mesh(), Mesh(), Mesh(); neck(q, K, H, .030); c = O + [0, .032, 0]; X = .118; H.tube('dark', [[0, .02, .012], c + [0, .074, .012]], .0150, 6 if q else 3, (None, None), up=(0, 0, 1.))
    for sg in (-1, 1): H.slab('glow', soft(tri(.058, 0 if sg > 0 else 180), .013, 2) if q else tri(.056, 0 if sg > 0 else 180), .040, None, c + [0, sg * .090, .010])
    W.tube('metal', [[-X - .020, 0, 0], [X + .020, 0, 0]], .0190, 7 if q else 3, ('round' if q else 'flat', 'round' if q else 'flat'), up=(0, 0, 1.)); B = [(-X + .004, -.078), (X - .004, -.078), (X, .064), (-X, .064)]; W.pillow('shell', soft(B, .036, 3) if q else B, .052, .015, rx(-90))
    if q: W.slab('dark', bar((-.072, .044), (.072, .044), .014), .0550, rx(-90))      # a dark stripe across its front edge
    return dict(K=K, H=H, screen=sign(tri(.52, 0) + [0, .56], tri(.52, 180) + [0, -.56]), pop=.06, moves=[('move', c, W)], tip=(c + [0, 0, .08], [0, 0, 1]), move=[['move', 'rotation', 'x', -.55, .55]], loose='antenna', word='a fat paddle that tilts between two arrows, up and down')

ALL = dict(grab=grab, spring=spring, sun=sun, frost=frost, scan=scan, magnet=magnet, switch=switch, speed=speed, net=net, bubble=bubble, goo=goo, fan=fan, steerx=steerx, steery=steery)
