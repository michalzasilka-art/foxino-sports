"""The chunky toy bike. bike(who, L) gives the parts for detail level L (0 close, 1 medium, 2 far); the places never change.
Axles, crank, pedal tops, saddle top and grips are exactly where the old bike has them (blender/mtb-bike/notes.md), so every old clip fits.
Zones: M main colour, S support (cream), A accent, T tyre, L lens. Nodes: frame, fork_bars, wheel, crank, pedal_L, pedal_R, pegs, HeadGlow."""
from tb_lib import *

AF, AR, BB = np.array([0, -.0992, .3067]), np.array([0, -.0987, -.3072]), np.array([0, -.1177, -.0675])      # front axle, rear axle, crank
UP = np.array([0, .9409, -.3386])                                                                            # the steering axis, from the front axle upwards
ARM = .0755; PED = .085; R = .190; GROUND = -.289
GRIP = {'foxino': (.3219, .1746, .1505), 'rob': (.5214, .1346, .1105), 'bear': (.2614, .2046, .1805), 'hare': (.4414, .1346, .1105)}   # y, z of the left and of the right grip at x 0.181
KNOB = {'foxino': .247, 'rob': .262, 'bear': .242, 'hare': .243}                                             # where the round end begins: outside the hand
on = lambda d, x=0, f=0: AF + UP * d + [x, 0, 0] + np.array([0, .3386, .9409]) * f                           # d along the steering axis, f forward of it
both = lambda p: p + [(-x, y, z) for x, y, z in p[-2::-1]]                                                   # a path that ends in the middle -> the whole U


def wheel(L):
    q = lambda *a: a[L]; P = []
    # the balloon tyre: 12 fat lugs; the lugs' tops are the old wheel's radius
    c, h, w, n = .1425, .0475, .049, q(7, 5, 5); a = np.linspace(2.32, -2.32, n); prof = [(c + h * np.cos(t), w * np.sign(np.sin(t)) * abs(np.sin(t)) ** .85) for t in a]; low = .0085; seg = q(36, 18, 10)
    lug = lambda i, k: -low * (i % 3 > 1) * (abs(a[k]) < 1.2) if L == 0 else (-low * .5 * (abs(a[k]) < 1.2))
    P.append(turn('tyre', 'T', prof, seg, lug, node='wheel'))
    rim = [(.119, .036), (.109, .043), (.095, .038), (.088, 0), (.095, -.038), (.109, -.043), (.119, -.036)]
    if L: rim = [(.119, .036), (.109, .043), (.089, .024), (.089, -.024), (.109, -.043), (.119, -.036)]
    if L == 2: rim = [(.118, .041), (.088, .028), (.088, -.028), (.118, -.041)]
    P.append(turn('rim', 'S', rim[::-1], q(24, 14, 10), node='wheel'))      # (a ring seen from its middle: the other way round)
    if L < 2:
        for k in range(5):
            t = 2 * np.pi * k / 5; d = np.array([0, np.cos(t), np.sin(t)]); s = np.array([0, -np.sin(t), np.cos(t)]); m = q(8, 6)
            sec = [(np.cos(b), np.sin(b)) for b in (np.arange(m) + .5) / m * 2 * np.pi]
            P.append(sweep(f'spoke{k}', 'S', sec, [(d * r, s * u, np.array([1, 0, 0]) * v, 1) for r, u, v in q([(.014, .017, .019), (.045, .0155, .016), (.094, .024, .019)], [(.014, .017, .019), (.094, .021, .018)])], caps=False, node='wheel'))
        P.append(turn('hub', 'S', [(.0002, .046), (.020, .045), (.030, .036), (.031, 0), (.030, -.036), (.020, -.045), (.0002, -.046)] if L == 0 else [(.0002, .045), (.030, .036), (.030, -.036), (.0002, -.045)], q(9, 6), node='wheel'))
    else: P.append(turn('disc', 'S', [(.0002, .034), (.095, .020)], 10, node='wheel')); P.append(turn('disc2', 'S', [(.095, -.020), (.0002, -.034)], 10, node='wheel'))
    return P


