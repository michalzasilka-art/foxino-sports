# the cameras and lights of my pictures (read by shot.py)
FX = np.array(M['fox'])
MA = M['masts']
FLOOD, KEY, FIRE = '#D6E6FF', '#FFF2DC', '#FF8A34'


def night(eye, extra=()):
    r1, r2, l1, l2 = (MA[k] for k in ('mastR1', 'mastR2', 'mastL1', 'mastL2'))
    foxy = ['fox']
    L = [dict(p=l1, to=[9, 18, 2], col=KEY, k=.20, r=70, out=42, sh=42, shadow=1, map=2560, soft=.10, **{'in': 6}),                 # the wide light from the left
         dict(p=r1, to=list(FX), col=FLOOD, k=1.25, r=70, out=14, sh=14, shadow=1, map=2560, soft=.05, **{'in': 4}),                   # the follow light from above: his shadow far below him
         dict(p=l1, to=[7.6, 13.0, -1.6], col=KEY, k=1.5, r=90, out=9.5, **{'in': 2.5}),                                               # pools on the wall
         dict(p=l2, to=[8.6, 24.5, -3.4], col=KEY, k=1.35, r=60, out=10, **{'in': 2.5}),
         dict(p=l2, to=[8.8, 36, -7.0], col=KEY, k=1.25, r=60, out=9.5, **{'in': 2.5}),
         dict(p=[-20, 12, 16], to=[-.5, 26, -7.8], col=FLOOD, k=.8, r=60, out=13, **{'in': 3}),
         dict(p=r2, to=[-2, 26, -8], col=FLOOD, k=.8, r=60, out=26, **{'in': 6}),
         dict(p=[-6, 2, 9], to=list(FX), col=KEY, k=1.5, r=200, out=20, item=foxy, **{'in': 12}),                                       # only for him
         dict(p=[16, 30, 20], to=list(FX), col='#CFE2FF', k=2.2, r=200, out=20, item=foxy, **{'in': 12}),
         dict(p=[-1500, -900, 1500], to=[0, 700, 0], col='#9DB2F0', k=.30, r=1e6, out=89, item=['alps'], **{'in': 88}),
         dict(p=[0, 48, -8], to=[0, 52, -20], col=FIRE, k=.35, r=6, point=1),
         dict(p=[0, 70, 2], to=[0, 94, -27], col=FLOOD, k=1.6, r=60, out=20, **{'in': 6})]
    for f in M['fires'][:2]:
        L.append(dict(p=f, dir=[0, 0, -1], col=FIRE, k=1.3, r=6, point=1))
    B = [dict(p=r1, to=list(FX), ang=6.5, r0=1.5, len=48, col=FLOOD, k=.55),
         dict(p=r2, to=[0, 14, -2], ang=8, r0=1.8, len=58, col=FLOOD, k=.75),
         dict(p=l2, to=[8.8, 30, -5], ang=9, r0=1.4, len=34, col=KEY, k=.6),
         dict(p=l1, to=[7.6, 13, -1.6], ang=5, r0=1.4, len=60, col=KEY, k=.30),
         dict(p=[-15, 74, -20], to=[FX[0] - 1.5, FX[1] + 14, FX[2] + 7], ang=1.15, r0=.55, len=120, far=4000, col='#9CC4FF', k=4.2),           # searchlights out of the arena, they meet behind him
         dict(p=[13, 78, -20], to=[FX[0] - 3.5, FX[1] + 14, FX[2] + 10], ang=1.15, r0=.55, len=120, far=4000, col='#B7A6FF', k=3.8),
         dict(p=[-30, 70, -14], to=[-6, 40, 44], ang=1.15, r0=.55, len=120, far=4000, col='#9CC4FF', k=3.0)]
    for k in ('mastB-1', 'mastB1', 'mastC-1', 'mastC1'):
        p = MA[k]; B.append(dict(p=p, to=[0, 118, M['floor']], ang=7, r0=2.4, len=70, col=FLOOD, k=.55))
    return dict(name='x', bloom=[[1.6, .35], [6, .30], [18, .22]], eye=[float(q) for q in eye], lights=L, beams=B,
                amb=dict(up='#5878EC', side='#4058C8', down='#5A58C4', k=.40), rim=dict(col='#BFD8FF', k=.55, dir=[.55, .65, .5]),
                sky=dict(top='#060A26', mid='#131B58', low='#3A3C9C', stars=.8), haze=dict(**{'from': 30}, len=190, max=.75, k=.85, up=.03),
                grade=dict(contrast=.14, sat=.16, exp=1.0, pivot=.40, vig=.22))


def hero():
    eye = np.array([3.5, 1.2, 1.12]); fov = 65; W, H = 780, 1688
    gate = np.array([0, 50, -15 + 8.])
    q = solve(eye, fov, W / H, FX, (.55, .195), gate, .215)
    B = basis(*q); print('yaw pitch roll', np.degrees(q).round(1), 'gate', screen(gate, eye, B, fov, W / H).round(3), 'dist', np.linalg.norm(FX - eye).round(1))
    R = np.stack([B[0], B[2], B[1]], 1) @ rot(-30, 14, 22)        # columns: right, away, up of the picture
    put_fox(R, FX)
    v = night(eye)
    v['hide'] = ['^mastR1']
    v.update(name='hero', W=W, H=H, fov=fov,  look=[float(x) for x in eye + B[2]], roll=float(np.degrees(q[2])),
             crystals=[dict(n=70, lo=[-9, 47, -2], hi=[-4, 52, 9], size=.09, k=0, min=.9, seed=9, col='#FF9A3C'), dict(n=70, lo=[4, 47, -2], hi=[9, 52, 9], size=.09, k=0, min=.9, seed=12, col='#FF9A3C'), dict(n=4200, lo=[-6, 2.5, 1], hi=[17, 26, 24], sl=-.3, size=.030, k=.9, min=.0, seed=5)],
             quiet=[dict(p=list(FX), r=.75)],
             flares=[dict(p=MA['mastR1'], col=FLOOD, size=.01, k=0), dict(p=MA['mastR2'], col=FLOOD, size=3.6, k=.60, rays=6, turn=.45, over=.15), dict(p=MA['mastL2'], col=KEY, size=2.2, k=.45, rays=6, turn=.3, over=.2)]
             + [dict(p=[x, y, 7.1 + h - .3 * y], col='#FFFFFF', size=.55, k=.9, rays=4, over=0) for x, y, h in ((12.6, 16.2, 4.4), (14.2, 21.5, 6.2), (13.3, 27.5, 5.0), (15.6, 31.0, 7.6), (12.4, 35.5, 4.0))]
             + [dict(p=MA[k], col=FLOOD, size=4, k=.4, over=.2) for k in ('mastB-1', 'mastB1', 'mastC-1', 'mastC1')],
             marks=dict(fox=list(FX), gate=[float(x) for x in gate], lamp=MA['mastR1'], lip=M['lip'], ring=M['rings'][0]))
    return v


VIEWS = dict(hero=hero)
