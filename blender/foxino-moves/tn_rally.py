"""python tn_rally.py <out.png> <root of a version> ... : the same piece of a rally (Foxino forehand, Rob, Foxino backhand) out of the real game of each version, a picture every STEP (0.05) seconds, one block of rows per version.
WIDE=1: both players in the game's own lens; else whoever plays, seen closer"""
import sys, os, json, tempfile
from tn_strips import *
STEP = float(os.environ.get('STEP', .05)); COLS = int(os.environ.get('COLS', 14)); SC = 'serve;' + ';'.join(['ask:ok:1.6'] * 5)


def rally(root, tmp):
    os.environ['ROOT'] = root
    for seed in range(1, 30):
        sim(tmp, SC, 'back,back,back,back,back,back', seed=str(seed)); D = json.load(open(tmp + '/frames.json')); H = D['hits']
        for a, b, c in zip(H, H[1:], H[2:]):
            if (a['w'], b['w'], c['w']) == ('a', 'b', 'a') and a['n'] == 'fore' and c['n'] == 'back' and c['t'] - a['t'] < 3.4 and not any(r['ask'] for r in D['rows'] if a['t'] + .3 < r['t'] < c['t'] + .4):
                t0, t1 = a['t'] - .55, c['t'] + .5; print(root[-30:], 'seed', seed, 'hits', a['t'], b['t'], c['t']); n = int(round((t1 - t0) / STEP)) + 1; sim(tmp, SC, 'back,back,back,back,back,back', f'every:{STEP}:{t0:.4f}:{t0 + STEP * (n - 1) + 1e-4:.4f}', str(seed)); return Film(tmp), n, [h['t'] - t0 for h in (a, b, c)]


if __name__ == '__main__':
    G = []
    for root in sys.argv[2:]:
        tmp = tempfile.mkdtemp().replace(chr(92), '/'); r = rally(root, tmp)
        if not r: print('no such rally in', root); continue
        F, n, h = r; pics = []
        for i in range(n): t = i * STEP; v = 'rob' if h[0] + .45 < t < h[1] + .3 else 'fox'; pics.append(F.shot(i, 104, 'game', 177) if os.environ.get('WIDE') else F.shot(i, 110, v, 128))
        while len(pics) % COLS: pics.append(np.ones_like(pics[0]))
        G += [pics[i:i + COLS] for i in range(0, len(pics), COLS)] + ([[np.ones((14, pics[0].shape[1], 3))] * COLS] if root != sys.argv[-1] else [])
    K.sheet(sys.argv[1], G)