def frame(who, L):
    q = lambda *a: a[L]; P = []; s = q(10, 7, 4)
    # ---- one fat banana from the head to the crank, a thinner one to the saddle, and the seat tube
    P.append(tube('down', 'M', [on(.318), on(.262) + [0, -.012, -.020], (0, .058, .098), (0, -.040, .020), (0, -.112, -.052), BB], [(0, .043), (.25, .049), (.55, .045), (1, .037)], q(12, 8, 5), q(8, 5, 2)))
    P.append(tube('top', 'M', [on(.322), (0, .172, .115), (0, .137, .015), (0, .108, -.072), (0, .092, -.124)], [(0, .036), (.5, .029), (1, .032)], s, q(6, 3, 2)))
    P.append(tube('seat_tube', 'M', [BB, (0, -.045, -.080), (0, .030, -.098), (0, .098, -.126)], [(0, .036), (.5, .029), (1, .033)], s, q(4, 2, 1)))
    P.append(lathe('head', 'M', [(0, -.050), (.036, -.049), (.046, -.041), (.0475, -.030), (.0455, 0), (.0475, .030), (.046, .041), (.036, .049), (0, .050)] if L == 0 else [(0, -.049), (.045, -.043), (.045, .043), (0, .049)], on(.304), UP, q(14, 9, 6)))
    P.append(lathe('bb', 'S', [(0, -.0415), (.034, -.0405), (.043, -.034), (.0445, 0), (.043, .034), (.034, .0405), (0, .0415)] if L == 0 else [(0, -.041), (.043, -.034), (.043, .034), (0, .041)], BB, (1, 0, 0), q(14, 9, 6)))
    # ---- the swing arm: one U round the rear tyre
    a = [tuple(AR + [ARM, 0, 0]), (ARM, -.055, -.283), (.073, .004, -.232), (.058, .042, -.172), (.027, .056, -.127), (0, .058, -.112)]
    P.append(arm(both(a), q(8, 6, 4), q(20, 12, 6)))
    for k in (1, -1) if L < 2 else (): P.append(lathe('nut' + 'LR'[k < 0], 'A', [(.021, 0), (.0225, .010), (.017, .018), (0, .021)] if L == 0 else [(.022, 0), (.018, .017), (0, .020)], AR + [k * (ARM + .0135), 0, 0], (k, 0, 0), q(10, 6, 4)))
    # ---- the mudguard: a thick shell over the tyre with a round tail and a lamp
    m = q(6, 4, 3); o = [(x, .2245 - 4.4 * x * x) for x in np.linspace(.054, -.054, m + 1)]; i = [(x, .2020 - 3.4 * x * x) for x in np.linspace(-.050, .050, q(4, 3, 2))]; sec = np.array(o + i); mid = np.array([0, .2115]); F = []
    for t, k in q([(33, 0), (35, .75), (42, 1), (60, 1), (78, 1), (96, 1), (114, 1), (131, 1), (142, .96), (148, .74), (150.5, 0)], [(33, 0), (38, .92), (60, 1), (85, 1), (110, 1), (135, 1), (147, .82), (150.5, 0)], [(34, .9), (72, 1), (110, 1), (149, .8)]):
        b = np.radians(t); d = np.array([0, np.sin(b), np.cos(b)]); F.append((AR + d * mid[1], (1, 0, 0), d, k))
    P.append(sweep('guard', 'M', sec - mid, F))
    b = np.radians(146); d = np.array([0, np.sin(b), np.cos(b)]); t = np.array([0, np.cos(b), -np.sin(b)])
    if L < 2: P.append(ball('lamp', 'A', AR + d * .2150 + t * .004, (.021, .021, .021), q(10, 6), q(6, 4)))
    # ---- saddle: its top stays at y 0.161 where he sits
    P.append(tube('post', 'S', [(0, .085, -.120), (0, .140, -.146)], .021, q(8, 5, 4), 1))
    P.append(loft('saddle', 'A', -.262, -.074, .045, .040, [(-.262, .060), (-.20, .057), (-.14, .040), (-.074, .027)], [(-.262, .106), (-.16, .102), (-.074, .118)], [(-.262, .138), (-.16, .130), (-.074, .138)], [(-.262, .176), (-.225, .168), (-.18, .161), (-.13, .160), (-.074, .163)], 2.6, 2.8, m=q(8, 5, 3), n=q(4, 2, 1), n0=q(3, 2, 1), n1=q(2, 1, 1)))
    # ---- the chain cover, right side only: a flat round-ended box from the crank to the rear axle
    P.append(cover(L))
    return P


