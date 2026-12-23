"""python tn_measure.py <folder of tn_sim.mjs> ...: what is wrong in the game itself, in numbers: feet that slide while they are on the ground, jumps between two moves, how long he stands like a statue, how far the strings are from the ball at the hit, how far his eyes are off the ball"""
import json, sys, numpy as np
from collections import defaultdict
FEET = dict(fox=(('LeftToeBase', 'LeftFoot'), ('RightToeBase', 'RightFoot')), rob=(('FootL', 'FootL'), ('FootR', 'FootR')))
def runs(D, w):
    R = D['rows']; T = np.array([r['t'] for r in R]); kind = 'fox' if 'LeftFoot' in R[0][w]['J'] else 'rob'; J = {n: np.array([r[w]['J'][n] for r in R]) for n in R[0][w]['J']}; name = [r[w]['n'] for r in R]; ts = np.array([max(r['ts'], .05) for r in R]); return R, T, kind, J, name, ts
if __name__ == '__main__':
    for w, who in (('a', 'FOXINO'), ('b', 'ROB')):
        slide, secs, snap, still, look, dist, jump = defaultdict(float), defaultdict(float), defaultdict(lambda: (0, '')), defaultdict(float), defaultdict(list), [], defaultdict(lambda: (0, ''))
        for f in sys.argv[1:]:
            D = json.load(open(f + '/frames.json')); dist += [(round(float(np.linalg.norm(h['d'])) * 100), h['n'], h['sp']) for h in D['hits'] if h['w'] == w]; R, T, kind, J, name, ts = runs(D, w); dt = 1 / 60; low = {}
            for a, b in FEET[kind]:
                P = J[a]; y0 = np.percentile(P[:, 1], 5); on = (P[1:, 1] < y0 + .018) & (P[:-1, 1] < y0 + .018); v = np.linalg.norm((P[1:] - P[:-1])[:, [0, 2]], axis=1) / dt / ts[1:]
                for i in np.nonzero(on)[0]: slide[name[i + 1]] += v[i] * dt * ts[i + 1] / 2; low[name[i + 1]] = 1
            allJ = np.stack([J[n] for n in J], 1); sp = np.linalg.norm(allJ[1:] - allJ[:-1], axis=2).max(1) / dt / ts[1:]
            for i in range(1, len(R)):
                n = name[i]; secs[n] += dt * ts[i]; tu = R[i][w]['turn'][0] / ts[i]
                if tu > snap[n][0]: snap[n] = (round(tu, 1), f"{R[i][w]['turn'][1]} at {R[i]['t']:.2f}")
                if name[i] != name[i - 1] and tu > 0: k = name[i - 1] + ' > ' + name[i]; m = max(R[j][w]['turn'][0] / ts[j] for j in range(i, min(i + 8, len(R)))); jump[k] = max(jump[k], (round(m, 1), f"{R[i]['t']:.2f}"))
                if sp[i - 1] < .12: still[n] += dt * ts[i]
                b = np.array(R[i]['ball']); h = J['Head'][i]; d = b - h; L = np.linalg.norm(d)
                if R[i]['mode'] in ('fly', 'toss') and L > .5: look[n].append(np.degrees(np.arccos(np.clip(d @ np.array(R[i][w]['face']) / L, -1, 1))))
                pass
        print(f'\n{who}\nmove        seconds  feet slide m/s   like a statue   eyes off the ball   fastest turn in one frame')
        for n in sorted(secs, key=lambda n: -secs[n]): print(f'{n:11s} {secs[n]:6.1f}   {slide[n] / max(secs[n], .01):8.2f}      {still[n] / max(secs[n], .01) * 100:6.0f} %       {np.mean(look[n]) if look[n] else 0:6.0f} deg          {snap[n][0]:5.1f} deg {snap[n][1]}')
        print('strings to ball at the hit (cm, and how fast he still slides, m/s):', ', '.join(f'{n} ' + '/'.join(f'{d} cm {v}' for d, m, v in dist if m == n) for n in sorted({x[1] for x in dist}))); print('hardest changes (degrees in one frame):', ', '.join(f'{k} {v[0]} ({v[1]} s)' for k, v in sorted(jump.items(), key=lambda q: -q[1][0])[:14]))
