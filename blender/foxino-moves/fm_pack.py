"""python fm_pack.py ball|tennis [name ...]: bakes (+name: only this move new, the others stay as they are in the file) the moves, writes the small file for foxmoves.js and its list (json), then reads the file back.
File: 'FOXM', length of the head (u32), head (json, filled up to 4 bytes), then for every move and frame: hips (3 x i16), 22 turns (3 x i16: the three smaller parts of the quaternion, bits 0-1 of the first two = which part is missing), ball (3 x i16, metres * 8192, from the root), fingers left, right, pointing finger left, right (4 x u8)."""
from fm_pose import *
import json, struct, importlib
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [a + b for a in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]; STEP = 6 + 6 * len(BONES) + 6 + 4; Q15 = 32767 / np.sqrt(.5) * .999
OUT = dict(ball=('penalty/models/pk2/foxino-ball', 'fm_ball'), ball2=('penalty/models/pk2/foxino-ball2', 'fm_ball2'), tennis=('sports/tennis/models2/foxino-tennis', 'fm_tennis'), tennis3=('sports/tennis/models2/foxino-tennis3', 'fm_tennis3')); ROOT = os.path.normpath(os.path.join(HERE, '../..'))


def put_q(q):
    k = int(np.argmax(np.abs(q))); q = q if q[k] >= 0 else -q; v = np.round(np.delete(q, k) * Q15 / 2).astype(int) * 2; v[0] += k & 1; v[1] += k >> 1; return v
def get_q(v):
    k = (v[0] & 1) + 2 * (v[1] & 1); w = np.array([v[0] & ~1, v[1] & ~1, v[2]]) / Q15; return np.insert(w, k, np.sqrt(max(0, 1 - (w * w).sum())))


def fingers(A):
    """turns of the finger joints for 'curl' = 1, seen from their parents (foxmoves.js bends them by that part)"""
    out = {}
    for side in ('Left', 'Right'):
        p = P_(curl=1.); R1 = A.local(p)[1]; R0 = A.local(P_(curl=0.))[1]
        for i, ax, most in A.fing[side]: out[A.r.name[i].split(':')[-1]] = [round(float(x), 5) for x in qrot(qinv(A.Q0[i]), ax)] + [most]
    return out


def calm(R, T, fps, hit=None, loop=False, lim=20.):
    """no joint turns faster than lim degrees in 1/60 s: a corner is spread over its neighbours. The picture of the hit and the ones beside it stay exactly as they are, first and last too"""
    n = len(R); lim = lim * 60 / fps; lock = np.zeros(n, bool); lock[[0, -1]] = True
    if hit is not None: h = int(round(hit * (n - 1) / T)); lock[max(0, h - 1):h + 2] = True
    for i in range(R.shape[1]):
        q = R[:, i].copy()
        for f in range(1, n): q[f] = q[f] if q[f] @ q[f - 1] >= 0 else -q[f]
        for _ in range(160):
            a = np.degrees(2 * np.arccos(np.clip(np.abs((q[1:] * q[:-1]).sum(1)), 0, 1))); hot = a > lim
            if not hot.any(): break
            w = np.zeros(n); w[1:] = np.maximum(w[1:], hot); w[:-1] = np.maximum(w[:-1], hot); w[lock] = 0; m = q.copy(); m[1:-1] = .5 * q[1:-1] + .25 * (q[2:] + q[:-2]); q = q * (1 - w[:, None]) + m * w[:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True)
        R[:, i] = q
    return R


def soften(a, T, sig, hit=None, loop=False):
    """a (pictures, ...) made rounder in time: a bell of sig seconds, narrower towards the hit, the first and the last picture, which stay as they are. Turns (last axis 4) keep their length 1"""
    n = len(a); ts = np.linspace(0, T, n); b = np.asarray(a, float).copy(); quat = b.shape[-1] == 4
    if quat:
        for f in range(1, n): s = np.sign((b[f] * b[f - 1]).sum(-1, keepdims=True)); b[f] *= np.where(s == 0, 1, s)
    o = b.copy()
    for f in range(n):
        s = sig if loop else min(sig, ts[f] / 2.5, (T - ts[f]) / 2.5)
        if hit is not None: s = min(s, max(0, abs(ts[f] - hit) - .02) / 2.5)
        if s < 1e-3: continue
        d = ts - ts[f]
        if loop: d = (d + T / 2) % T - T / 2
        w = np.exp(-.5 * (d / s) ** 2)
        if loop: w[-1] = 0
        c = b * np.where((b * b[f]).sum(-1, keepdims=True) < 0, -1, 1) if quat else b
        o[f] = np.tensordot(w / w.sum(), c, 1)
    return o / np.linalg.norm(o, axis=-1, keepdims=True) if quat else o


