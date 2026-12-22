"""Pictures of the finished game pieces: reads the GLB itself (not my builder), sets every piece at its place from arena-kit.json and counts what one frame holds.
  python kit_look.py <arena-kit-full.glb> <arena-kit.json> <arena.scn for the surroundings> <view> <out.scn> <out.json> [low]
Plain Python, no Blender; night_look.cjs draws it. Views: hero (the approved picture's camera), ride, air, end, bigair, side, sheet."""
import json
import pickle
import re
import struct
import sys
import zlib

import numpy as np

sys.dont_write_bytecode = True
glb, info, src, name, oscn, ojs, *opt = sys.argv[1:]
HERE = __file__.replace('\\', '/').rsplit('/', 1)[0]
sys.path.insert(0, HERE)


# ------------------------------------------------------------------ the GLB
def png(b):
    o, d = 8, b''
    while o < len(b):
        n, t = struct.unpack('>I4s', b[o:o + 8])
        if t == b'IHDR':
            w, h, bit, kind = struct.unpack('>IIBB', b[o + 8:o + 18])
        if t == b'IDAT':
            d += b[o + 8:o + 8 + n]
        o += 12 + n
    ch = {0: 1, 2: 3, 6: 4}[kind]
    raw, st, out, up = zlib.decompress(d), w * ch, [], np.zeros(w * ch, int)
    for y in range(h):
        f, r = raw[y * (st + 1)], np.frombuffer(raw[y * (st + 1) + 1:(y + 1) * (st + 1)], 'u1').astype(int)
        c = np.zeros(st, int)
        for i in range(st):
            a, u, q = (c[i - ch] if i >= ch else 0), up[i], (up[i - ch] if i >= ch else 0)
            p = a + u - q
            pr = min(((abs(p - a), 0, a), (abs(p - u), 1, u), (abs(p - q), 2, q)))[2]
            c[i] = (r[i] + (0, a, u, (a + u) // 2, pr)[f]) & 255
        out.append(c), (up := c)
    return np.array(out, 'u1').reshape(h, w, ch)[:, :, :3] if ch > 1 else np.repeat(np.array(out, 'u1').reshape(h, w, 1), 3, 2)


raw = open(glb, 'rb').read()
nj = struct.unpack('<I', raw[12:16])[0]
J, BIN = json.loads(raw[20:20 + nj]), raw[28 + nj:]
TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}


def acc(i):
    a = J['accessors'][i]
    v = J['bufferViews'][a['bufferView']]
    n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    x = np.frombuffer(BIN, TY[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    return x.astype(float) / {'u1': 255, '<u2': 65535}[TY[a['componentType']]] if a.get('normalized') else x


PIC = None
if J.get('images'):
    v = J['bufferViews'][J['images'][0]['bufferView']]
    PIC = png(BIN[v['byteOffset']:v['byteOffset'] + v['byteLength']])
P = {}
for n in J['nodes']:
    if 'mesh' in n:
        P[n['name']] = [dict(V=acc(p['attributes']['POSITION']), N=acc(p['attributes']['NORMAL']), C=acc(p['attributes']['COLOR_0'])[:, :3], F=acc(p['indices']).reshape(-1, 3).astype('u4'),
                             U=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] and 'baseColorTexture' in J['materials'][p['material']].get('pbrMetallicRoughness', {}) else None, glow='Glow' in J['materials'][p['material']]['name']) for p in J['meshes'][n['mesh']]['primitives']]
K = json.load(open(info))
TRI = {k: sum(len(p['F']) for p in v) for k, v in P.items()}

# ------------------------------------------------------------------ the course, the surroundings
VIEW, MYSCN, MYJS = name, oscn, ojs
sys.argv = ['shot.py', src, 'hero', src, ojs]
code = open(HERE + '/shot.py', encoding='utf8').read().replace("open(__file__.replace('shot.py', 'views.py')", "open(HERE + '/views.py'")
exec(code[:code.index('view = VIEWS')])
import os
sys.path.insert(0, os.environ.get('HP3', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3'))
from hp3_course import Course
CO = Course(sys.path[0] + '/COURSE.json')
HZ = CO.y(1120) + 12.0
at_ = np.cumsum([0] + [len(b) for b in S.blob]).tolist()
OUT_ = re.compile(r'^(pipe|lip-?1$|deck|track|crowd|stand|phones|mast[RL]|ring)')
S.items = [i for i in S.items if not OUT_.match(i['name'])]
tex = S.picture(PIC) if PIC is not None else None


def pose(q, V, n=False):
    """a piece's own points -> my picture's axes (x to his right, y ahead from s 1080, z up)"""
    t, f, s_ = q.get('turn', 0), -q.get('tilt', 0), q.get('scale', 1)
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    y, z = y * np.cos(f) - z * np.sin(f), y * np.sin(f) + z * np.cos(f)
    x, z = x * np.cos(t) + z * np.sin(t), -x * np.sin(t) + z * np.cos(t)
    o = np.stack([-x, z, y], 1)
    return o if n else o * s_ + [q['d'], q['s'] - 1080, CO.y(q['s']) + q['up'] - HZ]


BUCKET, COUNT = {}, {}


def lay(k, q, tint=1.0):
    for p in P[k]:
        b = BUCKET.setdefault((k, p['glow'], p['U'] is not None), [[], [], [], [], [], 0])
        V = pose(q, p['V'])
        b[0].append(V), b[1].append(pose(q, p['N'], True)), b[2].append(p['F'] + b[5]), b[3].append(p['C'] * tint)
        if p['U'] is not None:
            b[4].append(p['U'])
        b[5] += len(V)
    SPOT.append((k, pose(q, np.array([(np.array(K['pieces'].get(k.split('_LOD')[0], {}).get('min', [0, 0, 0])) + K['pieces'].get(k.split('_LOD')[0], {}).get('max', [0, 0, 0])) / 2]))[0], TRI[k]))


SPOT = []
LOW = 'low' in opt
Q_ = K['detail']['low' if LOW else 'high']
D1, D2, D3 = Q_['stand']                                           # stands: people, cards that hop, painted people, half as many triangles again


def world(eye):
    eye = np.asarray(eye, float)
    rnd = np.random.default_rng(3)
    for k, v in K['pieces'].items():
        for q in v['place']:
            p = pose(q, np.array([[0, 0, 0.]]))[0]
            d = np.linalg.norm(p - eye)
            if k == 'mast':
                lay('mast' + ('' if d < Q_['mast'][0] else '_LOD1' if d < Q_['mast'][1] else '_LOD2'), q)
            elif k in ('stand_R', 'stand_L'):
                bk = 'back_' if q['s'] < eye[1] + 1080 else ''             # further up than the camera: the people who look down the hill
                lay(k if d < D2 else 'stand_back_' + k[-1] + ('_LOD1' if d > D3 else '') if bk else k + ('_LOD2' if d > D3 else '_LOD1'), q)
                if d >= D2:
                    continue
                if d >= D1:
                    lay('crowd_' + bk + k[-1] + '_a', dict(q, up=q['up'] + .12)), lay('crowd_' + bk + k[-1] + '_b', q)
                    continue
                sd = 1 if k[-1] == 'R' else -1
                for r, x, a, z in K['seats']['at']:
                    f = dict(s=q['s'] + a, d=q['d'] + sd * x, up=q['up'] + z + .22 * abs(np.sin(rnd.uniform(0, 3.1))), turn=sd * (np.pi / 2 + rnd.uniform(-.3, .5) * (-1 if bk else 1)), scale=rnd.uniform(.94, 1.1))
                    e = np.linalg.norm(pose(f, np.array([[0, 1, 0.]]))[0] - eye)
                    lay('fan_' + 'abc'[rnd.integers(3)] + ('' if e < 15 and not LOW else '_LOD1'), f, np.array(((1, 1, 1), (1, .82, .78), (.78, .86, 1), (.86, 1, .92), (.72, .72, .82))[rnd.integers(5)]))
            elif k.startswith('pipe_track') and d > 45:            # far away they would only flicker
                continue
            elif k == 'pipe':
                lay('pipe' + ('' if d < 45 else '_LOD1'), q)
            elif k in ('pipe_in', 'pipe_out'):
                lay(k + ('' if d < 60 else '_LOD1'), q)
            elif k == 'ring':
                lay('ring' + ('' if d < 40 else '_LOD1'), q)
            else:
                lay(k, q)
    for (k, glow, u), (V, N, F, C, U, _) in BUCKET.items():
        kw = dict(mat='glow', k=1.35, bloom=1.0, haze=.15, nocast=1) if glow else dict(mat='toy', tex=tex, mip=1, rim=.15) if u else dict(mat='toy', rim=.9 if k.startswith(('fan', 'crowd')) else .8)
        if k.startswith('pipe_track'):
            kw.update(nocast=1, rim=0)
        S.add('kit_' + k, np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(C), np.concatenate(U) if u else None, **kw)


def count(eye, B, fov, asp, tag):
    """what the game would draw: pieces whose ball touches the picture"""
    t = np.tan(np.radians(fov / 2))
    n = {}
    for k, p, tr in SPOT:
        q = K['pieces'].get(k.split('_LOD')[0], {})
        r = np.linalg.norm(np.array(q['max']) - q['min']) / 2 if q.get('min') else 1
        x, y, z = (float((p - eye) @ b) for b in B)
        if z > -r and abs(x) < (z + r) * t * asp + r and abs(y) < (z + r) * t + r:
            n[k] = n.get(k, 0) + tr
    print(tag, 'triangles of the kit in view', sum(n.values()), dict(sorted(n.items(), key=lambda a: -a[1])))


# ------------------------------------------------------------------ the views
def ride(s, d=0.0, back=4.5, up=1.6, fov=70, pitch=-20.0, W=780, H=1688, yaw=0.0, fox=None):
    y = s - 1080
    f = np.array([fox[0], y, CO.ride(s, fox[0]) - HZ + fox[1]]) if fox else np.array([d, y, CO.ride(s, d) - HZ + .62])
    eye = np.array([d * .8, y - back, CO.ride(s - back, d * .8) - HZ + up])
    return eye, f, fov, W, H, np.radians([yaw, pitch, 0.0])


def make(which):
    global FX
    if which == 'hero':
        v = hero()
        eye = np.array(v['eye'])
        world(eye)
        q = solve(eye, 65, 780 / 1688, FX, (.55, .195), np.array([0, 50, -15 + 8.]), .215)
        count(eye, basis(*q), 65, 780 / 1688, which)
        v['marks'] = {}
        return v
    if which == 'ride':
        eye, f, fov, W, H, q = ride(1000.0, 1.0, pitch=-13)
        R = rot(8, 0, 90)
    elif which == 'air':                                           # Coder 5's view: beside him at the height of the lip, he is about a quarter of the picture
        s = (CO.jump('q13')['lip'] + CO.jump('q13')['landS']) / 2
        f = np.array([9.2, s - 1080, CO.y(s) + 7 + 4.2 - HZ])
        eye = f + np.array([-4.6, -4.2, -1.5])
        fov, W, H = 66, 780, 1688
        d = f + np.array([.4, .8, -1.2]) - eye
        q = np.array([np.arctan2(d[0], d[1]), np.arcsin(d[2] / np.linalg.norm(d)), np.radians(-7)])
        R = rot(-30, 14, 60)
    elif which == 'end':                                           # back from the platform into the pipe
        eye, f, fov, W, H = np.array([-3.0, 58.0, CO.y(1138) - HZ + 5]), np.array([1.5, 47, CO.y(1127) - HZ + .62]), 60, 1500, 1000
        q = np.array([np.pi + .10, .03, 0])
        R = rot(8, 0, 90)
    elif which == 'top':
        eye, f, fov, W, H = np.array([-6.0, -164.0, CO.y(916) - HZ + 9.5]), np.array([0, -146, CO.ride(934) - HZ + .62]), 55, 1500, 1000
        q = np.array([.09, -.33, 0])
        R = rot(8, 0, 90)
    elif which == 'bigair':
        F = CO.flight(next(j['id'] for j in CO.C['jumps'] if j.get('big')))
        s = F['s0'] + F['D'] * .2
        f = np.array([0, s - 1080, F['y'](.2) - HZ + .7])
        eye = f + np.array([-1.2, -5.2, 1.0])
        fov, W, H = 68, 780, 1688
        q = np.array([.10, -.18, .06])
        R = rot(-20, 12, 80)
    put_fox(R, f)
    FX = f
    world(eye)
    B = basis(*q)
    count(eye, B, fov, W / H, which)
    v = night(eye, f - np.array([0, 0, 9.0]))
    lamps = [pose(q_, np.array([K['pieces']['mast']['points']['Lamp_1']['at']]))[0] for q_ in K['pieces']['mast']['place']]
    v['beams'] = v['beams'][:1]
    L_ = v['lights']
    keep = [l for l in L_ if l.get('item') == ['alps']]
    v['lights'] = keep + [dict(p=[-40, float(f[1]) - 10, 60], to=[0, float(f[1]) + 30, -12], col=FLOOD, k=.62, r=1e6, out=80, sh=50, shadow=1, map=3072, soft=.10, **{'in': 70}),
                          dict(p=[float(x) for x in eye + np.array([-3, -2, 4])], to=[float(x) for x in f], col=KEY, k=1.3, r=200, out=20, item=['fox'], **{'in': 12}),
                          dict(p=[float(x) for x in f + np.array([8, 14, 8])], to=[float(x) for x in f], col='#CFE2FF', k=2.0, r=200, out=20, item=['fox'], **{'in': 12})]
    for p in lamps:
        d = np.sign(p[0])
        v['lights'].append(dict(p=[float(x) for x in p], to=[float(-d * 5), float(p[1] - 8), float(p[2] - 20)], col=KEY, k=.8, r=70, out=26, **{'in': 6}))
    v['flares'] = [dict(p=[float(x) for x in p], col=FLOOD, size=2.4, k=.42, rays=6, turn=.4, over=.1) for p in lamps]
    v.update(name=which, W=W, H=H, fov=fov, look=[float(x) for x in eye + B[2]], roll=float(np.degrees(q[2])), quiet=[dict(p=[float(x) for x in f], r=.9)], hide=['^sea$'] if which in ('ride', 'air', 'end', 'top') else [],
             crystals=[dict(plain=1, n=1200, lo=[float(x) for x in eye + np.array([-8, 2, -4])], hi=[float(x) for x in eye + np.array([8, 24, 14])], size=.03, k=.8, min=0, seed=5)], marks=dict(fox=[float(x) for x in f]))
    return v


v = make(VIEW)
S.save(MYSCN)
json.dump(v, open(MYJS, 'w'), indent=1)
