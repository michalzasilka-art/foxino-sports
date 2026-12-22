# the cameras and lights of my pictures (read by shot.py)
FX = np.array(M['fox'])
MA = M['masts']
FLOOD, KEY, FIRE = '#D6E6FF', '#FFF2DC', '#FF8A34'


def past(eye, start, more=30, len_=None, **kw):
    """a searchlight from start that crosses the picture exactly behind him"""
    q = eye + (FX - eye) * 1.9; d = np.linalg.norm(q - np.asarray(start, float))
    return dict(p=[float(x) for x in start], to=[float(x) for x in q], len=float(len_ or d + more), **kw)


def on_snow(eye, B, fov, asp, x, y):
    """the point of the pipe behind place x, y of the picture"""
    t = np.tan(np.radians(fov / 2)); d = unit(B[2] + B[0] * (x - .5) * 2 * t * asp + B[1] * (.5 - y) * 2 * t)
    for s in np.linspace(.5, 60, 6000):
        p = eye + d * s; a = min(max(abs(p[0]) - 2.6, 0), 7.2)
        if p[2] + .3 * p[1] < 7.2 - np.sqrt(max(0, 7.2 ** 2 - a * a)): return p
    return p



def night(eye, SHADE, extra=()):
    SPOT = FX + unit(FX - SHADE) * 24                              # the follow light hangs so that his shadow falls on SHADE
    r1, r2, l1, l2 = (MA[k] for k in ('mastR1', 'mastR2', 'mastL1', 'mastL2'))
    foxy = ['fox']
    L = [dict(p=l1, to=[9, 18, 2], col=KEY, k=.12, r=70, out=42, sh=42, shadow=1, map=2560, soft=.10, **{'in': 6}),                 # the wide light from the left
         dict(p=list(SPOT), to=list(FX - [0, .6, 0]), col=FLOOD, k=1.0, r=70, out=10.5, sh=10.5, shadow=1, map=2560, soft=.05, **{'in': 5}),                   # the follow light from above: his shadow far below him
         dict(p=l1, to=[9.0, 16.0, -.2], col=KEY, k=.80, r=90, out=9.5, **{'in': 2.5}),                                               # pools on the wall
         dict(p=l2, to=[8.6, 24.5, -3.4], col=KEY, k=.95, r=60, out=9.5, **{'in': 2.5}),
         dict(p=l2, to=[8.8, 36, -7.0], col=KEY, k=1.2, r=60, out=8.5, **{'in': 2.5}),
         dict(p=[-20, 12, 16], to=[-.5, 26, -7.8], col=FLOOD, k=.45, r=60, out=13, **{'in': 3}),
         dict(p=r2, to=[-2, 26, -8], col=FLOOD, k=.32, r=60, out=22, **{'in': 6}),
         dict(p=[-6, 10, 14], to=[14, 24, 4], col=KEY, k=.62, r=60, out=60, item=['crowdR', 'standR'], **{'in': 30}),
         dict(p=[-6, 2, 9], to=list(FX), col=KEY, k=2.7, r=200, out=20, item=foxy, **{'in': 12}),                                       # only for him
         dict(p=[16, 30, 20], to=list(FX), col='#CFE2FF', k=3.2, r=200, out=20, item=foxy, **{'in': 12}),
         dict(p=[-1500, -900, 1500], to=[0, 700, 0], col='#9DB2F0', k=.30, r=1e6, out=89, item=['alps'], **{'in': 88}),
         dict(p=[0, 48, -8], to=[0, 52, -20], col=FIRE, k=.35, r=6, point=1),
         dict(p=[0, 70, 2], to=[0, 94, -27], col=FLOOD, k=1.6, r=60, out=20, **{'in': 6})]
    for f in M['fires'][:2]:
        L.append(dict(p=f, dir=[0, 0, -1], col=FIRE, k=1.3, r=6, point=1))
    B = [dict(p=list(SPOT), to=list(FX), ang=6.5, r0=1.5, len=48, col=FLOOD, k=.40),
         dict(p=r2, to=[0, 14, -2], ang=8, r0=1.8, len=58, col=FLOOD, k=.75),
         dict(p=l2, to=[8.8, 30, -5], ang=9, r0=1.4, len=34, col=KEY, k=.6),
         dict(p=l1, to=[7.6, 13, -1.6], ang=5, r0=1.4, len=60, col=KEY, k=.30),
         past(eye, [-13, 74, -21], more=40, ang=.42, r0=.3, far=20000, col='#9CC4FF', k=16.0),           # searchlights out of the arena, they cross behind him
         past(eye, [22, 62, -4], more=40, ang=.45, r0=.3, far=20000, col='#B7A6FF', k=14.0),
         past(eye, [-24, 60, -12], more=30, ang=.42, r0=.3, far=20000, col='#8FD0FF', k=13.0)]
    for k in ('mastB-1', 'mastB1', 'mastC-1', 'mastC1'):
        p = MA[k]; B.append(dict(p=p, to=[0, 118, M['floor']], ang=7, r0=2.4, len=70, col=FLOOD, k=.55))
    return dict(name='x', bloom=[[1.6, .35], [6, .30], [18, .22]], eye=[float(q) for q in eye], lights=L, beams=B,
                amb=dict(up='#5480F0', side='#3C62D2', down='#5A58C4', k=.40), rim=dict(col='#BFD8FF', k=.55, dir=[.55, .65, .5]),
                sky=dict(top='#060A26', mid='#131B58', low='#3A3C9C', stars=.8), haze=dict(**{'from': 30}, len=190, max=.75, k=.85, up=.03),
                grade=dict(contrast=.14, sat=.16, exp=1.0, pivot=.40, vig=.22))


