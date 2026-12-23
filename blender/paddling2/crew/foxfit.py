"""Does anything poke through the vest? python foxfit.py <pose.json> <body.glb> <vest.glb>: per pose the points of the vest that sink into the body, and the shirt's points that stand out of the panels (mm at his size in the game)"""
import json, sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import foxlook as F
J = json.load(open(sys.argv[1])); B, G = F.mesh(sys.argv[2]), F.mesh(sys.argv[3]); nm = J['names']; W = np.zeros((len(B['POSITION']), len(nm)))
for k in range(4): np.add.at(W, (np.arange(len(W)), B['JOINTS_0'][:, k].astype(int)), B['WEIGHTS_0'][:, k])
arm = W[:, [i for i, n in enumerate(nm) if 'Arm' in n or 'Hand' in n]].sum(1); body = W[:, [i for i, n in enumerate(nm) if n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'RightShoulder')]].sum(1); P = B['POSITION']; low = W[:, [i for i, n in enumerate(nm) if 'ForeArm' in n or 'Hand' in n or 'Head' in n or 'Leg' in n]].sum(1); on = np.nonzero((low < .3) & (P[:, 1] > .42) & (P[:, 1] < .60) & (np.abs(P[:, 0] - .088) < .068))[0]
for n, M in J['poses'].items():
    V, _ = F.bend(B, M); X, NX = F.bend(G, M); T = B['I'][(arm[B['I']].mean(1) < .75)]; a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; fn = np.cross(b - a, c - a); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)

    def hit(o, d, T3, far):                                                # first triangle along d
        a, e1, e2 = T3; p = np.cross(d, e2); dt = (e1 * p).sum(1); ok = np.abs(dt) > 1e-14; iv = 1 / np.where(ok, dt, 1); s = o - a; u = (s * p).sum(1) * iv; q = np.cross(s, e1); v = (q @ d) * iv; t = (e2 * q).sum(1) * iv; ok &= (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6) & (t < far); return (t[ok].min(), np.nonzero(ok)[0][t[ok].argmin()]) if ok.any() else (None, None)
    TB = (a, b - a, c - a); out = []
    for i in range(len(X)):                                                # a vest point under the skin: outward it meets the body from inside
        t, k = hit(X[i], NX[i], TB, .025)
        if t is not None and fn[k] @ NX[i] > .2: out.append((t * 1000, i))
    q = G['I']; TG = (X[q[:, 0]], X[q[:, 1]] - X[q[:, 0]], X[q[:, 2]] - X[q[:, 0]]); gn = np.cross(TG[1], TG[2]); gn /= np.maximum(np.linalg.norm(gn, axis=1, keepdims=True), 1e-12); Nb = F.bend(B, M)[1]; pok = []
    for i in on:                                                           # a shirt point outside: inward it meets the panel's outer side
        t, k = hit(V[i], -Nb[i], TG, .05)
        if t is not None and gn[k] @ Nb[i] > .5: pok.append((round(t * 1000, 1), [round(float(x), 3) for x in P[i]]))
    pok.sort(reverse=True); out.sort(reverse=True); vis = [(round(d, 1), [round(float(x), 3) for x in G['POSITION'][i]]) for d, i in out if d > 3]
    print(f'{n:6} vest under the shirt {len(vis):3} worst {vis[:2]}   shirt outside {len(pok):3} worst {pok[:2]}')