def arm(path, sides, n):
    """a fat hose, 26 % flatter from side to side"""
    p = tube('arm', 'M', path, [(0, .025), (.18, .0245), (.5, .033), (.82, .0245), (1, .025)], sides, n, flat=1.0, up=(0, .35, .94)); c = np.where(p.v[:, 0] > 0, 1, -1) * ARM; w = np.clip((np.abs(p.v[:, 0]) - .035) / .02, 0, 1)
    p.v[:, 0] = p.v[:, 0] * (1 - w) + w * (c + (p.v[:, 0] - c) * .76); return p


def cover(L):
    q = lambda *a: a[L]; A, B = BB[[2, 1]], AR[[2, 1]]; ra, rb = .053, .036; d = (B - A) / np.linalg.norm(B - A); f = np.arctan2(d[1], d[0]); k = np.arccos((ra - rb) / np.linalg.norm(B - A)); m0, m1 = q((10, 6), (6, 4), (4, 3))
    out = [A + ra * np.array([np.cos(t), np.sin(t)]) for t in f + np.linspace(k, 2 * np.pi - k, m0)] + [B + rb * np.array([np.cos(t), np.sin(t)]) for t in f + np.linspace(-k, k, m1)]; O = np.array(out); C = np.vstack([np.repeat(A[None], m0, 0), np.repeat(B[None], m1, 0)])
    R_ = []
    for x, s in q([(-.0435, .86), (-.0455, 1), (-.0525, 1), (-.0555, .92), (-.0565, .78)], [(-.0435, .95), (-.052, 1), (-.0565, .82)], [(-.044, 1), (-.0565, .9)]):
        Q = C + (O - C) * s; z = np.clip((A[0] - Q[:, 0]) / (A[0] - B[0]), 0, 1); R_.append(np.stack([np.full(len(Q), x) - .006 * z, Q[:, 1], Q[:, 0]], 1))
    V, F = rings_to_mesh(R_); return Part('cover', V, orient(V, F), 'S')