def burst(name, eye, at, R, n, col, tip, seed, w=.10, k=1.0):
    """a firework far away: thin rays, thick outside, all at the same moment"""
    r = np.random.default_rng(seed); V, F, C = [], [], []; at = np.array(at, float); see = unit(at - eye)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = np.array([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z]) + r.normal(0, .06, 3)
        q = R * r.uniform(.86, 1.06); s = unit(np.cross(d, see)) * w; o = []
        for t, wd, c in ((.30, .15, 0), (.62, .55, .35), (.90, 1.0, .9), (1.0, .55, 1.0)):
            p = at + d * q * t - np.array([0, 0, R * .13 * t * t]); o.append(len(V)); V += [p - s * wd, p + s * wd]; C += [lin(col) * (.10 + .9 * c) * (1 - max(0, c - .8)) + lin(tip) * max(0, c - .8) * 3] * 2
        for a_, b_ in zip(o, o[1:]): F += [[a_, a_ + 1, b_ + 1], [a_, b_ + 1, b_]]
    S.add(name, np.array(V), np.tile(-see, (len(V), 1)), np.array(F), np.array(C), mat='glow', two=1, k=k, bloom=.55, haze=0, nocast=1)


def ahead(eye, B, fov, asp, x, y, dist):
    t = np.tan(np.radians(fov / 2)); return eye + unit(B[2] + B[0] * (x - .5) * 2 * t * asp + B[1] * (.5 - y) * 2 * t) * dist


