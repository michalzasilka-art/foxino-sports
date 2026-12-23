"""python fm_pack.py ball|tennis [name ...]: bakes (+name: only this move new, the others stay as they are in the file) the moves, writes the small file for foxmoves.js and its list (json), then reads the file back.
File: 'FOXM', length of the head (u32), head (json, filled up to 4 bytes), then for every move and frame: hips (3 x i16), 22 turns (3 x i16: the three smaller parts of the quaternion, bits 0-1 of the first two = which part is missing), ball (3 x i16, metres * 8192, from the root), fingers left, right, pointing finger left, right (4 x u8)."""
from fm_pose import *
import json, struct, importlib
BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [a + b for a in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]; STEP = 6 + 6 * len(BONES) + 6 + 4; Q15 = 32767 / np.sqrt(.5) * .999
OUT = dict(ball=('penalty/models/pk2/foxino-ball', 'fm_ball'), tennis=('sports/tennis/models2/foxino-tennis', 'fm_tennis'), tennis3=('sports/tennis/models2/foxino-tennis3', 'fm_tennis3')); ROOT = os.path.normpath(os.path.join(HERE, '../..'))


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


def job(q):
    mod, n = q; m = importlib.import_module(mod); c = m.CLIPS[n]; fps = c.get('fps', 60 if 'hit' in c or c['T'] < .7 else 30); ts, T, R, rep = bake(Athlete(), c, fps)
    return n, (ts, T, calm(R, c['T'], (len(ts) - 1) / c['T'], c.get('hit'), c.get('loop')) if getattr(m, 'CALM', False) else R, rep)
def baked(clips, mod):
    import multiprocessing as mp
    with mp.Pool(2) as p: return dict(p.map(job, [(mod, n) for n in clips], 1))


def write(A, clips, path, info, keep=False):
    head = dict(bones=BONES, step=STEP, moves={}, fingers=fingers(A), rest=[round(float(x), 5) for x in A.r.T0[A.X['Hips']]], **{k: v for k, v in info.items() if k[0] != '_'}); data = b''; log = {}
    for n, (ts, T, R, rep) in baked(clips, info.pop('_mod')).items():
        c = clips[n]; log[n] = rep; po = rep['poses']; cu = [(p['curlL'][0], p['curlR'][0], p['curlL'][1], p['curlR'][1]) for p in po]; bl = [np.round(np.array(p['ball'][1:]) * 8192).astype(int) for p in po]; held = [t for t, p in zip(ts, po) if p['ball'][0] > .98]; c = {**c, 'p': [round(float(x), 3) for x in (lambda g, y, z: g + y * head['sweet'])(*A.racket(T[int(round(c['hit'] * (len(ts) - 1) / c['T']))], R[int(round(c['hit'] * (len(ts) - 1) / c['T']))]))]} if 'grip' in head and 'hit' in c else c; c = dict(c, **({'ball': [round(float(x), 3) for x in po[int(round(c['hit'] * (len(ts) - 1) / c['T']))]['ball'][1:]]} if 'hit' in c and 'ball' not in c and 'grip' not in head else {}), **(dict(held=[round(float(held[0]), 3), round(float(held[-1]), 3)]) if held else {}))
        head['moves'][n] = dict(T=round(c['T'], 4), n=len(ts), loop=int(bool(c.get('loop'))), at=len(data), **{k: v for k, v in c.items() if k not in ('T', 'loop', 'pose', 'fps')})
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
    A = Athlete(); path, mod = OUT[sys.argv[1]]; M = importlib.import_module(mod); path = os.path.join(ROOT, path); C = {k: v for k, v in M.CLIPS.items() if len(sys.argv) < 3 or k in [q.strip('+') for q in sys.argv[2:]]}; info = M.info(A, C) if hasattr(M, 'info') else {}; h, log = write(A, C, path, {**info, '_mod': mod}, any(q[0] == '+' for q in sys.argv[2:]))
    print(os.path.getsize(path + '.bin'), 'bytes'); [print('%-16s' % n, h['moves'][n]['n'], 'frames; not reached (m):', {k: round(float(v), 3) for k, v in r['miss'].items() if v > .012}, 'fastest', [(k, round(v, 1)) for k, v in r['turn']]) for n, r in log.items()]