def fork_bars(who, L):
    q = lambda *a: a[L]; P = []; y, zl, zr = GRIP[who]; zc = (zl + zr) / 2; sk = (zl - zr) / .362; kn = KNOB[who]; kw = dict(node='fork_bars')
    # ---- the fork: one U over the front tyre
    leg = [(.0785, 0), (.0785, .06), (.078, .120), (.071, .180), (.047, .223), (0, .239)]; p = [tuple(on(d, x)) for x, d in leg]
    P.append(tube('fork', 'S', both(p), [(0, .0245), (.2, .0235), (.36, .026), (.5, .034), (.64, .026), (.8, .0235), (1, .0245)], q(8, 6, 4), q(18, 12, 6), up=UP * 0 + [0, .3386, .9409], **kw))
    for k in (1, -1) if L < 2 else (): P.append(lathe('nutF' + 'LR'[k < 0], 'A', [(.021, 0), (.0225, .010), (.017, .018), (0, .021)] if L == 0 else [(.022, 0), (.018, .017), (0, .020)], AF + [k * .0975, 0, 0], (k, 0, 0), q(10, 6, 4), **kw))
    # ---- stem and bars
    c = on(.386); P.append(lathe('stem', 'S', [(0, .335), (.034, .336), (.039, .344), (.037, .356), (.027, .368), (.026, .39), (0, .392)] if L == 0 else [(0, .337), (.037, .345), (.026, .366), (0, .39)], AF, UP, q(12, 7, 4), **kw))
    r = .0195; rise = y - c[1]; g = lambda x: (x, y, zc + sk * x)
    if rise < .03: half = [(0, c[1], c[2] + .004), (.040, c[1], c[2] + .004), (.085, (y + c[1]) / 2, (zc + c[2] + .004) / 2 + sk * .04), g(.110), g(.122)]
    else: w = min(rise, .16); half = [(0, c[1], c[2]), (.030, c[1] + .002, c[2]), (.048 + .1 * w, c[1] + .22 * rise, c[2] + .22 * (zc - c[2])), (.080 + .05 * w, c[1] + .74 * rise, c[2] + .74 * (zc - c[2])), (.105, y - .003, zc + sk * .105), g(.122)]
    path = half + [(-x, yy, zz - 2 * sk * x if yy > y - .01 or rise < .03 and x > .06 else zz) for x, yy, zz in half[1:]]; path = [(-x, yy, (zz - 2 * sk * x) if (yy > y - .01 or (rise < .03 and x > .06)) else zz) for x, yy, zz in half[:0:-1]] + half
    P.append(tube('bar', 'S', path, r, q(8, 5, 4), q(20 if rise > .03 else 12, 12, 6), **kw))
    if rise > .12:                                                                                           # (tall bars: a cross bar with a soft roll)
        e = c + np.array([0, .60 * rise, .60 * (zc - c[2])]); hw = .076; P.append(tube('cross', 'S', [e - [hw, 0, 0], e, e + [hw, 0, 0]], .0125, q(8, 5, 4), q(2, 1, 1), **kw)); pad = e
    else: pad = np.array([0, c[1], c[2] + .003])
    P.append(lathe('pad', 'A', [(0, -.046), (.026, -.045), (.035, -.036), (.037, 0), (.035, .036), (.026, .045), (0, .046)] if L == 0 else [(0, -.045), (.035, -.034), (.035, .034), (0, .045)], pad, (1, 0, 0), q(12, 7, 4), **kw))
    # ---- grips: 17.5 mm where the hands are, a soft ring inside, a big ball outside
    n = q(9, 6, 4); gp = [(0, .108), (.0225, .1085), (.0275, .112), (.029, .120), (.0265, .128), (.0178, .132), (.0178, kn - .008), (.026, kn - .002), (.0325, kn + .010), (.032, kn + .021), (.022, kn + .032), (0, kn + .036)]
    if L == 1: gp = [gp[i] for i in (0, 2, 3, 5, 6, 8, 9, 11)]
    if L == 2: gp = [(0, .110), (.027, .114), (.018, kn - .008), (.032, kn + .012), (0, kn + .035)]
    for k in (1, -1):
        d = np.array([k, 0, sk]); P.append(lathe('grip' + 'LR'[k < 0], 'A', [(a, b) for a, b in gp], (0, y, zc), d, n, **kw))
    # ---- the head lamp
    if L < 2:
        z0 = np.array([0, c[1] - .004, c[2] + .030]); ax = np.array([0, -.12, 1]); ax /= np.linalg.norm(ax)
        P.append(lathe('lampbody', 'S', [(0, 0), (.022, .002), (.031, .014), (.0355, .034), (.0335, .043), (.0285, .044), (.0265, .038)] if L == 0 else [(0, 0), (.030, .012), (.035, .040), (.027, .040)], z0, ax, q(13, 7), **kw))
        P.append(lathe('lens', 'L', [(.0275, .036), (.021, .044), (0, .048)] if L == 0 else [(.028, .038), (0, .047)], z0, ax, q(13, 7), **kw))
    return P


