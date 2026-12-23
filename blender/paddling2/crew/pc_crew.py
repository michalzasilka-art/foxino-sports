"""The paddling crews: python pc_crew.py <out.glb> [names]   (numpy only; LOOK=<png> draws a sheet)
Everybody sits on the origin, arms straight out, fists round a shaft that runs up through the hand bone. About 900 triangles each."""
import os, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from pc_lib import *
import pc_look as K

_W = dict(white='FFFDF6', pupil='181024', shine='FFFFFF', tongue='FF7C8E', teeth='FFFFFF', gold='FFC22E', refl='F4F1FF')
PAL = dict(
    fox=dict(fur='7B3FD6', fur2='6230B8', mid='FF8A1E', light='FFE3CC', inner='FF9A5C', nose='2A1838', white='FFFDF6', iris='22A866', pupil='181024', shine='FFFFFF', brow='3A1C78', mouth='7A1230', tongue='FF7C8E', teeth='FFFFFF', hair='FF8A1E', hair2='F26A12',
             coat='FF8420', coat2='E8640E', belt='33254F', refl='F4F1FF', buckle='5A4A80', band='6A2FD0', band2='FFFFFF', shirt='FFF1DC', hem='FFC22E', hand='8B52E2', pants='FFFFFF', pants2='6A2FD0', shoe='FFFFFF', sole='FF8420', gold='FFC22E'),
    bear=dict(_W, fur='9A5A34', fur2='7A4426', light='F0CFA0', inner='F2A98C', nose='2E1A22', iris='A8642C', brow='4A2618', mouth='7A1230', hair='7E4828', coat='F2413F', coat2='C9302F', belt='4A2038', buckle='6A4A62', band='B22F4A', band2='FFD98A', shirt='FFD98A', hem='B22F4A', hand='B06C42', pants='FFF4E4', pants2='B22F4A', shoe='FFFFFF', sole='B22F4A'),
    hare=dict(_W, fur='D6CBCB', fur2='A4928C', light='FFF8F0', inner='FFA9B4', nose='F0647C', iris='2F86D8', brow='7E6A66', mouth='7A1230', hair='A4928C', coat='34B463', coat2='23904B', belt='1B4A40', buckle='5A7A70', band='1F7D55', band2='FFE07A', shirt='FFE07A', hem='1F7D55', hand='F0E8E4', pants='FFFDF2', pants2='1F7D55', shoe='FFFFFF', sole='1F7D55'),
    rob=dict(_W, fur='E9F3FC', fur2='B9CCE2', light='F6FAFF', inner='9FE4FF', nose='3F8FD0', iris='BFF6FF', glow='BFF6FF', screen='141A3C', frame='FFFFFF', joint='A9B4DC', trim='3FA4EA', brow='3F6FA8', mouth='141A3C', hair='9FE4FF', coat='6CC4F2', coat2='3F9FDC', belt='34408F', panel='4FAEE6', warm='FFA63A', heart='F2485E', buckle='7C98C4', band='34408F', refl='FFFFFF', shirt='E9F3FC', hem='3FA4EA', hand='3FA4EA', pants='E9F3FC', pants2='34408F', shoe='6CC4F2', sole='34408F'),
    owl=dict(_W, fur='3A4BB8', fur2='24308A', mid='AEBBE8', light='E6ECFA', inner='8FA0E0', nose='FFC22E', iris='FFB31E', brow='1C2670', mouth='7A1230', hair='24308A', coat='DFE8FA', coat2='B4C2E2', belt='161D56', buckle='6A78B0', band='161D56', band2='DFE8FA', refl='FFC22E', shirt='2F3FA8', hem='DFE8FA', hand='4C5ECB', pants='DFE8FA', pants2='2F3FA8', shoe='FFFFFF', sole='161D56'),
)
TORSO = between(1, [(.04, 'Hips'), (.20, 'Spine'), (.36, 'Chest')])


TEN = np.array([0, 30, 62, 112, 152, 180, 208, 248, 298, 330.])


def torso(k, wide=1., deep=1., n=10, clips=((.196, .034),)):
    """the life jacket: a thick vest with a belt and a bright stripe all round, two buckles in front, the collar of the shirt"""
    a = np.radians(TEN)
    def rg(y, rx, rz, z=0., p=2.5): c, s = np.cos(a), np.sin(a); q = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p); return np.stack([s * q * rx * wide, np.full(n, y), c * q * rz * deep + z], 1)
    # wide shoulders, a narrower waist, a hem that stands off a little; under it the shorts, in one colour with the thighs (no torn edge where the leg comes out)
    up = lambda q, d: q + np.stack([0 * a, d * np.clip(np.cos(a), 0, 1), 0 * a], 1)          # (he sits: in front the vest rides up over the thighs)
    R = [up(rg(.112, .150, .122), .066), up(rg(.086, .178, .148), .066), up(rg(.135, .167, .138), .050), up(rg(.170, .166, .138), .042), rg(.345, .200, .152), rg(.402, .212, .152, .0, 2.7), rg(.520, .200, .128, -.006, 2.8), rg(.568, .150, .108, -.006, 2.6), rg(.600, .102, .094, -.004)]
    C = ['coat2', 'coat2', 'belt', 'coat', 'refl', 'coat', 'coat2', 'coat2']; P = [loft('vest', R, lambda i, j: 'coat2' if j in (2, 7) and C[i] == 'coat' else C[i], TORSO, deg=62).out(),
        loft('shorts', [rg(.004, .126, .100), rg(.040, .164, .134), rg(.095, .162, .133), up(rg(.150, .146, .118), .050)], 'pants', 'Hips', deg=80, caps=((0, .002, 0), None)).out()]
    for _ in (0,):
        for y, h in clips:
            z = .150 * deep; v = [[-.050, y - h, z], [.050, y - h, z], [.050, y + h, z], [-.050, y + h, z], [-.038, y - h * .7, z + .020], [.038, y - h * .7, z + .020], [.038, y + h * .7, z + .020], [-.038, y + h * .7, z + .020]]
            P.append(Part('buckle', v, [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)], 'buckle', TORSO, deg=30))
    return P


def neck(k, shirt='shirt', fur='fur', r=.080):
    """the shirt's collar comes out of the vest, the neck out of the collar"""
    w = between(1, [(.575, 'Chest'), (.625, 'Neck'), (.68, 'Head')]); a = np.radians(TEN); rg = lambda y, x, z: np.stack([np.sin(a) * x, np.full(10, y), np.cos(a) * z - .004], 1); return [loft('neck', [rg(.585, .098, .090), rg(.640, .108, .102), rg(.632, r, r * .95)], [shirt, 'hem'], w, deg=50).out((0, .5, 0)), loft('neck', [rg(.600, r * .96, r * .93)[::2], rg(.715, r * .92, r * .88)[::2]], fur, w).out()]