def resoften(path, sig):
    """fm_pack.py ball2 ~name:0.025 : makes a finished move rounder, in the file itself"""
    b = bytearray(open(path + '.bin', 'rb').read()); m = struct.unpack_from('<I', b, 4)[0]; H = json.loads(b[8:8 + m]); nb = len(BONES)
    for n, s in sig.items():
        x = H['moves'][n]; o = 8 + m + x['at']; v = np.array([struct.unpack_from('<%dh' % (6 + 3 * nb), b, o + f * STEP) for f in range(x['n'])]); q = np.array([[get_q(v[f, 3 + 3 * i:6 + 3 * i]) for i in range(nb)] for f in range(x['n'])]); k = (x['T'], s, x.get('hit'), x['loop'])
        q, h, bl = soften(q, *k), np.round(soften(v[:, :3], *k)).astype(int), np.round(soften(v[:, -3:], *k)).astype(int)
        for f in range(x['n']): struct.pack_into('<%dh' % (6 + 3 * nb), b, o + f * STEP, *h[f], *np.concatenate([put_q(q[f, i]) for i in range(nb)]), *bl[f])
        print(n, 'rounder by', s)
    open(path + '.bin', 'wb').write(b)


def untwist(path, first='k_set', names=('k_dive', 'k_miss'), k=14):
    """fm_pack.py ball2 ~untwist : the forearms and hands of a dive began with the same look but wound up the other way round (130 degrees in the joints); now they go from the last pose of the hop by the short way to where the dive has them in picture k"""
    b = bytearray(open(path + '.bin', 'rb').read()); A = Athlete(); M = Moves(A, path); H = M.h; base = len(b) - len(M.b); X = A.X; end = M.frame(first, H['moves'][first]['n'] - 1)[1]; rad = lambda q: 2 * np.arctan2(q[:3] @ ax, q[3])
    for n, m in H['moves'].items():
        if not n.startswith(names): continue
        fr = [M.frame(n, f)[1] for f in range(k + 1)]
        for side in ('Left', 'Right'):
            ax = A.r.T0[X[side + 'Hand']]; ax = ax / np.linalg.norm(ax)
            for j in ('ForeArm', 'Hand'):
                i, c = X[side + j], BONES.index(side + j); r0 = qinv(A.r.R0[i]); w = [rad(qmul(r0, q[i])) for q in [end] + fr]; near = lambda a: (a + np.pi) % (2 * np.pi) - np.pi; a0, a1 = near(w[0]), near(w[-1])
                for f in range(k):
                    u = f / k; u = u * u * (3 - 2 * u); d = near(a0 + (a1 - a0) * u - w[f + 1]); q = qmul(fr[f][i], np.append(ax * np.sin(d / 2), np.cos(d / 2))); struct.pack_into('<3h', b, base + m['at'] + f * STEP + 6 + 6 * c, *put_q(q))
        print(n, 'arms unwound')
    open(path + '.bin', 'wb').write(b)


def job(q):
    mod, n = q; m = importlib.import_module(mod); c = m.CLIPS[n]; fps = c.get('fps', 60 if 'hit' in c or c['T'] < .7 else 30); ts, T, R, rep = bake(Athlete(), c, fps)
    if c.get('soft'): k = (c['T'], c['soft'], c.get('hit'), c.get('loop')); return n, (ts, soften(T, *k), soften(calm(R, *k[:1], (len(ts) - 1) / c['T'], *k[2:]), *k), rep)
    return n, (ts, T, calm(R, c['T'], (len(ts) - 1) / c['T'], c.get('hit'), c.get('loop')) if getattr(m, 'CALM', False) else R, rep)
def baked(clips, mod):
    import multiprocessing as mp
    with mp.Pool(2) as p: return dict(p.map(job, [(mod, n) for n in clips], 1))


