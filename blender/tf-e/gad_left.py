"""the left hands of Foxino (a) and Rob (b) round the same grip: python gad_left.py -> hands/hold_left.json (the same way as gad_hold.py, in the mirror; every finger is closed on the left hand's own skin)"""
import os, json, numpy as np, gad_rig as G, gad_hold as H
from gad_rig import *
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(HERE + '/hands/rigL.json')); MX = np.diag([-1., 1, 1])
RIGHT = {w: Hand(w) for w in 'ab'}      # (made from the right hand's file, before the other one is laid under it)
def left(w):
    o = L[w]; o['skins'] = [s for s in o['skins'] if s['n'] == 'FoxinoFur' or s['n'].startswith('mesh_0')]; keep = G.R[w]; G.R[w] = o; o.setdefault('fingers', keep.get('fingers')); h = Hand(w); G.R[w] = keep; r = RIGHT[w]
    if w == 'b': h.ac = -h.ac
    h.sd = np.cross(h.ac, h.fd); h.F = np.stack([h.sd, h.ac, h.fd], 1); h.pose({}); r.pose({}); u = lambda m: m[:3, :3] / np.linalg.norm(m[:3, 0])
    for k in list(h.axes):      # the hinge of every finger: the right one's, seen in the mirror (a hinge turns the other way round there)
        n = r.name[k]; a = r.F.T @ u(r.M[n]) @ np.array(r.axes[k][0]); h.axes[k] = (u(h.M[n]).T @ h.F @ -(MX @ a), r.axes[k][1])
    return h
def hold(w, z0):
    h = left(w); a = np.array([0, np.cos(np.radians(H.LEAN)), np.sin(np.radians(H.LEAN))]); own = h.own; ang = {}; T, C = np.array([-.138, -.117, -.100, -.055, .045, .088, .092, .108]), np.array([.0, .035, .031, .0245, .0245, .028, .038, .038])
    def gap(P, p): v = P - p; t = v @ a; return np.where((t > -.13) & (t < .108), np.linalg.norm(v - t[:, None] * a, axis=1) - np.interp(t, T, C), 9.)
    loc = lambda A: h.samples(h.pose(A)) @ h.F; palm = np.isin(own, ['RightHand', 'HandR']); P0 = loc({}); lo, hi = 0., .15
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (lo, m) if gap(P0[palm], np.array([-m, 0, z0])).min() > .0003 else (m, hi)
    p = np.array([-hi, 0, z0]); inf = {}
    def turn(j, ax, top, seg, sign=1, free=False):
        t, st = 0., np.radians(3)
        while t < np.radians(top):
            d = gap(loc({**ang, j: axang(ax, sign * (t + st))})[seg], p).min()
            if (d > .0006) if free else (d < .0006):
                if st < np.radians(.4): t += st * free; break
                st /= 2; continue
            t += st
        ang[j] = axang(ax, sign * t); inf[j] = round(float(np.degrees(t)) * sign, 1)
    th = H.TH[w]; un = lambda j: (h.pose(ang), h.M[h.name[j]][:3, :3] / np.linalg.norm(h.M[h.name[j]][:3, 0]))[1]; turn(th[0], un(th[0]).T @ h.ac, 80, np.isin(own, th), -1, True)
    for j in th[1:]: turn(j, un(j).T @ h.ac, 45, np.isin(own, th[th.index(j):]), 1)
    for ch in H.CH[w]:
        for i, j in enumerate(ch): turn(j, h.axes[j][0], (100 if i == 0 else 80) if w == 'a' else 96, np.isin(own, ch[i:]))
    P = loc(ang); D = gap(P, p); rep = {k.replace('Right', '').replace('Hand', '') or 'Palm': round(float(D[own == k].min()) * 1000, 1) for k in sorted(set(own)) if 'Wrist' not in k and 'Fore' not in k}; out = {}
    for n in h.order: k = h.key[n]; out[k.replace('Right', 'Left') if w == 'a' else k[:-1] + 'L'] = [round(float(x), 5) for x in qmul(h.rest[n], ang.get(k, np.array([0, 0, 0, 1.])))]
    return dict(p=[round(float(x), 5) for x in h.F @ p], q=[round(float(x), 5) for x in mq(h.F)], fingers=out), inf, rep, P, p
if __name__ == '__main__':
    J = {}
    for w, z0 in (('a', .102), ('b', .104)): J[w], inf, rep, _, p = hold(w, z0); print(w, np.round(p, 4), inf, '\n   mm between skin and grip', rep)
    json.dump(J, open(HERE + '/hands/hold_left.json', 'w'), indent=1)