def arm(k, r=1., sleeve='shirt', trim='hem', fur='fur', hand='hand', n=5):
    """his left arm along +x with the fist; the shoulder is a ball round the bone, so it can turn any way"""
    y = .51; w = between(0, [(.40, 'ArmL'), (.47, 'ForeL')]); W = lambda P: [(('ArmL', 'ForeL', float(np.clip((x - .415) / .11, 0, 1)))) if x < .56 else ('ForeL', 'ForeL', 0.) for x in np.asarray(P)[:, 0]]
    rg = lambda x, q: ring((x, y, 0), q * r, n, (1, 0, 0), (0, 1, 0), 0)
    A = loft('arm', [rg(.128, .062), rg(.186, .086), rg(.262, .082), rg(.286, .061), rg(.425, .054), rg(.505, .052), rg(.700, .046)], [sleeve, sleeve, trim, fur, fur, fur], W, deg=60, caps=((.100, y, 0), None)).out()
    # the fist: thumb side up, four fingers from the front round the shaft
    c = np.array([.752, y, 0]); h = .064 * r; O = [(-.058, -.046), (-.056, .050), (.010, .066), (.060, .036), (.060, -.036), (.010, -.062)]
    def hr(dy, q): return np.array([c + [a * q * r, dy, b * q * r] for a, b in O])
    H = loft('hand', [hr(-h * .92, .74), hr(-h * .50, 1.), hr(h * .50, 1.02), hr(h * .94, .78)], hand, 'HandL', deg=70, caps=(c + [0, -h, 0], c + [0, h, 0])).out()
    T = tube('thumb', [c + [-.034, h * .50, .046 * r + .0015 * (r > 1)], c + [.012, h * .98, .058 * r]], [.022 * r, .024 * r], 4, hand, 'HandL', tip=c + [.060, h * .80, .022], start=45); out = [A, H, T]
    return out + [p.mirror(p.name) for p in out]