def hero():
    eye = np.array([3.5, 1.2, 1.12]); fov = 65; W, H = 780, 1688
    gate = np.array([0, 50, -15 + 8.])
    q = solve(eye, fov, W / H, FX, (.55, .195), gate, .215)
    B = basis(*q); print('yaw pitch roll', np.degrees(q).round(1), 'gate', screen(gate, eye, B, fov, W / H).round(3), 'dist', np.linalg.norm(FX - eye).round(1))
    R = np.stack([B[0], B[2], B[1]], 1) @ rot(-30, 14, 22)        # columns: right, away, up of the picture
    put_fox(R, FX)
    SHADE = np.array([1.0, 6.0, -.3 * 6])                          # outside the picture: a board seen from above throws only a thin line
    burst('fire1', eye, ahead(eye, B, fov, W / H, .125, .50, 230), 16, 90, '#FF9E3D', '#FFDFA0', 3, w=.14, k=.50)
    burst('fire2', eye, ahead(eye, B, fov, W / H, .425, .565, 260), 10, 60, '#C77BFF', '#F1DCFF', 5, w=.15, k=.42)
    v = night(eye, SHADE)
    v['hide'] = ['^mastR1', '^track0']
    shafts = [b for b in v['beams'] if b.get('far') == 20000]
    v.update(name='hero', W=W, H=H, fov=fov,  look=[float(x) for x in eye + B[2]], roll=float(np.degrees(q[2])),
             crystals=[dict(plain=1, n=70, lo=[-9, 47, -2], hi=[-4, 52, 9], size=.09, k=0, min=.9, seed=9, col='#FF9A3C'), dict(plain=1, n=70, lo=[4, 47, -2], hi=[9, 52, 9], size=.09, k=0, min=.9, seed=12, col='#FF9A3C'), dict(n=4200, lo=[-6, 2.5, 1], hi=[17, 26, 24], sl=-.3, size=.030, k=.9, min=.0, seed=5)]
             + [dict(plain=1, n=420, along=[b['p'], b['to']], rad=[.5, 1.15], size=.052, k=.10, min=.0, seed=20 + i, col=b['col']) for i, b in enumerate(shafts)],
             quiet=[dict(p=list(FX), r=.85)],
             flares=[dict(p=[float(x) for x in eye + (FX - eye) * 1.9 + np.array([1.2, 0, 1.0])], col='#A9BEFF', size=5.0, k=.26, over=0), dict(p=MA['mastR1'], col=FLOOD, size=.01, k=0), dict(p=MA['mastR2'], col=FLOOD, size=3.6, k=.60, rays=6, turn=.45, over=.15), dict(p=MA['mastL2'], col=KEY, size=2.2, k=.45, rays=6, turn=.3, over=.2)]
             + [dict(p=[x, y, 7.1 + h - .3 * y], col='#FFFFFF', size=.55, k=.9, rays=4, over=0) for x, y, h in ((12.6, 16.2, 4.4), (14.2, 21.5, 6.2), (13.3, 27.5, 5.0), (15.6, 31.0, 7.6), (12.4, 35.5, 4.0))]
             + [dict(p=MA[k], col=FLOOD, size=4, k=.4, over=.2) for k in ('mastB-1', 'mastB1', 'mastC-1', 'mastC1')],
             puffk=1.35, marks=dict(shade=[float(x) for x in SHADE], fox=list(FX), gate=[float(x) for x in gate], lamp=MA['mastR1'], lip=M['lip'], ring=M['rings'][0]))
    return v


TX = np.load(oscn.rsplit('/', 1)[0] + '/text.npz')


def flat(name, x, pts, F, col, k=1.0, top=1):
    """something flat that faces the side camera: pts = (metres down the hill, height)"""
    V = np.array([[x, a, b] for a, b in pts], float)
    S.add(name, V, np.tile([1., 0, 0], (len(V), 1)), np.array(F), np.tile(lin(col), (len(V), 1)), mat='glow', two=1, k=k, bloom=.12, haze=0, nocast=1, top=top)


def word(w, y, z, size, col='#FFFFFF', mid=0, x=0.0):
    V, F = TX[w + '|V'], TX[w + '|F']; o = V[:, 0].max() / 2 * mid
    flat('w_' + w, x, [((a - o) * size + y, b * size + z) for a, b in V], F, col)


