"""how the right hands of Foxino (a) and Rob (b) close round the grip: python gad_hold.py -> hands/hold.json
The palm is laid on the grip, then every finger closes until its skin touches it (a joint stops when anything behind it touches). The thumb goes round the back of the grip.
hold.json: p, q = the gadget in the hand joint's frame (metres of the game, without the figure's scale); fingers = the turns of the finger joints as they are written to the bones"""
import os, json, numpy as np
from gad_rig import *
HERE = os.path.dirname(os.path.abspath(__file__)); LEAN, R0 = 20, .0245
CH = {'a': [['RightHandIndex1', 'RightHandIndex2', 'RightHandIndex3'], ['RightHandMiddle1', 'RightHandMiddle2', 'RightHandMiddle3'], ['RightHandPinky1', 'RightHandPinky2', 'RightHandPinky3']], 'b': [['FingersR', 'TipsR']]}; TH = {'a': ['RightHandThumb1', 'RightHandThumb2', 'RightHandThumb3'], 'b': ['ThumbR']}
def hold(w, z0):
    h = Hand(w); a = np.array([0, np.cos(np.radians(LEAN)), np.sin(np.radians(LEAN))]); own = h.own; ang = {}; prof = lambda t: np.interp(t, [-.138, -.117, -.100, -.055, .045, .088, .092, .108], [.0, .035, .031, .0245, .0245, .028, .038, .038])      # the grip is thicker at both ends
    def gap(P, p): v = P - p; t = v @ a; return np.where((t > -.13) & (t < .108), np.linalg.norm(v - t[:, None] * a, axis=1) - prof(t), 9.)
    loc = lambda A: h.samples(h.pose(A)) @ h.F
    palm = np.isin(own, ['RightHand', 'HandR']); P0 = loc({}); lo, hi = 0., .15
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (lo, m) if gap(P0[palm], np.array([m, 0, z0])).min() > .0003 else (m, hi)
    p = np.array([hi, 0, z0])
    def turn(j, ax, top, seg, sign=1, until='touch'):
        t, st = 0., np.radians(3)
        while t < np.radians(top):
            d = gap(loc({**ang, j: axang(ax, sign * (t + st))})[seg], p).min()
            if (d < .0006) if until == 'touch' else (d > .0006):
                if st < np.radians(.4): t += st * (until != 'touch'); break
                st /= 2; continue
            t += st
        ang[j] = axang(ax, sign * t); return round(float(np.degrees(t)) * sign, 1)
    inf = {}
    th = TH[w]; seg = np.isin(own, th); M = h.M[h.name[th[0]]][:3, :3]; G = M / np.linalg.norm(M[:, 0])      # the thumb first: sideways, out of the grip's way, then round it
    inf[th[0]] = turn(th[0], G.T @ h.ac, 80, seg, 1, 'free')
    if gap(loc(ang)[seg], p).min() > .002: inf[th[0] + ' back'] = 0
    for j in th[1:]:
        h.pose(ang); M = h.M[h.name[j]][:3, :3]; G = M / np.linalg.norm(M[:, 0]); inf[j] = turn(j, G.T @ h.ac, 45, np.isin(own, th[th.index(j):]), -1)
    for ch in CH[w]:
        for i, j in enumerate(ch): inf[j] = turn(j, h.axes[j][0], (100 if i == 0 else 80) if w == 'a' else 96, np.isin(own, ch[i:]))
    P = loc(ang); D = gap(P, p); rep = {str(k): round(float(D[own == k].min()) * 1000, 1) for k in sorted(set(own)) if 'Wrist' not in k and 'Fore' not in k}; F = h.F; q = mq(F); out = {}
    for n in h.order: k = h.key[n]; out[k] = [round(float(x), 5) for x in qmul(h.rest[n], ang.get(k, np.array([0, 0, 0, 1.])))]
    return dict(p=[round(float(x), 5) for x in F @ p], q=[round(float(x), 5) for x in q], fingers=out), inf, rep, P, p
if __name__ == '__main__':
    J = {}
    for w, z0 in (('a', .102), ('b', .104)): J[w], inf, rep, _, p = hold(w, z0); print(w, np.round(p, 4), inf, '\n   mm between skin and grip', rep)
    json.dump(J, open(HERE + '/hands/hold.json', 'w'), indent=1)
