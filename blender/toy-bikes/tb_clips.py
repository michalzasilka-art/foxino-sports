"""Make the new bike clips of one rider and keep them: python tb_clips.py <folder with <rider>-dec.glb> <rider> [clip ...]   (numpy only)
Writes <rider>-moves.pkl = {clip: (seconds, {(node name, path): values per key})}; tb_pack.py puts them into the ride files."""
import os, pickle, sys, time
import numpy as np
from tb_move import *


def scale(B, folder): F = Body(Rider(f'{folder}/foxino-dec.glb')); return tuple(float(np.clip(a / b, .7, 1.3)) for a, b in zip(B.len, F.len))


def tracks(B, P, more=()):
    """more = other nodes that turn (the fall opens the hands). every track 'ready' has (a missing one would let that part fall back to its rest pose in a mix), the shoulders and the bike's own shift. The fork is not in it: the code turns it"""
    r = B.r; want = [(n, p) for n, p, *_ in r.channels(BASE)]; want += [(B.X[b], 'rotation') for b in JOINTS if (B.X[b], 'rotation') not in want]; want += [(B.bike, 'translation')] + [(i, 'rotation') for i in more]; T, R = np.array([p[0] for p in P]), np.array([p[1] for p in P]); out = {}
    for n, p in want:
        v = T[:, n].copy() if p == 'translation' else R[:, n] / np.linalg.norm(R[:, n], axis=1, keepdims=True)
        if p == 'rotation':
            for i in range(1, len(v)):
                if (v[i] * v[i - 1]).sum() < 0: v[i] = -v[i]
        out[(r.name[n], p)] = v
    S = np.array(list({n for n, p in want if p == 'rotation'})); rest = [i for i in range(len(r.name)) if i not in S and 1 - np.abs((R[:, i] * r.R0[i]).sum(1)).min() > 1e-6]; assert not rest, [r.name[i] for i in rest]      # (nothing may turn without a track)
    return out


def fall(B, who, folder, C):
    """the fall, solved from the finished deep landing"""
    from tb_fall import Fall, AIR, FALL
    r, (sec, tr) = B.r, C['land_deep']; land = []
    for i in range(len(next(iter(tr.values())))):
        T, R = r.T0.copy(), r.R0.copy()
        for (n, p), v in tr.items(): (T if p == 'translation' else R)[r.name.index(n)] = v[i]
        land.append((T, R))
    F = Fall(r, who, land); f, _ = F.fall(); a, _ = F.air(f[0]); print(who, 'fall: hands reach', round(float(F.p.reach), 2)); return {'wipeout_air': (AIR, tracks(B, a, F.p.fing)), 'wipeout_fall': (FALL, tracks(B, f, F.p.fing))}


if __name__ == '__main__':
    D, who = sys.argv[1:3]; t0 = time.time(); B = Body(Rider(f'{D}/{who}-dec.glb')); k = scale(B, D); only = sys.argv[3:]; saved = pickle.load(open(f'{D}/{who}-moves.pkl', 'rb')) if os.path.exists(f'{D}/{who}-moves.pkl') else {}
    def first(c):
        T, R = B.r.T0.copy(), B.r.R0.copy()
        for (n, p), v in saved[c][1].items(): (T if p == 'translation' else R)[B.r.name.index(n)] = v[0]
        return T, R
    C = all_clips(B, who, k, only or None, first) if not only or set(only) - {'fall'} else {}; out = {}
    for n, (P, REF, F, sec) in C.items():
        tr = tracks(B, P); out[n] = (sec, tr); fps = (len(P) - 1) / sec; big = {}
        for (node, p), v in tr.items():
            if p == 'rotation' and len(v) > 3: w = qlog(qmul(qinv(v[:-1]), v[1:])) * fps; big[node.replace(MX, '')] = (np.degrees(np.linalg.norm(w, axis=1).max()), np.degrees(np.linalg.norm(np.diff(w, axis=0), axis=1).max()) * fps)
        f = sorted(big.items(), key=lambda q: -q[1][1])[:3]; print(who, n, 'keys', len(P), 'slip mm', slips(B, P, REF, F), 'seam', round(float(max(np.abs(P[0][0] - P[-1][0]).max(), np.abs(P[0][1] - P[-1][1]).max())), 5), 'fastest (deg/s, deg/s2)', [(a, round(b[0]), round(b[1])) for a, b in f], flush=True)
    old = pickle.load(open(f'{D}/{who}-moves.pkl', 'rb')) if sys.argv[3:] and os.path.exists(f'{D}/{who}-moves.pkl') else {}; new = {**old, **out}
    if not only or 'fall' in only: new.update(fall(B, who, D, new))
    pickle.dump(new, open(f'{D}/{who}-moves.pkl', 'wb')); print(who, round(time.time() - t0), 's')