def bar(a, b, col='#FFFFFF', w=.16, tick=.8, x=0.0):
    """a measuring line from a to b with a short stroke at both ends"""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); n = np.array([-t[1], t[0]]); P, F = [], []
    for p, q, m, h in ((a, b, n, w / 2), (a - t * w / 2, a + t * w / 2, n, tick), (b - t * w / 2, b + t * w / 2, n, tick)):
        i = len(P); P += [p - m * h, q - m * h, q + m * h, p + m * h]; F += [[i, i + 1, i + 2], [i, i + 2, i + 3]]
    flat('w_bar', x, P, F, col)


def dots(P, r, col, x=0.):
    V, F = [], []
    for a, b in P:
        i = len(V); V += [(a + r * np.cos(q), b + r * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 9)[:-1]]; F += [[i, i + j, i + j + 1] for j in range(1, 7)]
    flat('w_dots', x, V, F, col)


def line(P, wd, col, x=0.):
    P = np.array(P, float); t = np.gradient(P, axis=0); n = np.stack([-t[:, 1], t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; m = len(P)
    flat('w_line', x, np.concatenate([P - n * wd / 2, P + n * wd / 2]), [q for i in range(m - 1) for q in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))], col)


def circle(y, z, R, col, x=0., wd=.13):
    line([(y + R * np.cos(a), z + R * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 41)], wd, col, x)


def dim(rx, k):
    import re
    at_ = np.cumsum([0] + [len(b) for b in S.blob]).tolist()
    for it in S.items:
        if re.search(rx, it['name']) and 'C' in it:
            for j, b in enumerate(S.blob):                         # the colours lie in their own block
                if at_[j] == it['C']: S.blob[j] = (np.frombuffer(b, 'f4') * k).astype('f4').tobytes()



