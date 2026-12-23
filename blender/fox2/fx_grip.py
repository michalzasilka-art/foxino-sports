"""how his right hand sits on the racket's handle (radius 25 mm in the game = 16.1/1000 of his height): distance of the hand's skin from the handle's middle line, by finger. python fx_grip.py <folder>"""
import sys, numpy as np, fx_rig as R
from fx_see import MOVES
D = sys.argv[1]; Q = np.load(D + '/parts-tennis.npz'); V, N, T, p, J, Wt = [Q[k] for k in ('V', 'N', 'T', 'p', 'J', 'W')]; mv = R.Moves(R.REPO + '/' + MOVES['tennis']); fur = np.unique(T[p == 'fur']); dom = np.array(R.NAMES)[J[np.arange(len(V)), Wt.argmax(1)]]; hand = fur[np.char.startswith(dom[fur].astype(str), 'RightHand')]
for n, t in (('ready', 0), ('fore', .16), ('back', .16), ('serve', 1.15), ('smash', .62), ('stand', .5)):
    P = mv.at(n, t); v, _ = R.skin(V[hand], N[hand], J[hand], Wt[hand], P); G = mv.grip(P); a = G[:3, 3] - R.C; u = R.unit(G[:3, 1]); s = (v - a) @ u; d = np.linalg.norm(v - a - s[:, None] * u, axis=1) * 1000; o = {}
    for k in ('RightHandThumb', 'RightHandIndex', 'RightHandMiddle', 'RightHandPinky', 'RightHand'):
        m = (dom[hand] == k) if k == 'RightHand' else np.char.startswith(dom[hand].astype(str), k); o[k[9:] or 'palm'] = f'{d[m].min():.1f} (at {s[m][d[m].argmin()] * 1000:.0f})'
    print(n, 'curl', np.round(np.frombuffer(mv.b, 'u1', 4, mv.o + mv.m[n]['at'] + int(t / mv.m[n]['T'] * (mv.m[n]['n'] - 1)) * mv.H['step'] + mv.H['step'] - 4) / 200, 2).tolist(), o)
