"""python touch_check.py : how deep does a hand go into the things of touch.glb (without Blender)? For every thing, person and hand: the skin point that is deepest in anything else than the grip itself, in mm (minus = inside), and in which material"""
import json, os, numpy as np, touch_build as T, gad_hold, gad_left
from gad_lib import *
def near(P, A, B, C):      # for every point: distance to the surface and on which side of it
    ab, ac = B - A, C - A; n = U(np.cross(ab, ac)); best = np.full(len(P), 9.); side = np.ones(len(P)); which = np.zeros(len(P), int); d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); den = d00 * d11 - d01 ** 2
    for i in range(len(A)):
        v = P - A[i]; h = v @ n[i]; d20, d21 = v @ ab[i], v @ ac[i]; b = (d11[i] * d20 - d01[i] * d21) / den[i]; c = (d00[i] * d21 - d01[i] * d20) / den[i]; ins = (b >= 0) & (c >= 0) & (b + c <= 1); d = np.where(ins, abs(h), 9.)
        for O_, E in ((A[i], ab[i]), (A[i], ac[i]), (B[i], C[i] - B[i])): t = np.clip(((P - O_) @ E) / (E @ E), 0, 1); d = np.minimum(d, np.linalg.norm(P - O_ - t[:, None] * E, axis=1))
        k = d < best - 1e-7; best[k] = d[k]; side[k] = np.where(h[k] < 0, -1, 1); which[k] = i
    return best * side, which
SKIN = {}
for w, z in (('a', .102), ('b', .104)):
    for s, m in (('R', gad_hold.hold), ('L', gad_left.hold)): h, _, _, P, p = m(w, z); SKIN[w, s] = P @ T.qm(h['q']).T
J = T.holds(); worst = 0
for t in T.tree():
    n = t['name']; H = J[n]; A, B, C, M = [], [], [], []
    for k in t['kids']:
        if k['name'].endswith('_far'): continue
        o = np.zeros(3) if (k['name'].endswith('_move') and H['node'] == 'move') else k.get('at'); R = None if k['name'].endswith('_move') else (T.qm(k['q']) if k.get('q') is not None else None); X = np.zeros(3) if o is None else np.asarray(o, float)
        if H['node'] == 'move' and not k['name'].endswith('_move'): continue      # (what does not turn with the hands is looked at in the pictures)
        for mat, V, N, F in k['mesh'].parts(): V = (V if R is None else V @ R.T) + X; A.append(V[F[:, 0]]); B.append(V[F[:, 1]]); C.append(V[F[:, 2]]); M += [mat] * len(F)
    A, B, C = map(np.concatenate, (A, B, C)); M = np.array(M); mid = (A + B + C) / 3; c0 = np.array(H['at'])
    grip = (M == 'dark') & np.array([min(np.linalg.norm(x - c0 * [s, 1, 1]) for s in (1, -1)) < .13 for x in mid]); far = np.array([min(np.linalg.norm(x - c0 * [s, 1, 1]) for s in (1, -1)) > .32 for x in mid]); u = ~grip & ~far
    for w in 'ab':
        for s in 'LR': h = H[w][s]; X = SKIN[w, s] @ T.qm(h['q']).T + h['p']; d, k = near(X, A[u], B[u], C[u]); i = d.argmin(); worst = min(worst, d[i]); print(f"{n:7s} {w} {s}  {d[i] * 1000:6.1f} mm  {M[u][k[i]]:7s} at {np.round(X[i], 3)}")
print('deepest', round(worst * 1000, 1), 'mm')