def crank(L):
    q = lambda *a: a[L]; P = []
    for k in (1, -1):                                                                                        # (left pedal behind, right pedal in front, as in the old rest pose)
        x = k * (.0685 if L < 2 else .071); e = BB + [x, 0, -k * PED]; sec = [(np.cos(b), np.sin(b)) for b in (np.arange(q(8, 5, 4)) + .5) / q(8, 5, 4) * 2 * np.pi]; F = []; u = np.array([0, 1, 0]); v = np.array([1, 0, 0]); o = np.array([0, 0, -k])
        for s, a, b in q([(-.024, 0, 0), (-.021, .013, .0045), (-.010, .0215, .0075), (.006, .0225, .008), (.045, .0165, .0078), (.078, .0165, .0078), (.095, .0135, .0065), (.1025, .007, .0035), (.104, 0, 0)], [(-.023, 0, 0), (-.012, .021, .0075), (.045, .017, .0078), (.092, .014, .007), (.103, 0, 0)], [(-.018, .018, .008), (.098, .014, .007)]): F.append((BB + [x, 0, 0] + o * s, u * a, v * b, 1 if a else 0))
        P.append(sweep('crank' + 'LR'[k < 0], 'S', sec, F, node='crank')); P.append(ball('cap' + 'LR'[k < 0], 'A', BB + [k * .0735, 0, 0], (.012, .0175, .0175), q(8, 5, 4), q(4, 3, 2), node='crank'))
    return P


def pedal(k, L):
    """top at y -0.1086 as before, thicker downwards; k 1 = left"""
    q = lambda *a: a[L]; c = BB + [k * .1105, 0, -k * PED]; hx, hz, yt, yb = .037 * (1.14 if L == 2 else 1), .041 * (1.14 if L == 2 else 1), -.1086, -.1345; n = q(10, 8, 4); sec = []
    for b in (np.arange(n) + .5) / n * 2 * np.pi: cs, sn = np.cos(b), np.sin(b); sec.append((np.sign(cs) * abs(cs) ** .42 * hx, np.sign(sn) * abs(sn) ** .42 * hz))
    F = [((c[0], y, c[2]), (1, 0, 0), (0, 0, 1), s) for y, s in q([(yb, .86), (yb + .006, .98), (yt - .007, 1), (yt - .0015, .95), (yt, .88)], [(yb, .88), (yb + .008, 1), (yt - .005, 1), (yt, .90)], [(yb, .95), (yt, .95)])]
    return [sweep('pedal' + 'LR'[k < 0], 'A', sec, F, node='pedal_' + 'LR'[k < 0])]


def pegs(L):
    """Rob's foot rest: his feet stand on it, top at y 0.032 as before"""
    q = lambda *a: a[L]; n = q(14, 10, 8); sec = []
    for b in (np.arange(n) + .5) / n * 2 * np.pi: cs, sn = np.cos(b), np.sin(b); sec.append((np.sign(cs) * abs(cs) ** .5 * .0172, np.sign(sn) * abs(sn) ** .5 * .037))
    F = [((x, .0147, .0185), (0, 1, 0), (0, 0, 1), s) for x, s in q([(-.108, .62), (-.105, .85), (-.098, 1), (0, 1), (.098, 1), (.105, .85), (.108, .62)], [(-.107, .75), (-.098, 1), (.098, 1), (.107, .75)], [(-.104, 1), (.104, 1)])]
    return [sweep('pegs', 'A', sec, F, node='pegs')]


def bike(who, L):
    P = frame(who, L) + fork_bars(who, L) + crank(L) + (pegs(L) if who == 'rob' else []) + pedal(1, L) + pedal(-1, L)
    return P, wheel(L)


if __name__ == '__main__':
    for w in GRIP:
        for L in range(3):
            P, W = bike(w, L); t = {}
            for p in P + W + W: t[p.node] = t.get(p.node, 0) + p.tris()
            print(w, L, sum(t.values()), t, {p.name: p.tris() for p in P + W} if w == 'rob' else '')