def side():
    """sawn open along the right lip and seen from the side, everything in its real size"""
    fl = np.array(M['flight']); lipy, lipz = M['biglip'][1:]; ZF = M['floor']; top = -.3 * 52
    eye = np.array([640, 60, 54.]); look = np.array([0, 60, -11.]); W, H = 2400, 1000
    put_fox(rot(-34, 18, 100), FX)
    i = 21; at = np.array([0, fl[i][0], fl[i][1] + .75]); put_fox(rot(-20, 12, 80), at)
    dim('^(sea_folk|sea)$', .42); dim('^crowd', .55)
    d0 = next(j for j in range(5, len(fl)) if fl[j][1] < ZF + 3.4 - max(0, fl[j][0] - lipy - 32) * .7)
    line(fl[:d0 + 1], .26, '#FFB02E')
    y0, z0 = FX[1], FX[2]; lip = 7.1 - .3 * y0
    line([(y0 + q * 3.0, lip - .3 * q * 3.0 + (z0 - lip - .75) * (1 - q * q)) for q in np.linspace(-1, 1, 25)], .22, '#FFB02E', x=9.8)
    circle(at[1], at[2], 1.75, '#FFFFFF'); circle(y0, z0, 1.75, '#FFFFFF', x=9.8)
    pro = [(y, -.3 * y - .05) for y in (-26, 0, 40, 46)] + [(y, -.3 * y - .05) for y in (52,)] + [(52.3, ZF - .3), (lipy + 3, ZF - .2), (lipy + 12, ZF + .4), (lipy + 24, ZF + 3.2), (lipy + 33, ZF + 3.0)] + [(lipy + d, ZF + 3.4 - (d - 32) * .70 - .4) for d in (40, 50, 58)] + [(200, ZF - 32)]
    V = [q for a, b in pro for q in ((a, b), (a, -140))]; flat('w_earth', 2.8, V, [t for j in range(len(pro) - 1) for t in ([2 * j, 2 * j + 1, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 2])], '#0C1034', top=0)
    s = 3.2; Y = '#FFD27A'
    yb = y0 + 3.6; lb = 7.1 - .3 * yb; line([(-26, 7.1 + 7.8), (40, 7.1 - 12)], .30, '#2A93FF', x=9.9)          # the near lip, the wall below it is sawn away
    bar((yb, lb), (yb, lb + 5), x=9.8); bar((yb, lb + 5), (yb, 15.5), w=.06, tick=0, x=9.8); word('5 m', yb, 19.0, s * 1.25, Y, mid=1, x=9.8); word('over the lip', yb, 16.4, s * .8, mid=1, x=9.8)
    y = -26.; bar((y - 1.6, -.3 * y + .1), (y - 1.6, 7.1 - .3 * y)); word('7 m', y + .4, -.3 * y - 5.6, s * 1.25, Y); word('pipe wall', y + .4, -.3 * y - 8.4, s * .8)
    bar((50.6, top), (50.6, ZF)); word('14 m', 41.2, ZF + 7.2, s * 1.25, Y); word('scaffold', 39.6, ZF + 4.2, s * .8)
    bar((lipy + 1.4, ZF), (lipy + 1.4, lipz)); word('5 m', lipy + 1.4, ZF - 5.0, s * 1.25, Y, mid=1); word('ramp', lipy + 1.4, ZF - 7.6, s * .8, mid=1)
    d1 = next(j for j in range(5, len(fl)) if fl[j][1] < ZF + 3.4 - max(0, fl[j][0] - lipy - 32) * .7); e = fl[d1]; hi = 3.
    bar((lipy, hi), (e[0], hi)); bar((lipy, lipz + 1), (lipy, hi), w=.07, tick=0); bar((e[0], e[1] + 1), (e[0], hi), w=.07, tick=0)
    word('45 m', (lipy + e[0]) / 2, hi + 1.4, s * 1.5, Y, mid=1); word('flight', (lipy + e[0]) / 2, hi - 3.4, s * .8, mid=1); print('flight', lipy, e, 'long', e[0] - lipy)
    v = night(np.array([3.5, 1.2, 1.12]), np.array([1., 6, -1.8])); v['beams'] = [b for b in v['beams'] if b.get('far') != 20000][1:]; l2 = MA['mastL2']
    v['lights'] = [dict(p=[160, -40, 190], to=[0, 60, -20], col=FLOOD, k=.36, r=1e6, out=60, sh=26, shadow=1, map=3072, soft=.12, **{'in': 40}),
                   dict(p=l2, to=[9, 30, -4], col=KEY, k=.6, r=60, out=30, **{'in': 6}), dict(p=[30, 8, 26], to=[-8.6, 14, 0], col=KEY, k=1.0, r=80, out=13, **{'in': 3}), dict(p=[30, 30, 22], to=[-8.6, 34, -6], col=KEY, k=.9, r=80, out=12, **{'in': 3}),
                   dict(p=[60, 80, 20], to=[0, 82, -26], col=KEY, k=.8, r=90, out=16, **{'in': 4}), dict(p=[60, 135, 10], to=[0, 132, -34], col=KEY, k=.9, r=90, out=16, **{'in': 4}),
                   dict(p=[200, 0, 60], to=list(FX), col=KEY, k=1.6, r=1e6, out=80, item=['fox'], **{'in': 70})]
    v.update(name='side', W=W, H=H, fov=float(np.degrees(2 * np.arctan(39.6 / np.linalg.norm(look - eye)))), eye=[float(q) for q in eye], look=[float(q) for q in look], roll=0, reach=1200, cutx=10.9, cutfar=-46, cutsea=-42, keep='^(fox|w_)',
             hide=['^mastR', '^alps', '^track', '^clods'], crystals=[], flares=[dict(p=MA[k], col=FLOOD, size=5, k=.45, over=.3, rays=6, turn=.3) for k in ('mastL1', 'mastL2', 'mastB-1', 'mastC-1')],
             haze=dict(**{'from': 640}, len=160, max=.6, k=.7, up=.0), sky=dict(top='#060A26', mid='#0B1040', low='#141A56', stars=0), marks=dict(fox=list(FX)))
    return v


VIEWS = dict(hero=hero, side=side)
