"""python tn_strips.py <out folder> [name ...]: one strip for every moment of the real game: finds the moment by itself (tn_sim.mjs), draws it through the game's lens (tn_film.py). SIZE=390x664 (default) or 844x390 ..."""
import re, subprocess, sys, json, os, tempfile
from tn_film import *
SIM = os.path.join(HERE, 'tn_sim.mjs'); W0, H0 = os.environ.get('SIZE', '390x664').split('x')
# name: (script, plan of the game after each right answer, player, move to look for, n-th time, seconds before, seconds after, pictures, views)
ASK = 'serve;ask:ok:1.6;ask:ok:1.6;ask:ok:1.6;ask:ok:1.6;ask:ok:1.6;ask:ok:1.6'
M = {'01-rally-forehand': (ASK, None, 'a', 'fore', 1, .9, .85, 8, 'fox'), '02-rally-backhand': (ASK + ';ask:ok:1.6;ask:ok:1.6', None, 'a', 'back', 0, .9, .85, 8, 'fox'),
     '03-waiting-for-the-answer': ('serve;ask:ok:4.2', 'back,back,back', 'a', 'wait|aim', 0, -.6, 4.0, 8, 'fox'), '04-running-to-the-ball': (ASK, None, 'a', 'wait|side', 1, .1, .85, 8, 'fox'),
     '05-serve': ('serve;play:2', None, 'a', 'serve', 0, .1, 1.7, 8, 'fox'), '06-smash': ('serve;ask:ok:1.6;ask:ok:1.6;play:4', 'back,smash,smash', 'a', 'smash', 0, .5, 1.6, 8, 'fox'),
     '07-dive': ('serve;ask:ok:5.7;play:3', 'back,back', 'a', 'dive', 0, .15, 1.6, 8, 'fox'), '08-wrong-answer': ('serve;ask:no:1.6;play:3', 'back,back', 'a', 'miss', 0, .3, 1.8, 8, 'fox'), '09-too-late': ('serve;ask:wait;play:3', 'back,back', 'a', 'late', 0, .3, 1.4, 8, 'fox'),
     '10-rob-forehand': (ASK, None, 'b', 'fore', 0, .5, .95, 8, 'rob'), '11-rob-backhand': (ASK, None, 'b', 'back', 0, .5, .95, 8, 'rob'), '12-rob-runs': (ASK, None, 'b', 'wait|side', 1, .1, .8, 8, 'rob'), '13-rob-waits': ('serve;ask:ok:4.2', 'back,back,back', 'b', 'ready', 1, -.8, 3.0, 8, 'rob'),
     '14-foxino-wins': ('serve;play:1;end:win;play:3', None, 'a', 'win', 0, .0, 2.2, 8, 'fox'), '15-foxino-sad': ('serve;play:1;end:lose;play:3', None, 'a', 'sad', 0, .0, 2.2, 8, 'fox'), '16-serve-wait': ('serve;play:1', None, 'a', 'bounce', 0, .0, 1.0, 8, 'fox'),
     '17-point-fist': ('serve;ask:ok:1.6;play:4', 'ace', 'a', 'fist', 0, .2, 1.1, 8, 'fox'), '18-rob-reaches': ('serve;ask:ok:1.6;play:4', 'back,pass', 'b', 'reach', 0, .3, 1.3, 8, 'rob'), '19-rob-surprised': ('serve;ask:ok:1.6;play:4', 'back,smash', 'b', 'oops|wow', 0, .2, 1.8, 8, 'rob')}
def sim(out, script, plan, shots='', seed='1'): e = dict(os.environ, SHOTS=shots); e.pop('PLAN', None); (e.update(PLAN=plan) if plan else None); r = subprocess.run(['node', SIM, out, script, W0, H0, seed], env=e, capture_output=True, text=True); return r.stdout + r.stderr


def moment(name, tmp, seed='1'):
    sc, plan, w, mv, k, b, a, n, views = M[name]; log = sim(tmp, sc, plan, seed=seed); D = json.load(open(tmp + '/frames.json')); R = D['rows']; T = [i for i in range(1, len(R)) if re.match(mv, R[i][w]['n']) and not re.match(mv, R[i - 1][w]['n'])]
    if len(T) <= k: print(name, 'not found', len(T), log[-300:]); return None
    t0 = max(0, R[T[k]]['t'] - b); sim(tmp, sc, plan, f'every:{(a + b) / (n - 1):.4f}:{t0:.4f}:{t0 + a + b:.4f}', seed); return Film(tmp), views


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp().replace(chr(92), '/')
    for name in sys.argv[2:] or M:
        name = next(q for q in M if name in q); r = moment(name, tmp)
        if not r: continue
        F, v = r; up = int(H0) > int(W0); w = 190 if up else 250; n = len(F.D['shots']); K.sheet(f'{out}/{name}.png', [[F.shot(i, w, 'game', None if not up else int(w * 1.15)) for i in range(n)]] * 0 + [[F.shot(i, w, v, int(w * 1.15)) for i in range(n)]]); q = M[name][2]; print(name, '|', ' '.join(f"{F.D['rows'][s['row']][q]['n']}:{F.D['rows'][s['row']][q]['ft']:.2f}" for s in F.D['shots'])); F.b._mmap.close() if hasattr(F.b, '_mmap') else None; del F