def legs(k, top='pants', shin='fur', shoe='shoe', sole='sole'):
    f = lambda p: 'Hips'; L = [tube('leg', [(.074, .078, .04), (.112, .112, .300), (.118, .060, .372), (.112, -.130, .430)], [.074, .078, .068, .046], 6, [top, 'pants2', shin], 'Hips', up=(0, 1, .3), deg=70)]
    v = [[.066, -.218, .385], [.158, -.218, .385], [.166, -.218, .600], [.062, -.218, .600], [.070, -.120, .385], [.154, -.120, .385], [.160, -.150, .580], [.068, -.150, .580], [.112, -.180, .640]]
    L.append(Part('shoe', v, [(4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (3, 7, 4), (3, 4, 0), (7, 8, 6), (2, 6, 8), (3, 8, 7), (3, 2, 8), (0, 1, 2), (0, 2, 3)], [shoe] * 11 + [sole] * 3, 'Hips', deg=50).solid())
    return L + [p.mirror(p.name) for p in L]


AZ = [0, 15, 34, 60, 98, 138, 180, -138, -98, -60, -34, -15]


def face(S, k, eye=(.080, .890), size=(.043, .058), iris=(.030, .040), look=(-.006, -.004), out_=.34, brow=None, mouth=None, nose=None, open_=1.):
    """eyes (white, iris, pupil, light), brows, mouth and nose, all laid on the skin of the head"""
    P = []; c = np.array([eye[0], eye[1], .3]); d = unit(np.array([out_, .06, 1.])); lim = (.004 - eye[0] - S.hit(c[None], d)[0] * d[0]) / d[2]; W = [(max(x, lim), y) for x, y in oval(*size, 8, 22.5)]          # (never over the middle of the face)
    P.append(disc(S, c, d, W, 'white', .0035, name='eye', dome=.004)); u = np.array([look[0], look[1], 0]); P.append(disc(S, c + u, d, oval(*iris, 8, 0), 'iris', .003, name='eye')); P.append(disc(S, c + u + [0, -.001, 0], d, oval(iris[0] * .60, iris[1] * .62, 6), 'pupil', .003, name='eye')); P.append(disc(S, c + u + [.010, .014, 0], d, oval(.0105, .0125, 4), 'shine', .003, name='eye'))
    if brow: x0, y0, x1, y1, h, lift = brow; H = [(-x0, y0 - h * .5), (0, (y0 + y1) / 2 - h * .30), (x1, y1 - h * .15), (x1, y1 + h * .25), (0, (y0 + y1) / 2 + h * .75), (-x0, y0 + h * .5)]; P.append(disc(S, c, d, H, 'brow', lift, name='brow', mid=(0, (y0 + y1) / 2 + h * .2)))
    P += [p.mirror(p.name) for p in P]
    return P


def mouth(S, y, w, h, z=.3, d=(0, -.12, 1), smile=.35, teeth=.30, tongue=True):
    """an open, laughing mouth: the upper edge curved, teeth above, tongue below"""
    d = unit(np.array(d, float)); X = np.array([-1, -.55, 0, .55, 1.]); up = [(x * w, smile * h * (x * x - .35)) for x in X]; lo = [(w * .74, -h * .52), (w * .30, -h * .95), (-w * .30, -h * .95), (-w * .74, -h * .52)]; c = (0, y, z)
    P = [disc(S, c, d, up + lo, 'mouth', .0035, name='mouth', mid=(0, -h * .3))]
    if tongue: P.append(disc(S, c, d, [(w * .55, -h * .62), (w * .26, -h * .90), (-w * .26, -h * .90), (-w * .55, -h * .62), (0, -h * .42)], 'tongue', .003, name='mouth', mid=(0, -h * .68)))
    if teeth: q = [(x * w * .90, smile * h * (x * x - .35) - .002) for x in X]; P.append(disc(S, c, d, q + [(w * .72, smile * h * .2 - h * teeth), (0, -smile * h * .35 - h * teeth), (-w * .72, smile * h * .2 - h * teeth)], 'teeth', .003, name='mouth', mid=(0, -smile * h * .35 - h * teeth * .5)))
    return P


def nose(S, y, r, d=(0, .25, 1), n=6, col='nose'):
    """the tip of the nose at the height y, half sunk into the skin"""
    d = unit(np.array(d, float)); c = np.array([0, y, .3]); c = c + d * (S.hit(c[None], d)[0] + r[2] * .15); u = unit(np.array([0, 1., 0]) - d * d[1]); x = np.cross(u, d); a = np.radians(np.arange(n) * 360 / n); R0 = c + (np.sin(a) * r[0])[:, None] * x + (np.cos(a) * r[1])[:, None] * u - d * r[2] * .9; R1 = c + (np.sin(a) * r[0] * .82)[:, None] * x + (np.cos(a) * r[1] * .82)[:, None] * u + d * r[2] * .45
    return [loft('nose', [R0, R1], col, 'Head', caps=(None, c + d * r[2])).out(c - d * r[2])]


def band(B, el, up=.013, cols=('band', 'band2', 'band'), tilt=0., n=12, name='band'):
    a = np.radians(AZ); R = []
    for e, u in zip((el[0] - 1, el[1], el[2], el[3] + 1), (-.005, up, up, -.005)): t = np.radians(e + tilt * np.cos(a)); R.append(B.at(np.stack([np.sin(a) * np.cos(t), np.sin(t), np.cos(a) * np.cos(t)], 1), up=u))
    return loft(name, R, list(cols), 'Head', deg=48).out(B.c)


def ear(c, tip, r, col, inn, bend=(0, 0, 0), name='ear', depth=.42, face_=(0, 0, 1), rim=.70, back=None):
    """a pointed ear: a full shell behind, a hollow front with a rim; c = foot, tip = its end, r = half width"""
    c, t = np.array(c, float), np.array(tip, float); ax = unit(t - c); f = np.array(face_, float); f = unit(f - ax * (f @ ax)); s = np.cross(ax, f); bend = np.array(bend, float); o = lambda k, w, y: c + (t - c) * k + bend * np.sin(np.pi * k) + s * w * r + f * y * r
    V = [o(0, -1, 0), o(0, -.55, -depth * 1.5), o(0, .55, -depth * 1.5), o(0, 1, 0), o(.48, -.86, 0), o(.46, 0, -depth * 1.25), o(.48, .86, 0), t, o(.02, -rim, .10), o(.02, rim, .10), o(.46, -.86 * rim, .10), o(.46, .86 * rim, .10), t - (t - c) * .13 + f * r * .06, o(.16, 0, -.34)]
    F = [(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 6, 5), (2, 3, 6), (4, 5, 7), (5, 6, 7)]; n1 = len(F) + 6; F += [(0, 4, 10), (0, 10, 8), (4, 7, 12), (4, 12, 10), (6, 3, 9), (6, 9, 11), (7, 6, 11), (7, 11, 12)]; n1 = len(F); F += [(8, 10, 13), (10, 12, 13), (12, 11, 13), (11, 9, 13)]
    q = Part(name, V, F, [col] * n1 + [inn] * 4, 'Head', deg=66); mid = o(.28, 0, -.42)
    for x, g in enumerate(q.f): m = np.cross(q.v[g[1]] - q.v[g[0]], q.v[g[2]] - q.v[g[0]]); q.f[x] = g if (m @ (q.v[g].mean(0) - mid) if x < 7 else m @ f) > 0 else g[::-1]
    return q


def moved(P, d):
    """the head as a whole a little lower or higher"""
    for p in P: p.v = p.v + d; p.nrm = (lambda q, f=p.nrm: f(q - d)) if p.nrm else None
    return P


def lock(a, m, t, r0, r1, col='hair', n=4, up=(0, 0, 1), start=0.): a, m, t = (np.array(q, float) for q in (a, m, t)); return tube('hair', [a, m], [r0, r1], n, col, 'Head', tip=t, root=a - (m - a) * .35, up=up, start=start)


def peak(B, el, az, reach, drop, col, up=.012, thick=.006, name='peak'):
    """the peak of a cap: grows out of the band in front"""
    a = np.radians(az); I = B.at(np.stack([np.sin(a) * np.cos(np.radians(el)), np.full(len(a), np.sin(np.radians(el))), np.cos(a) * np.cos(np.radians(el))], 1), up=up - .006); c = np.cos(a / np.abs(a).max() * np.pi / 2); O = I + np.stack([np.sin(a) * reach * .25, -drop * c, reach * c * np.ones(len(a))], 1); O[0], O[-1] = I[0], I[-1]; n = len(a)
    V = np.vstack([I + [0, thick, 0], O, I - [0, thick, 0]]); F = []
    for i in range(n - 1): F += [(i, n + i, n + i + 1), (i, n + i + 1, i + 1), (2 * n + i, n + i + 1, n + i), (2 * n + i, 2 * n + i + 1, n + i + 1)]
    F = [f for f in F if len({tuple(np.round(V[q], 6)) for q in f}) == 3]; q = Part(name, V, F, col, 'Head', deg=40); m = np.cross(V[n + 1] - V[1], V[n + 2] - V[1])[1]; return q if m > 0 else q.flip()


def fox_head(drum):
    B = Blob((0, .87, 0), [(ell((0, .905, -.012), (.208, .190, .192)), 0), (ell((0, .770, .020), (.150, .105, .145)), .07), (ell((.138, .785, .004), (.105, .062, .085), turn('z', 30)), .05), (ell((-.138, .785, .004), (.105, .062, .085), turn('z', -30)), .05), (ell((0, .782, .165), (.082, .062, .125), turn('x', 8)), .05)] + ([(ell((0, .742, .110), (.080, .062, .115), turn('x', 20)), .04)] if drum else [(ell((0, .757, .128), (.084, .056, .118), turn('x', 10)), .04)]))
    light = lambda p: np.where(p[:, 2] > .0, .806 + .10 * np.clip(np.abs(p[:, 0]) - .05, 0, .06) - .55 * np.clip(np.abs(p[:, 0]) - .11, 0, 1) - .25 * np.clip(.05 - np.abs(p[:, 0]), 0, 1) - p[:, 1], -.05)
    blaze = lambda p: np.where(p[:, 2] > 0, .020 + .34 * np.clip(p[:, 1] - .82, 0, .2) - np.abs(p[:, 0]), -.05); top = lambda p: p[:, 1] - 1.012; return B, light, blaze, top


def fox(who, pal='fox'):
    k = PAL[pal]; girl, drum = who == 'b', who == 'd'; body = torso(k, clips=((.196, .034), (.282, .022)) if drum else ((.196, .034),)) + neck(k) + arm(k) + legs(k); P = []
    B, light, blaze, top = fox_head(drum); row = [-62, -38, -21, -5, 11, 26, 44, 66]; bd = (26, 30, 40, 44)
    P.append(ball(B, AZ, row, 'fur', [(blaze, 'mid'), (light, 'light')] + ([(top, 'hair')] if girl else []), skip=() if drum else (5,)))
    S = Skin(B, P[-1]); P += face(S, k, eye=(.090, .893), size=(.046, .060), iris=(.032, .043), look=(-.008, -.004), brow=(.036, .046, .048, .064, .017, .005) if who == 'a' else (.030, .080, .040, .074, .014, .006) if girl else (.036, .084, .040, .080, .018, .006))
    P += nose(S, .815, (.028, .021, .022)); P += mouth(S, .772, .066, .088, d=(0, -.16, 1), teeth=.24, smile=.26) if drum else mouth(S, .764, .050, .050, d=(0, -.08, 1))
    E = ear((.130, 1.015, -.035), (.222, 1.310, -.040), .088, 'fur', 'inner', bend=(-.016, 0, -.006), face_=(.25, 0, 1)); P += [E, E.mirror('ear')]
    if who == 'a':
        P.append(band(B, bd)); P += [lock(*q, .058, .052) for q in ([(.075, 1.035, .105), (.005, 1.125, .110), (-.105, 1.120, .055)], [(.090, 1.050, .030), (.030, 1.165, .010), (-.085, 1.180, -.055)], [(-.030, 1.035, .120), (-.110, 1.085, .085), (-.180, 1.040, .020)], [(.030, 1.060, -.060), (.0, 1.140, -.130), (-.030, 1.075, -.245)])]
    if girl:
        P.append(band(B, bd, cols=('white', 'band', 'white'))); P.append(peak(B, 28.5, [-66, -44, -22, 0, 22, 44, 66], .115, .030, 'white', up=.014)); P.append(lock((.050, 1.050, .110), (-.020, 1.120, .100), (-.120, 1.060, .080), .050, .044))
        P += [tube('tie', [(0, 1.030, -.150), (0, 1.050, -.206)], [.036, .040], 6, 'band', 'Head', up=(0, 1, 0), root=(0, 1.02, -.13), tip=(0, 1.054, -.216)), tube('hair', [(0, 1.046, -.200), (-.006, 1.052, -.250), (-.016, .975, -.284), (-.006, .880, -.272)], [.026, .046, .050, .036], 5, 'hair', 'Head', up=(1, 0, 0), tip=(.036, .785, -.300)), tube('hair', [(.016, 1.030, -.236), (.050, .965, -.262)], [.026, .030], 4, 'hair2', 'Head', up=(1, 0, 0), tip=(.082, .872, -.262))]          # (a thin tail that lies on the head, bends and flicks out at the end; a second strand beside it)
    if drum: P += cap(k, (0, 1.075, .010), .098); P.append(lock((.030, 1.020, .130), (-.020, 1.055, .150), (-.095, 1.010, .150), .040, .034))
    return body + moved(P, np.array([0, -.030, 0]))


def cap(k, c, r, lean=(-10, 0, 9), crown='white', band_='band', peak_='belt', badge='gold'):
    """a small captain's cap that sits askew on the crown of the head"""
    R = turn('z', lean[2]) @ turn('x', lean[0]); c = np.array(c, float); o = lambda x, y, z: c + R @ np.array([x, y, z]); a = np.radians(np.arange(10) * 36.); rg = lambda y, q, dz=0.: np.array([o(np.sin(t) * q * r, y, np.cos(t) * q * r + dz) for t in a])
    P = [loft('cap', [rg(-.030, .96), rg(.030, 1.0), rg(.034, 1.05), rg(.068, 1.36, .006)], [band_, badge, crown], 'Head', deg=50, caps=(None, o(0, .094, .004))).out(c)]
    b = np.radians([-72, -36, 0, 36, 72]); I = np.array([o(np.sin(t) * r * .98, -.012, np.cos(t) * r * .98) for t in b]); O = np.array([o(np.sin(t) * r * 1.05, -.030, np.cos(t) * r * 1.0 + .070 * np.cos(t * 1.2)) for t in b]); O[0], O[-1] = I[0], I[-1]; V = np.vstack([I + R @ [0, .009, 0], O, I - R @ [0, .009, 0]]); F = []
    for i in range(4): F += [(i, 5 + i, 6 + i), (i, 6 + i, i + 1), (10 + i, 6 + i, 5 + i), (10 + i, 11 + i, 6 + i)]
    q = Part('cap', V, F, peak_, 'Head', deg=40); m = np.cross(V[6] - V[1], V[7] - V[1])[1]; P.append(q if m > 0 else q.flip()); h = [o(x, y, r * 1.02 + .004) for x, y in oval(.020, .022, 6)]; h.append(o(0, .002, r * 1.02 + .013)); P.append(Part('cap', h, [(6, i, (i + 1) % 6) for i in range(6)], badge, 'Head', deg=80).out(c)); return P


FAZ = [0, 28, 78, 135, 180, -135, -78, -28]


def far(k, B, dy, spec):
    """the same figure from 20 m on: about 260 triangles, the same bones. spec: rows of the head's net, colour cuts, ears, more parts"""
    a = np.radians(np.arange(6) * 60. + 30); rg = lambda y, x, z: np.stack([np.sin(a) * x * 1.08, np.full(6, y), np.cos(a) * z * 1.12], 1)
    P = [loft('vest', [rg(.010, .146, .116), rg(.090, .162, .132), rg(.330, .192, .148), rg(.405, .206, .150), rg(.590, .124, .100), rg(.690, .080, .074)], ['pants', 'coat', 'refl', 'coat', 'shirt'], between(1, [(.04, 'Hips'), (.20, 'Spine'), (.36, 'Chest'), (.60, 'Chest'), (.68, 'Neck')]), deg=70, caps=((0, .004, 0), None)).out()]
    W = lambda Q: [('ArmL', 'ForeL', float(np.clip((x - .40) / .13, 0, 1))) if x < .60 else ('HandL', 'HandL', 0.) if x > .69 else ('ForeL', 'ForeL', 0.) for x in np.asarray(Q)[:, 0]]; r4 = lambda x, q: ring((x, .51, 0), q, 4, (1, 0, 0), (0, 1, 0), 45)
    A = loft('arm', [r4(.130, .080), r4(.280, .086), r4(.470, .062), r4(.690, .054)], ['shirt', 'fur', 'fur'], W, deg=80).out(); H = loft('hand', [r4(.690, .066), r4(.790, .086)], 'hand', 'HandL', deg=80, caps=((.66, .51, 0), (.822, .51, 0))).out(); P += [A, A.mirror('arm'), H, H.mirror('hand')]
    L = tube('leg', [(.085, .080, .03), (.114, .100, .335), (.112, -.215, .470)], [.094, .082, .072], 3, ['pants', 'fur'], 'Hips', up=(0, 1, .3), tip=(.112, -.215, .56), deg=80); P += [L, L.mirror('leg')]; Q = [ball(B, spec.get('az', FAZ), spec['rows'], 'fur', spec['cuts'])]; S = Skin(B, Q[0]); flat = spec.get('flat')
    if spec.get('band'):                                                                        # (the headband is a strip of the head's own net: no slit over or under it)
        lo, hi, col = spec['band']; m = Q[0].v[Q[0].f].mean(1) - B.c; e = np.degrees(np.arctan2(m[:, 1], np.hypot(m[:, 0], m[:, 2]))); Q[0].col = [col if lo < x < hi else c for x, c in zip(e, Q[0].col)]
    if spec.get('screen'): x, y, rx, ry = spec['screen']; Q.append(disc(S, (x, y, .3), (0, 0, 1), [(rx, ry * .6), (rx * .8, ry), (-rx * .8, ry), (-rx, ry * .6), (-rx, -ry * .6), (-rx * .8, -ry), (rx * .8, -ry), (rx, -ry * .6)], 'screen', spec.get('lift', .008), name='screen'))
    for sg in (1, -1):
        e = spec['eye']; d = unit(np.array([0 if flat else .34 * sg, 0 if flat else .06, 1.])); c = np.array([e[0] * sg, e[1], .3])
        if flat: Q.append(disc(S, c, d, oval(e[2], e[3], 6, 0), 'iris', spec.get('lift', .008), name='eye')); continue
        q = disc(S, c, d, oval(e[2], e[3], 4, 0), 'white', .008, name='eye'); q2 = disc(S, c - [.008 * sg, .002, 0], d, oval(e[2] * .66, e[3] * .70, 4, 0), spec.get('look', 'pupil'), .008, name='eye'); Q += [two(q), two(q2)]
    for c, t, r, col, inn in spec['ears']: Q += [dart(c, t, r, col, inn), dart(np.array(c) * [-1, 1, 1], np.array(t) * [-1, 1, 1], r, col, inn)]
    Q.append(disc(S, (0, spec['mouth'][0], .3), (0, -.15, 1), [(-spec['mouth'][1], spec['mouth'][2] * .55), (0, -spec['mouth'][2] * .15), (spec['mouth'][1], spec['mouth'][2] * .55), (spec['mouth'][1] * .55, -spec['mouth'][2]), (-spec['mouth'][1] * .55, -spec['mouth'][2])] if flat else [(-spec['mouth'][1], spec['mouth'][2] * .25), (spec['mouth'][1], spec['mouth'][2] * .25), (0, -spec['mouth'][2])], spec.get('mouthcol', 'mouth'), spec.get('lift', .008), name='mouth', mid=(0, -spec['mouth'][2] * (.6 if flat else .1)))) if spec.get('mouth') else None
    return P + moved(Q + spec['more'], np.array([0, dy, 0]))


def two(p):
    """a square of two triangles instead of four round a middle point"""
    m = np.cross(p.v[1] - p.v[0], p.v[2] - p.v[0]); o = np.cross(p.v[p.f[0][1]] - p.v[p.f[0][0]], p.v[p.f[0][2]] - p.v[p.f[0][0]]); return Part(p.name, p.v[:4], [(0, 1, 2), (0, 2, 3)] if m @ o > 0 else [(0, 2, 1), (0, 3, 2)], p.col[0], p.w, nrm=p.nrm)


def dart(c, t, r, col, inn, face_=(.0, 0, 1), depth=.55):
    """a far ear: four triangles"""
    c, t = np.array(c, float), np.array(t, float); ax = unit(t - c); f = unit(np.array(face_, float)); f = unit(f - ax * (f @ ax)); s = np.cross(ax, f); V = [c - s * r, c + s * r, c - f * r * depth, t]; q = Part('ear', V, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [inn, col, col], 'Head', deg=60); return q.out(np.mean(V, 0))


def fox_far(who):
    k = PAL['fox']; Y = -.030; B, light, blaze, top = fox_head(who == 'd'); more = []
    cuts = [(blaze, 'mid'), (light, 'light')]
    if who == 'a': more = [lock((.080, 1.020, .090), (-.010, 1.150, .060), (-.150, 1.110, -.030), .085, .070), lock((.020, 1.050, -.060), (.0, 1.130, -.130), (-.030, 1.075, -.240), .060, .055)]
    if who == 'b': more = [tube('hair', [(0, 1.030, -.150), (0, 1.050, -.250), (-.010, .960, -.290)], [.030, .050, .052], 4, 'hair', 'Head', up=(1, 0, 0), tip=(.036, .790, -.300)), two(Part('peak', [(-.17, .985, .10), (.17, .985, .10), (.10, .955, .290), (-.10, .955, .290), (0, .97, .2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'white', 'Head'))]; q = more[-1]; q = q if np.cross(q.v[1] - q.v[0], q.v[2] - q.v[0])[1] > 0 else q.flip(); more[-1] = q; more.append(Part('peak', q.v - [0, .004, 0], q.f[:, ::-1], 'white', 'Head')); cuts += [(top, 'hair')]
    if who == 'd': o = lambda y, r: ring((0, y, .010), r, 6, (0, 1, 0), (0, 0, 1)); more = [loft('cap', [o(1.050, .092), o(1.105, .100), o(1.142, .136)], ['band', 'white'], 'Head', deg=50, caps=(None, (0, 1.165, .010))).out()]
    return far(k, B, Y, dict(rows=[-48, -8, 26, 58] if who == 'd' else [-48, -8, 27, 40, 64], band=None if who == 'd' else (27, 40, 'band2' if who == 'a' else 'white'), cuts=cuts, mouth=(.765, .056, .064 if who == 'd' else .044), eye=(.090, .893, .046, .062), look='iris', ears=[((.130, 1.000, -.035), (.222, 1.310, -.040), .088, 'fur', 'innerf')], more=more))


# ---- bears: broad heads, round ears, short snout
def bear_head():
    B = Blob((0, .87, 0), [(ell((0, .890, -.010), (.226, .196, .196)), 0), (ell((0, .775, .015), (.180, .100, .150)), .07), (ell((.140, .790, .020), (.090, .070, .095)), .05), (ell((-.140, .790, .020), (.090, .070, .095)), .05), (ell((0, .800, .165), (.100, .078, .098)), .035)])
    snout = lambda p: np.where(p[:, 2] > .08, .102 - np.hypot(p[:, 0] * .86, p[:, 1] - .792), -.05); return B, snout


def round_ear(c, r, col, inn, n=6, tilt=.25, depth=.40):
    """a round ear: a bowl whose hollow looks ahead"""
    c = np.array(c, float); f = unit(np.array([tilt * np.sign(c[0]), .0, 1.])); u = np.array([0, 1., 0]); x = np.cross(u, f); a = np.radians(np.arange(n) * 360 / n + 180 / n); o = lambda q, z: c + (np.sin(a) * q * r)[:, None] * x + (np.cos(a) * q * r)[:, None] * u + f * z * r
    q = loft('ear', [o(.72, -depth), o(1., .0), o(.66, .10), ], [col, col], 'Head', deg=60, caps=(c - f * r * depth * 1.25, c - f * r * .10)); q.col[-n:] = [inn] * n; return q.out(c - f * r * .2)


def bear(who):
    k = PAL['bear']; drum = who == 'd'; body = torso(k, wide=1.08, deep=1.06, clips=((.196, .034), (.282, .022)) if drum else ((.196, .034),)) + neck(k, r=.090) + arm(k, 1.10) + legs(k); B, snout = bear_head()
    P = [ball(B, AZ, [-60, -36, -16, 4, 26, 48, 68], 'fur', [(snout, 'light')])]; S = Skin(B, P[0]); P += face(S, k, eye=(.088, .905), size=(.038, .046), iris=(.026, .032), look=(-.006, -.004), out_=.30, brow=(.036, .052, .042, .062, .018, .005) if not drum else (.034, .072, .040, .066, .020, .006))
    P += nose(S, .826, (.040, .028, .026)); P += mouth(S, .782, .064, .080, d=(0, -.18, 1), teeth=.26, smile=.30) if drum else mouth(S, .778, .052, .046, d=(0, -.14, 1), teeth=.40)
    E = round_ear((.165, 1.045, -.020), .076, 'fur', 'inner'); P += [E, E.mirror('ear')]
    if drum: P += cap(k, (0, 1.072, .010), .098)
    else: P += [band(B, (33, 37, 47, 51), up=.011)] + [lock(*q, .052, .044) for q in ([(.030, 1.055, .060), (.010, 1.120, .050), (-.055, 1.135, .030)], [(-.030, 1.050, .030), (-.040, 1.115, .0), (-.100, 1.105, -.030)])]
    return body + moved(P, np.array([0, -.030, 0]))


def bear_far(who):
    k = PAL['bear']; B, snout = bear_head(); o = lambda y, r: ring((0, y, .010), r, 6, (0, 1, 0), (0, 0, 1))
    more = [loft('cap', [o(1.045, .092), o(1.105, .100), o(1.142, .136)], ['band', 'white'], 'Head', deg=50, caps=(None, (0, 1.165, .010))).out()] if who == 'd' else [lock((.020, 1.040, .050), (.0, 1.120, .040), (-.090, 1.120, .010), .060, .054)]
    for sg in (1, -1): c = np.array([.165 * sg, 1.045, -.020]); a = np.radians(np.arange(5) * 72 + 36); R0 = np.array([c + [np.sin(t) * .082, np.cos(t) * .082, 0] for t in a]); q = Part('ear', np.vstack([R0, c + [0, 0, -.045]]), [(i, (i + 1) % 5, 5) for i in range(5)] + [(0, 1, 2), (0, 2, 3), (0, 3, 4)], ['fur'] * 5 + ['innerf'] * 3, 'Head', deg=60).solid(c + [0, 0, -.015]); more.append(q)
    return far(k, B, -.030, dict(rows=[-46, -8, 26, 58] if who == 'd' else [-46, -8, 33, 47], band=None if who == 'd' else (33, 47, 'band2'), cuts=[(snout, 'light')], mouth=(.780, .056, .060 if who == 'd' else .040), eye=(.088, .905, .038, .048), look='iris', ears=[], more=more))


# ---- hares: a narrow head with big cheeks, two long ears, two teeth
def hare_head():
    B = Blob((0, .87, 0), [(ell((0, .900, -.012), (.192, .190, .186)), 0), (ell((0, .775, .020), (.150, .098, .140)), .07), (ell((.070, .785, .125), (.078, .064, .070)), .04), (ell((-.070, .785, .125), (.078, .064, .070)), .04), (ell((0, .800, .150), (.050, .045, .070)), .04)])
    light = lambda p: np.where(p[:, 2] > .02, .826 - .9 * np.clip(np.abs(p[:, 0]) - .115, 0, 1) - p[:, 1], -.05); return B, light


def hare(who):
    k = PAL['hare']; drum = who == 'd'; body = torso(k, wide=.94, deep=.97, clips=((.196, .034), (.282, .022)) if drum else ((.196, .034),)) + neck(k, r=.074) + arm(k, .94) + legs(k); B, light = hare_head()
    P = [ball(B, AZ, [-60, -36, -16, 4, 26, 48, 68], 'fur', [(light, 'light')])]; S = Skin(B, P[0]); P += face(S, k, eye=(.082, .905), size=(.042, .060), iris=(.029, .042), look=(-.006, -.004), out_=.36, brow=(.026, .086, .040, .074, .016, .006) if drum else None)
    P += nose(S, .826, (.026, .018, .020)); P += mouth(S, .782, .058, .080, d=(0, -.12, 1), teeth=0, smile=.30) if drum else mouth(S, .776, .044, .044, d=(0, -.10, 1), teeth=0)
    h = .036; P.append(disc(S, (0, .776 - (0 if not drum else .001), .3), (0, -.10, 1), [(-.019, .001), (.019, .001), (.018, -h * .72), (.002, -h * .76), (-.002, -h * .76), (-.018, -h * .72)], 'teeth', .004, name='mouth', mid=(0, -h * .3)))
    one = dict(col='fur', inn='inner', depth=.40, rim=.66)
    if drum: E = ear((.115, 1.020, -.050), (.330, 1.225, -.090), .060, bend=(.020, .060, 0), face_=(.30, .20, 1), **one); P += [E, E.mirror('ear')] + cap(k, (0, 1.066, .020), .094)
    else: P += [ear((.085, 1.045, -.040), (.150, 1.375, -.075), .064, bend=(-.010, 0, .010), face_=(.25, 0, 1), **one), ear((-.085, 1.045, -.040), (-.205, 1.345, -.110), .064, bend=(-.012, .015, .010), face_=(-.25, 0, 1), **one), band(B, (30, 34, 44, 48), up=.011, cols=('band', 'band2', 'band')), lock((.0, 1.060, .080), (-.010, 1.120, .075), (-.070, 1.130, .050), .040, .034, 'fur2')]
    return body + moved(P, np.array([0, -.030, 0]))


def hare_far(who):
    k = PAL['hare']; B, light = hare_head(); o = lambda y, r: ring((0, y, .010), r, 6, (0, 1, 0), (0, 0, 1)); drum = who == 'd'
    more = [loft('cap', [o(1.040, .090), o(1.100, .098), o(1.136, .132)], ['band', 'white'], 'Head', deg=50, caps=(None, (0, 1.158, .010))).out()] if drum else []
    return far(k, B, -.030, dict(rows=[-46, -8, 26, 58] if drum else [-46, -8, 31, 45], band=None if drum else (31, 45, 'band2'), cuts=[(light, 'light')], mouth=(.778, .048, .060 if drum else .044), eye=(.082, .905, .042, .060), look='iris', ears=[((.115, 1.000, -.050), (.330, 1.225, -.090), .066, 'fur', 'innerf') if drum else ((.090, 1.020, -.045), (.170, 1.365, -.090), .070, 'fur', 'innerf')], more=more))


# ---- robots: the little brothers of Rob, the goalkeeper (blender/rob): a round head with a dark screen in a white frame, ear caps, a heart on the aerial, a barrel body with a dark waist, ball joints.
# Every piece is stiff and hangs on one bone, so nothing is squeezed when an arm bends
def egg(c, r, p=2.5):
    c, r = np.array(c, float), np.array(r, float); return lambda q: ((np.abs((q - c) / r) ** p).sum(-1) ** (1 / p) - 1) * r.min()


def rob_head(): return Blob((0, .87, 0), [(egg((0, .880, -.005), (.226, .176, .196)), 0)])


def stripe(S, c, d, a, b, col, lift, name, w='Head'):
    """a bent line laid on the skin: a, b = its two edges [(right, up)]"""
    d = unit(np.array(d, float)); r = unit(np.cross([0, 1, 0], d)); u = np.cross(d, r); q = np.array(list(a) + list(b), float); P = np.array(c, float) + q[:, :1] * r + q[:, 1:] * u; n = len(a); F = []
    for i in range(n - 1): F += [(i, i + 1, n + i + 1), (i, n + i + 1, n + i)]
    h = S.hit(P, d) + lift
    for f in F: X = SAMP @ P[list(f)]; low = S.hit(X, d); h[list(f)] += max(0, (np.where(low > -8, low + lift * .8, -9.) - SAMP @ h[list(f)]).max())
    p = Part(name, P + h[:, None] * d, F, col, w, nrm=lambda x: S.B.n(x)); m = np.cross(p.v[p.f[:, 1]] - p.v[p.f[:, 0]], p.v[p.f[:, 2]] - p.v[p.f[:, 0]]).sum(0) @ d; return S.add(p if m > 0 else p.flip())


def heart(c, r, col='heart', thick=.55, name='horn'):
    """a small fat heart, the same from the front and from behind"""
    o = [(0, .52), (.42, .92), (.90, .74), (.98, .18), (.52, -.48), (0, -1.0), (-.52, -.48), (-.98, .18), (-.90, .74), (-.42, .92)]; c = np.array(c, float); V = [c + [x * r, y * r, 0] for x, y in o] + [c + [0, 0, thick * r], c - [0, 0, thick * r]]; n = len(o)
    return Part(name, V, [(n, (i + 1) % n, i) for i in range(n)] + [(n + 1, i, (i + 1) % n) for i in range(n)], col, 'Head', deg=100).solid(c - [0, .1 * r, 0])


def rob_arm(k, n=6):
    y = .51; rg = lambda x, q, m=n: ring((x, y, 0), q, m, (1, 0, 0), (0, 1, 0), 0)
    U = loft('arm', [rg(.146, .078), rg(.200, .092), rg(.318, .082), rg(.330, .088), rg(.362, .086), rg(.412, .058)], ['fur', 'fur', 'belt', 'belt', 'fur'], 'ArmL', deg=50, caps=((.092, y, 0), (.404, y, 0))).out()
    M = loft('joint', [rg(.396, .040, 5), rg(.470, .040, 5)], 'belt', 'ArmL', deg=80).out(); E = loft('joint', [ring((.448, y, 0), .050, 6, (1, 0, 0), (0, 1, 0), 30), ring((.492, y, 0), .050, 6, (1, 0, 0), (0, 1, 0), 30)], 'joint', 'ForeL', deg=120, caps=((.414, y, 0), (.526, y, 0))).out()
    L = loft('arm', [rg(.512, .046), rg(.548, .070), rg(.632, .066), rg(.640, .074), rg(.694, .068)], ['fur', 'fur', 'trim', 'trim'], 'ForeL', deg=50, caps=((.516, y, 0), (.690, y, 0))).out()
    out = [U, M, E, L] + arm(k, 1.02)[1:3]; return out + [p.mirror(p.name) for p in out]


def rob_body(k, n=12):
    a = np.radians(np.arange(n) * 360. / n); e = .10; rg = lambda y, x, z, dz=0.: np.stack([np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (1 - e) * x, np.full(n, y), np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (1 - e) * z + dz], 1)
    P = [loft('vest', [rg(.004, .118, .098), rg(.036, .166, .138), rg(.088, .158, .130), rg(.096, .116, .096), rg(.140, .116, .096), rg(.150, .160, .130), rg(.236, .200, .162), rg(.384, .216, .168), rg(.396, .212, .164), rg(.512, .186, .140), rg(.568, .108, .094)], ['fur', 'fur', 'belt', 'belt', 'belt', 'coat', 'coat', 'belt', 'coat', 'coat'], TORSO, deg=48, caps=((0, .0, 0), (0, .570, 0))).out()]
    t = lambda y, x: ring((0, y, 0), x, 10, (0, 1, 0), (0, 0, 1)); P.append(loft('neck', [t(.548, .116), t(.574, .122), t(.602, .100)], 'belt', 'Chest', deg=70, caps=(None, (0, .600, 0))).out()); P.append(loft('neck', [ring((0, .590, 0), .074, 8), ring((0, .725, 0), .074, 8)], 'belt', between(1, [(.600, 'Neck'), (.690, 'Head')])).out())
    # the panel on his back with three warm slots (that side is seen the whole race) and the small window on his chest
    S = Skin(Blob((0, .28, 0), [(ell((0, .28, 0), (.21, .3, .166)), 0)]), P[0]); sq = lambda rx, ry, m=8, p=3.: [((np.abs(np.cos(q)) ** p + np.abs(np.sin(q)) ** p) ** (-1 / p) * np.cos(q) * rx, (np.abs(np.cos(q)) ** p + np.abs(np.sin(q)) ** p) ** (-1 / p) * np.sin(q) * ry) for q in np.radians(np.arange(m) * 360 / m + 180 / m)]
    for z, rx, ry, c1, c2 in ((-1, .096, .080, 'belt', 'panel'), (1, .092, .066, 'belt', 'warm')): P.append(disc(S, (0, .268, .3 * z), (0, 0, z), sq(rx, ry), c1, .010, w=TORSO, name='panel')); P.append(disc(S, (0, .268, .3 * z), (0, 0, z), sq(rx - .018, ry - .018), c2, .006, w=TORSO, name='panel'))
    for i in (-1, 0, 1): P.append(stripe(S, (0, .268 + i * .034, -.3), (0, 0, -1), [(-.044, .009), (.044, .009)], [(-.044, -.009), (.044, -.009)], 'warm', .005, 'panel', TORSO))
    return P


def rob(who):
    k = PAL['rob']; drum = who == 'd'; B = rob_head(); body = rob_body(k) + rob_arm(k) + legs(k); n = 14
    P = [ball(B, [0, 24, 46, 68, 90, 118, 149, 180, -149, -118, -90, -68, -46, -24], [-58, -36, -12, 12, 36, 60], 'fur', [])]; S = Skin(B, P[0]); D = (0, 0, 1); C = (0, .884, .3)
    sq = lambda rx, ry, m=12, p=3.: [((np.abs(np.cos(t)) ** p + np.abs(np.sin(t)) ** p) ** (-1 / p) * np.cos(t) * rx, (np.abs(np.cos(t)) ** p + np.abs(np.sin(t)) ** p) ** (-1 / p) * np.sin(t) * ry) for t in np.radians(np.arange(m) * 360 / m + 180 / m)]
    # the screen: dark glass, round it a fat white frame that stands out
    q = [np.array(sq(rx, ry)) for rx, ry in ((.176, .130), (.166, .120), (.146, .100))]; h = [S.hit(np.c_[w + [0, C[1]], np.full(12, .3)], np.array(D, float)) + up for w, up in zip(q, (-.006, .017, .004))]; P.append(disc(S, C, D, sq(.150, .104), 'screen', .004, name='screen'))
    P.append(loft('frame', [np.c_[w + [0, C[1]], .3 + g] for w, g in zip(q, h)], 'frame', 'Head', deg=75).out((0, .884, .06))); fr = P[-1]; m = np.cross(fr.v[fr.f[:, 1]] - fr.v[fr.f[:, 0]], fr.v[fr.f[:, 2]] - fr.v[fr.f[:, 0]]); fr.f[m[:, 2] < 0] = fr.f[m[:, 2] < 0][:, ::-1]
    arc = lambda x, y, rx, ry, t, m=5, a=(8, 172): ([(x + rx * np.cos(b), y + ry * np.sin(b)) for b in np.radians(np.linspace(*a, m))], [(x + (rx - t) * np.cos(b), y + (ry - t) * np.sin(b)) for b in np.radians(np.linspace(*a, m))])
    for sg in (1, -1):
        P.append(stripe(S, C, D, *arc(.062 * sg, -.002 if not drum else .016, .038, .044, .016), 'glow', .004, 'eye'))
        P.append(loft('ear', [ring((.196 * sg, .884, -.010), .068, 8, (sg, 0, 0)), ring((.236 * sg, .884, -.010), .062, 8, (sg, 0, 0)), ring((.242 * sg, .884, -.010), .038, 8, (sg, 0, 0))], ['trim', 'belt'], 'Head', deg=40, caps=(None, (.248 * sg, .884, -.010))).out()); P[-1].col[-8:] = ['white'] * 8
    if drum: X = np.linspace(-1, 1, 5); P.append(disc(S, (0, .884, .3), D, [(x * .050, -.024) for x in (1, 0, -1)] + [(-.042, -.050), (-.018, -.068), (.018, -.068), (.042, -.050)], 'glow', .004, name='mouth', mid=(0, -.044))); P += cap(k, (0, 1.056, .0), .098)
    else:
        P.append(stripe(S, C, D, *arc(0, -.030, .034, .030, .011, 5, (200, 340)), 'glow', .004, 'mouth')); r = lambda y, x, m=8: ring((0, y, -.010), x, m)
        P += [loft('horn', [r(1.030, .082), r(1.060, .070), r(1.074, .026)], ['trim', 'trim'], 'Head', deg=60, caps=(None, (0, 1.076, -.010))).out((0, 1.03, -.01)), loft('horn', [r(1.066, .012, 4), r(1.150, .010, 4)], 'joint', 'Head').out(), heart((0, 1.176, -.010), .042)]
    return body + moved(P, np.array([0, -.030, 0]))


def rob_far(who):
    k = PAL['rob']; B = rob_head(); drum = who == 'd'; o = lambda y, r: ring((0, y, .0), r, 6, (0, 1, 0), (0, 0, 1)); a = np.radians(np.arange(6) * 60. + 30); rg = lambda y, x, z: np.stack([np.sin(a) * x * 1.08, np.full(6, y), np.cos(a) * z * 1.12], 1)
    more = [loft('cap', [o(1.035, .092), o(1.095, .100), o(1.132, .136)], ['band', 'white'], 'Head', deg=50, caps=(None, (0, 1.155, .0))).out()] if drum else [loft('horn', [ring((0, 1.030, -.01), .076, 5), ring((0, 1.076, -.01), .020, 5)], 'trim', 'Head', deg=90, caps=(None, (0, 1.140, -.01))).out((0, 1.03, -.01)), Part('horn', [(0, 1.130, -.01), (.044, 1.180, -.01), (.022, 1.214, -.01), (0, 1.196, -.01), (-.022, 1.214, -.01), (-.044, 1.180, -.01), (0, 1.172, .014), (0, 1.172, -.034)], [(6, i, (i + 1) % 6) for i in range(6)] + [(7, i, (i + 1) % 6) for i in range(6)], 'heart', 'Head', deg=100).solid((0, 1.170, -.01))]
    for sg in (1, -1): more.append(loft('ear', [ring((.196 * sg, .884, -.010), .072, 5, (sg, 0, 0)), ring((.242 * sg, .884, -.010), .050, 5, (sg, 0, 0))], 'trim', 'Head', deg=50, caps=(None, (.244 * sg, .884, -.010))).out()); more[-1].col[-5:] = ['white'] * 5
    P = far(k, B, -.030, dict(rows=[-46, -14, 18, 50], az=[0, 45, 90, 135, 180, -135, -90, -45], cuts=[], screen=(0, .884, .146, .104), mouth=(.856, .048, .036 if drum else .026), mouthcol='glow', eye=(.062, .908, .024, .038), look='glow', flat=1, lift=.004, ears=[], more=more))
    body = loft('vest', [rg(.010, .150, .125), rg(.088, .150, .125), rg(.140, .116, .100), rg(.240, .200, .160), rg(.388, .208, .164), rg(.555, .118, .098), rg(.600, .066, .062), rg(.690, .066, .062)], ['fur', 'belt', 'belt', 'coat', 'coat', 'belt', 'belt'], between(1, [(.04, 'Hips'), (.20, 'Spine'), (.36, 'Chest'), (.60, 'Chest'), (.68, 'Neck')]), deg=70, caps=((0, .004, 0), None)).out(); P[0] = body
    for i in (1, 2): P[i].v[np.abs(P[i].v[:, 0]) < .14, 0] *= .78; P[i].col = ['belt' if .28 < abs(P[i].v[f][:, 0].mean()) < .46 else c for f, c in zip(P[i].f, P[i].col)]                                 # (the arms begin deeper in the narrower chest)
    S = Skin(Blob((0, .28, 0), [(ell((0, .28, 0), (.21, .3, .166)), 0)]), body); P.append(two(disc(S, (0, .270, -.3), (0, 0, -1), [(.090, .074), (-.090, .074), (-.090, -.074), (.090, -.074)], 'belt', .004, w=TORSO, name='panel'))); P.append(two(disc(S, (0, .270, -.3), (0, 0, -1), [(.050, .030), (-.050, .030), (-.050, -.030), (.050, -.030)], 'warm', .004, w=TORSO, name='panel'))); return P


# ---- owls: a round head without a neck, two huge eyes in light discs, a beak, feather horns
def owl_head(): return Blob((0, .87, 0), [(ell((0, .885, -.005), (.222, .200, .195)), 0), (ell((0, .770, .010), (.180, .110, .150)), .08), (ell((.080, .895, .110), (.100, .100, .070)), .05), (ell((-.080, .895, .110), (.100, .100, .070)), .05)])


def owl(who):
    k = PAL['owl']; drum = who == 'd'; body = torso(k, wide=1.05, deep=1.05, clips=((.196, .034), (.282, .022)) if drum else ((.196, .034),)) + neck(k, r=.092) + arm(k, 1.02) + legs(k); B = owl_head()
    disk = lambda p: np.where(p[:, 2] > .05, .112 - np.hypot(np.abs(p[:, 0]) - .084, p[:, 1] - .895), -.05); chin = lambda p: np.where(p[:, 2] > .05, .800 - .4 * np.abs(p[:, 0]) - p[:, 1], -.05)
    P = [ball(B, AZ, [-60, -34, -14, 6, 26, 46, 66], 'fur', [(chin, 'mid'), (disk, 'light')])]; S = Skin(B, P[0]); P += face(S, k, eye=(.084, .897), size=(.062, .066), iris=(.046, .049), look=(-.006, -.002), out_=.30, brow=None)
    v = np.array([(-.030, .872, 0), (.030, .872, 0), (.0, .885, 0), (0, .806 if not drum else .812, .040), (0, .850, .062)]); v[:, 2] += [S.hit(np.array([[x, y, .3]]), np.array([0, 0, 1.]))[0] + .3 - .006 for x, y, _ in v]; P.append(Part('beak', v, [(0, 4, 2), (2, 4, 1), (0, 3, 4), (4, 3, 1)], 'gold', 'Head', deg=50).out((0, .855, .10)))
    if drum: P += [disc(S, (0, .806, .3), (0, -.25, 1), [(-.046, .000), (0, -.008), (.046, .000), (.030, -.036), (0, -.052), (-.030, -.036)], 'mouth', .006, name='mouth', mid=(0, -.020)), disc(S, (0, .806, .3), (0, -.25, 1), [(.020, -.026), (.012, -.042), (-.012, -.042), (-.020, -.026)], 'tongue', .003, name='mouth', mid=(0, -.032))]
    E = lock((.120, 1.020, .020), (.180, 1.085, -.010), (.255, 1.200, -.050), .060, .046, 'fur2'); P += [E, E.mirror('hair')]
    if drum: P += cap(k, (0, 1.066, .010), .098)
    else: P += [band(B, (34, 38, 47, 51), up=.010, cols=('band', 'band2', 'band'))]
    for sg in (1, -1):
        d = unit(np.array([.30 * sg, .06, 1.])); P.append(disc(S, (.084 * sg, .897, .3), d, ([(-.046 * sg, .082), (0, .096), (.066 * sg, .076), (.062 * sg, .060), (0, .078), (-.044 * sg, .066)] if drum else [(-.048 * sg, .060), (.070 * sg, .084), (.074 * sg, .062), (0, .064), (-.044 * sg, .044)])[::sg], 'brow', .005, name='brow', mid=(0, .087) if drum else (0, .067)))
    return body + moved(P, np.array([0, -.030, 0]))


def owl_far(who):
    k = PAL['owl']; B = owl_head(); o = lambda y, r: ring((0, y, .010), r, 6, (0, 1, 0), (0, 0, 1)); drum = who == 'd'; disk = lambda p: np.where(p[:, 2] > .05, .118 - np.hypot(np.abs(p[:, 0]) - .084, p[:, 1] - .895), -.05)
    more = [loft('cap', [o(1.040, .092), o(1.100, .100), o(1.136, .136)], ['band', 'white'], 'Head', deg=50, caps=(None, (0, 1.160, .010))).out()] if drum else []; S = Skin(B, ball(B, FAZ, [-46, -8, 26, 58], 'fur', [])); z = [S.hit(np.array([[x, y, .3]]), np.array([0, 0, 1.]))[0] + .3 for x, y in ((0, .885), (0, .810))]
    more.append(Part('beak', [(-.034, .880, z[0]), (.034, .880, z[0]), (0, .806, z[1] + .036), (0, .895, z[0] + .010)], [(0, 2, 3), (3, 2, 1)], 'gold', 'Head').out((0, .86, .05)))
    return far(k, B, -.030, dict(rows=[-46, -8, 26, 58] if drum else [-46, -8, 37, 51], band=None if drum else (37, 51, 'band2'), cuts=[(disk, 'light')], mouth=(.802, .044, .044) if drum else None, eye=(.084, .897, .060, .066), look='iris', ears=[((.130, 1.000, .000), (.255, 1.200, -.050), .060, 'fur2', 'fur2')], more=more))


MAKE = {}
for _t, _k in (('fox', 'abd'), ('bear', ' d'), ('hare', ' d'), ('rob', ' d'), ('owl', ' d')):
    for _w in _k:
        _n = f'Crew_{_t}' + (f'_{_w}' if _w != ' ' else '')
        for _s in ('', '_far'): MAKE[_n + _s] = lambda f=_t + _s, w=_w, t=_t: (globals()[f](w), t)
CAM = [((.55, 1.25, 2.6), (0, .62, .0), 32), ((0, .90, 1.5), (0, .88, 0), 26), ((-1.15, 1.0, .75), (0, .86, 0), 26), ((-2.6, .95, .15), (0, .60, .1), 30), ((.7, 1.6, -2.7), (0, .60, 0), 32), ((0, 2.3, -6.2), (0, .55, 0), 18)]


for _p in PAL.values(): _p['innerf'] = ''.join('%02X' % round(int(_p['inner'][i:i + 2], 16) * .62 + int(_p['fur'][i:i + 2], 16) * .38) for i in (0, 2, 4))


def look(figs, path, size=360, cams=CAM):
    K.sheet(path, [[K.render([(f.v, f.n, f.f, f.c)], *c, size, size, ss=2, shadow=False) for c in cams] for f in figs])


if __name__ == '__main__':
    names = sys.argv[2:] or list(MAKE); figs = []
    for nm in names: parts, pal = MAKE[nm](); f = Figure(nm, parts, PAL[pal]); figs.append(f); print(nm, len(f.f), 'corners', len(f.v), f.count, flush=True)
    print('bytes', write(figs, sys.argv[1]))
    if os.environ.get('LOOK'): look(figs, os.environ['LOOK'], int(os.environ.get('SIZE', 360)))
