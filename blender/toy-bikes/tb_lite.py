"""The light bike for the rivals: the same shape, colours and places as tb_bike.py, about 800 triangles, every part still moves (wheels, cranks, pedals, fork).
Its wheels have painted spokes: every second point of the disc is darker, so one sees them turn without one more triangle.
blender -b --factory-startup -P tb_lite.py -- <out folder> [riders]  ->  lite-<rider>.glb, meshes named <node>_LITE"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tb_bike import *


def hose(name, zone, path, rad, sides, n, up=(0, 1, 0), flat=1., ends=True, **kw):
    """a fat hose with flat ends"""
    P = resample(dense(path, False), n); r = curve(rad) if isinstance(rad, list) else (lambda t: rad); R_ = []; up = np.array(up, float); a = np.arange(sides) / sides * 2 * np.pi + np.pi / sides
    for i in range(n + 1):
        d = P[min(i + 1, n)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); s = np.cross(up, d); s /= np.linalg.norm(s); u = np.cross(d, s); q = float(r(i / n)) / np.cos(np.pi / sides) ** .5; R_.append(P[i] + q * (np.cos(a)[:, None] * s + flat * np.sin(a)[:, None] * u))
    V, F = rings_to_mesh(R_, ends, ends); return Part(name, V, orient(V, F), zone, **kw)


def wheel():
    prof = [(.113, .040), (.160, .050), (.190, 0), (.160, -.050), (.113, -.040)]
    return [turn('tyre', 'T', prof, 12, node='wheel')] + [lathe('spin' + 'LR'[k < 0], 'S', [(.122, .0405), (0, .052)], (0, 0, 0), (k, 0, 0), 12, node='wheel') for k in (1, -1)]


def bike(who):
    P = [hose('down', 'M', [on(.31), (0, .058, .098), (0, -.040, .020), (0, -.112, -.052)], [(0, .043), (.25, .049), (.55, .045), (1, .037)], 5, 3), hose('top', 'M', [on(.322), (0, .137, .015), (0, .092, -.124)], [(0, .036), (.5, .029), (1, .032)], 4, 2, ends=False),
         hose('seat_tube', 'M', [BB, (0, .030, -.098), (0, .098, -.126)], .0285, 4, 1, ends=False), lathe('head', 'M', [(0, -.050), (.046, -.043), (.046, .043), (0, .050)], on(.304), UP, 7), lathe('bb', 'S', [(0, -.042), (.041, -.036), (.041, .036), (0, .042)], BB, (1, 0, 0), 5)]
    a = [tuple(AR + [ARM, 0, 0]), (ARM, -.055, -.283), (.073, .004, -.232), (.058, .042, -.172), (.027, .056, -.127), (0, .058, -.112)]
    p = hose('arm', 'M', both(a), [(0, .027), (.18, .026), (.5, .033), (.82, .026), (1, .027)], 4, 6, up=(0, .35, .94)); P.append(p)
    o = [(x, .2245 - 4.4 * x * x) for x in np.linspace(.054, -.054, 3)]; i = [(x, .2020 - 3.4 * x * x) for x in (-.050, .050)]; sec = np.array(o + i); F = []
    for t, k in [(34, .75), (62, 1), (90, 1), (118, 1), (149, .75)]: b = np.radians(t); d = np.array([0, np.sin(b), np.cos(b)]); F.append((AR + d * .2115, (1, 0, 0), d, k))
    P.append(sweep('guard', 'M', sec - [0, .2115], F)); b = np.radians(146); d = np.array([0, np.sin(b), np.cos(b)]); P.append(ball('lamp', 'A', AR + d * .2165, (.021, .021, .021), 4, 3))
    P.append(hose('post', 'S', [(0, .085, -.120), (0, .140, -.146)], .021, 4, 1, ends=False)); P.append(loft('saddle', 'A', -.262, -.074, .045, .040, [(-.262, .060), (-.20, .057), (-.14, .040), (-.074, .027)], [(-.262, .106), (-.16, .102), (-.074, .118)], [(-.262, .138), (-.16, .130), (-.074, .138)], [(-.262, .176), (-.225, .168), (-.18, .161), (-.13, .160), (-.074, .163)], 2.6, 2.8, m=3, n=1, n0=2, n1=1)); P.append(cover(2))
    y, zl, zr = GRIP[who]; zc = (zl + zr) / 2; sk = (zl - zr) / .362; kn = KNOB[who]; kw = dict(node='fork_bars'); leg = [(.0785, 0), (.0785, .06), (.078, .120), (.071, .180), (.047, .223), (0, .239)]
    P.append(hose('fork', 'S', both([tuple(on(d, x)) for x, d in leg]), [(0, .0255), (.36, .027), (.5, .034), (.64, .027), (1, .0255)], 4, 6, up=(0, .3386, .9409), **kw)); c = on(.386); P.append(lathe('stem', 'S', [(0, .335), (.037, .343), (.036, .358), (.026, .37), (0, .39)], AF, UP, 5, **kw))
    rise = y - c[1]; g = lambda x: (x, y, zc + sk * x)
    if rise < .03: half = [(0, c[1], c[2] + .004), (.040, c[1], c[2] + .004), (.085, (y + c[1]) / 2, (zc + c[2] + .004) / 2 + sk * .04), g(.110), g(.122)]
    else: w = min(rise, .16); half = [(0, c[1], c[2]), (.030, c[1] + .002, c[2]), (.048 + .1 * w, c[1] + .22 * rise, c[2] + .22 * (zc - c[2])), (.080 + .05 * w, c[1] + .74 * rise, c[2] + .74 * (zc - c[2])), (.105, y - .003, zc + sk * .105), g(.122)]
    path = [(-x, yy, (zz - 2 * sk * x) if (yy > y - .01 or (rise < .03 and x > .06)) else zz) for x, yy, zz in half[:0:-1]] + half; P.append(hose('bar', 'S', path, [(0, .0165), (.10, .0205), (.90, .0205), (1, .0165)], 4, 8 if rise > .03 else 5, ends=False, up=(0, .2, 1) if rise > .03 else (0, 1, 0), **kw))
    if rise > .12: e = c + np.array([0, .60 * rise, .60 * (zc - c[2])]); P.append(hose('cross', 'S', [e - [.076, 0, 0], e + [.076, 0, 0]], .0135, 4, 1, ends=False, **kw)); pad = e
    else: pad = np.array([0, c[1], c[2] + .003])
    P.append(lathe('pad', 'A', [(0, -.045), (.035, -.034), (.035, .034), (0, .045)], pad, (1, 0, 0), 5, **kw))
    for k in (1, -1): P.append(lathe('grip' + 'LR'[k < 0], 'A', [(0, .112), (.0205, .116), (.0205, kn - .004), (.0335, kn + .012), (0, kn + .036)], (0, y, zc), np.array([k, 0, sk]), 5, **kw))
    z0 = np.array([0, c[1] - .004, c[2] + .030]); ax = np.array([0, -.12, 1]); ax /= np.linalg.norm(ax); P.append(lathe('lampbody', 'S', [(0, 0), (.031, .012), (.034, .042), (0, .046)], z0, ax, 5, **kw))
    P += [p for p in crank(2) if p.name.startswith('crank')] + pedal(1, 2) + pedal(-1, 2)
    if who == 'rob': P += pegs(2)
    return P, wheel()


if __name__ == '__main__':
    import tb_build as TB
    COL = TB.colour

    def level(who, L):
        P, W = bike(who)
        for p in P + W: p.n = TB.normals(p)
        for p in P:
            if p.node == 'pegs': p.node = 'frame'
        TB.strip(P); K = TB.contact(P); out = {}
        for p, k in zip(P, K): out.setdefault(p.node, []).append((p, p.v, COL(p, k, SETS[who])))
        w = []
        for p, k in zip(W, TB.contact(W)):
            c = COL(p, k, SETS[who])
            if p.name.startswith('spin'):                                                         # (painted spokes: 6 light, 6 dark, the middle light)
                r = np.hypot(p.v[:, 1], p.v[:, 2]); a = np.floor(np.arctan2(p.v[:, 2], p.v[:, 1]) / (2 * np.pi / 12) + .01).astype(int) % 12; S = RAMP[SETS[who][1]] * 255; dk = RAMP['tyre'][0] * 255 * .55 + S[2] * .45; c = np.where((r > .05)[:, None], np.where((a % 2 == 0)[:, None], S[1], dk), S[1]).astype(np.uint8)
            w.append((p, p.v, c))
        out['wheel_front'] = out['wheel_rear'] = w; return out
    a = sys.argv[sys.argv.index('--') + 1:]; TB.OPEN = TB.OPEN + ('spinL', 'spinR'); TB.LEVELS, TB.TAG, TB.LAMP = (3,), {3: 'LITE'}, False; TB.level = level
    for who in a[1].split() if len(a) > 1 else GRIP:
        info = TB.write(who, f'{a[0]}/lite-{who}.glb'); print('LITE', who, sum(v[0] for k, v in info.items() if k.endswith('_LITE')), info, flush=True)