def write(A, clips, path, info, keep=False):
    head = dict(bones=BONES, step=STEP, moves={}, fingers=fingers(A), rest=[round(float(x), 5) for x in A.r.T0[A.X['Hips']]], **{k: v for k, v in info.items() if k[0] != '_'}); data = b''; log = {}
    for n, (ts, T, R, rep) in baked(clips, info.pop('_mod')).items():
        c = clips[n]; log[n] = rep; po = rep['poses']; cu = [(p['curlL'][0], p['curlR'][0], p['curlL'][1], p['curlR'][1]) for p in po]; bl = [np.round(np.array(p['ball'][1:]) * 8192).astype(int) for p in po]; held = [t for t, p in zip(ts, po) if p['ball'][0] > .98]; c = {**c, 'p': [round(float(x), 3) for x in (lambda g, y, z: g + y * head['sweet'])(*A.racket(T[int(round(c['hit'] * (len(ts) - 1) / c['T']))], R[int(round(c['hit'] * (len(ts) - 1) / c['T']))]))]} if 'grip' in head and 'hit' in c else c; c = dict(c, **({'ball': [round(float(x), 3) for x in po[int(round(c['hit'] * (len(ts) - 1) / c['T']))]['ball'][1:]]} if 'hit' in c and 'ball' not in c and 'grip' not in head else {}), **(dict(held=[round(float(held[0]), 3), round(float(held[-1]), 3)]) if held else {}))
        head['moves'][n] = dict(T=round(c['T'], 4), n=len(ts), loop=int(bool(c.get('loop'))), at=len(data), **{k: v for k, v in c.items() if k not in ('T', 'loop', 'pose', 'fps', 'soft')})
        for f in range(len(ts)):
            h = np.round(T[f, A.X['Hips']] * 16384).astype(int); assert np.abs(h).max() < 32767; data += struct.pack('<3h', *h) + b''.join(struct.pack('<3h', *put_q(R[f, A.X[b]])) for b in BONES) + struct.pack('<3h', *bl[f]) + bytes(int(np.clip(round(x * 200), 0, 255)) for x in cu[f])
    if keep:                                                     # the other moves come over from the finished file, byte for byte
        b = open(path + '.bin', 'rb').read(); m = struct.unpack_from('<I', b, 4)[0]; old = json.loads(b[8:8 + m]); mv = {}
        for n, x in old['moves'].items():
            if n not in head['moves']: mv[n] = dict(x, at=len(data)); data += b[8 + m + x['at']:8 + m + x['at'] + x['n'] * STEP]
        head['moves'] = {**mv, **head['moves']}
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); os.makedirs(os.path.dirname(path), exist_ok=True); open(path + '.bin', 'wb').write(b'FOXM' + struct.pack('<I', len(h)) + h + data)
    json.dump({n: {k: v for k, v in m.items() if k not in ('at', 'n')} for n, m in head['moves'].items()}, open(path + '.json', 'w'), indent=1); return head, log


class Moves:
    """reads the file as the game does"""
    def __init__(s, A, path): b = open(path + '.bin', 'rb').read(); n = struct.unpack_from('<I', b, 4)[0]; s.h = json.loads(b[8:8 + n]); s.b = b[8 + n:]; s.A = A
    def frame(s, name, f):
        A, m = s.A, s.h['moves'][name]; o = m['at'] + f * STEP; v = struct.unpack_from('<%dh' % (3 + 3 * len(BONES)), s.b, o); T, R = A.r.T0.copy(), A.r.R0.copy(); T[A.X['Hips']] = np.array(v[:3]) / 16384
        for i, b in enumerate(BONES): R[A.X[b]] = get_q(v[3 + 3 * i:6 + 3 * i])
        for k, side in enumerate(('Left', 'Right')):
            for i, _, _ in A.fing[side]:
                c = s.b[o + STEP - 4 + k + 2 * ('Index' in A.r.name[i])] / 200; *ax, most = s.h['fingers'][A.r.name[i].split(':')[-1]]; R[i] = qmul(A.r.R0[i], axis(np.array(ax), most * c))
        s.ball = np.array(struct.unpack_from('<3h', s.b, o + STEP - 10)) / 8192; return T, R
    def at(s, name, t):
        m = s.h['moves'][name]; x = t / m['T'] * (m['n'] - 1); x = x % (m['n'] - 1) if m['loop'] else min(max(x, 0), m['n'] - 1); f = min(int(x), m['n'] - 2); (T, R), (T2, R2) = s.frame(name, f), s.frame(name, f + 1); w = x - f
        return T + (T2 - T) * w, np.array([slerp(a, b, w) for a, b in zip(R, R2)])


if __name__ == '__main__':
    if '~untwist' in sys.argv: untwist(os.path.join(ROOT, OUT[sys.argv[1]][0])); sys.exit()
    if any(q[0] == '~' for q in sys.argv[2:]): resoften(os.path.join(ROOT, OUT[sys.argv[1]][0]), {q[1:].split(':')[0]: float(q.split(':')[1]) for q in sys.argv[2:]}); sys.exit()
    A = Athlete(); path, mod = OUT[sys.argv[1]]; M = importlib.import_module(mod); path = os.path.join(ROOT, path); C = {k: v for k, v in M.CLIPS.items() if len(sys.argv) < 3 or k in [q.strip('+') for q in sys.argv[2:]]}; info = M.info(A, C) if hasattr(M, 'info') else {}; h, log = write(A, C, path, {**info, '_mod': mod}, any(q[0] == '+' for q in sys.argv[2:]))
    print(os.path.getsize(path + '.bin'), 'bytes'); [print('%-16s' % n, h['moves'][n]['n'], 'frames; not reached (m):', {k: round(float(v), 3) for k, v in r['miss'].items() if v > .012}, 'fastest', [(k, round(v, 1)) for k, v in r['turn']]) for n, r in log.items()]
