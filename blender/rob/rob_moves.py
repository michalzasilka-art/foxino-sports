"""Rob's tennis moves (and with the word "ball" in front of the others his football moves, rob_ball3.py) without Blender (Blender E): his solver is plain numpy, only the mesh needs Blender, and the mesh does not change.
   python rob_moves.py check [name ...]             fastest turn of a joint per 1/60 s, touching parts, racket in the body, reach, the hit
   python rob_moves.py film <out.png> <name> [t0 t1 n] [yaw] ...    a strip of a clip (rob_film.cjs with a stand-in racket)
   python rob_moves.py pack                         -> sports/tennis/models2/rob-tennis3.bin (+ .json to read)
File: 'ROBM', length of the head (u32), head (json, filled up to 4 bytes), then for every move and frame: hips, wrist L, wrist R (9 x i16, metres * 8192), 29 turns (3 x i16: the three smaller parts of the quaternion, bit 0 of the first two = which part is missing)."""
import json, os, struct, subprocess, sys, tempfile, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rob_pose as RP
from rob_model import AT, BONES
BALL = sys.argv[1:2] == ['ball']; sys.argv[1:2] = [] if BALL else sys.argv[1:2]
if BALL: import rob_ball3 as T3
else: import rob_tennis3 as T3
OUT = os.path.normpath(os.path.join(HERE, '../../penalty/models/pk2/rob-ball3' if BALL else '../../sports/tennis/models2/rob-tennis3')); ORDER = ['Hips', 'WristL', 'WristR'] + [b for b in BONES if b not in ('Root', 'Hips', 'WristL', 'WristR')]; Q15 = 32767 / np.sqrt(.5) * .999; STEP = 18 + 6 * len(ORDER)


def ang(a, b): return np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1)))
def put_q(q): k = int(np.argmax(np.abs(q))); q = q if q[k] >= 0 else -q; v = np.round(np.delete(q, k) * Q15 / 2).astype(int) * 2; v[0] += k & 1; v[1] += k >> 1; return v


def check(names):
    for c in T3.clips():
        if names and c.name.replace('tn_', '') not in names: continue
        R = RP.solved(c); Q = RP.turns(R); w = sorted(((float(a), b, round(i / RP.FPS, 2)) for b in Q for i, a in enumerate(ang(Q[b][:-1], Q[b][1:]) / 2)), reverse=True); seen, top = set(), []
        for a, b, t in w:
            if b not in seen and a > 9 and 'Antenna' not in b: seen.add(b); top.append(f'{b} {a:.0f}@{t}')
        h = c.marks.get('hit'); print(f"{c.name:14s} {c.length:.2f}s low {min(R['low']):.3f}", '| fast', ' '.join(top[:6]), '| touch', RP.touching(R), '| racket', RP.racket_check(R), '| miss', R['miss'], '| hit ' + str(np.round(RP.racket_at(R, int(round(h * RP.FPS))), 3)) if h else '')


def glb(path, clips):
    m, b = types.ModuleType('mathutils'), types.ModuleType('mathutils.bvhtree'); m.Vector = b.BVHTree = None; sys.modules.update({'mathutils': m, 'mathutils.bvhtree': b}); import rob_build; rob_build.ao = None; rob_build.write(path, clips, 'robot', True)


def film(out, a):
    name = a[0]; c = next(c for c in T3.clips() if c.name in (name, 'tn_' + name)); t0, t1, n = (float(a[1]), float(a[2]), int(a[3])) if len(a) > 3 else (0, c.length, 12); p = os.path.join(tempfile.mkdtemp(), 'r.glb'); glb(p, [c])
    subprocess.check_call(['node', os.path.join(HERE, 'rob_film.cjs'), p, out, c.name, 't=' + ','.join(f'{t0 + (t1 - t0) * i / (n - 1):.4f}' for i in range(n)), 'yaw=' + (a[4] if len(a) > 4 else '0'), 'w=170', 'h=220', 'lod=1', 'dist=5', f'cols={n if n < 13 else 12}', *a[5:]])


def pack():
    head, data = dict(bones=ORDER, step=STEP, fps=RP.FPS, moves={}), b''
    for c in T3.clips():
        R = RP.solved(c); Q = RP.turns(R); n = len(R['t']); m = {k: v for k, v in c.marks.items() if k not in ('hit', 'toss')}
        if 'hit' in c.marks: m.update(hit=round(c.marks['hit'], 5), p=[round(float(x), 4) for x in RP.racket_at(R, int(round(c.marks['hit'] * RP.FPS)))])
        head['moves'][c.name.replace('tn_', '')] = dict(T=c.length, n=n, at=len(data), loop=int(c.loop), face=c.face, **m)
        for i in range(n):
            P = [R['hips'][i]] + [AT['Wrist' + s] - AT['Fore' + s] - (0, R['off'][i].get(s, 0.), 0) for s in 'LR']; data += struct.pack('<9h', *np.round(np.concatenate(P) * 8192).astype(int)) + b''.join(struct.pack('<3h', *put_q(Q[b][i])) for b in ORDER)
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(OUT + '.bin', 'wb').write(b'ROBM' + struct.pack('<I', len(h)) + h + data); json.dump({n: {k: v for k, v in m.items() if k not in ('at', 'n')} for n, m in head['moves'].items()}, open(OUT + '.json', 'w', newline='\n'), indent=1); print(len(head['moves']), 'moves', 8 + len(h) + len(data), 'bytes')


if __name__ == '__main__':
    a = sys.argv[1:]
    check(a[1:]) if a[0] == 'check' else film(a[1], a[2:]) if a[0] == 'film' else pack()
