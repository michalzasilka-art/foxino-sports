# s21_grippad.py: the "grip pad". The cat's paws are mitten blobs with no finger skin of their own, so a paw centred
# on the grip has its palm skin inside the grip rubber. This opens a channel through the paw (a curled fist): rest
# vertices of the hand skin move (rest space, inverse LBS per pose, so the skinned result lands where we want it) until,
# in every frame of every clip where hare holds that grip (grip_all: every frame, so the hand leaving the bar too), no hand vertex is inside the grip cylinder (rubber radius +
# grip_margin) along the rubber's length. Max need per vertex over the frames, smoothed over the paw, a few rounds
# with the palm target re-centred each round (s09 puts the hand-skin centroid on the grip axis). Normals recomputed.
#   blender -b --factory-startup -P s21_grippad.py -- <hare_dec.glb> <hare_points.json> <cat_rig.json> <cat_mesh.json> <params.json> <out_mesh.json>
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]; OUTM = argv[5]
sys.argv = sys.argv[:sys.argv.index('--') + 1] + argv[:5] + ['_unused.json']
import numpy as np
import s09_anim as S
from surf import xf
from mathutils import Vector
PAR = S.PAR; BODY = S.BODY; MT = S.MT; BIKE = S.BIKE; order = S.order; REF = S.REF
S.init_neutral()
MARG = PAR.get('grip_margin', 0.0025); STEP = int(PAR.get('grip_step', 2))
pk = [tuple(np.round(BODY.p[i, :3], 5)) for i in range(len(BODY.p))]
gid = {}; G = np.array([gid.setdefault(k, len(gid)) for k in pk]); NG = len(gid)
nb = [set() for _ in range(NG)]
for a, b, c in BODY.tris:
    for x, y in ((a, b), (b, c), (c, a)): nb[G[x]].add(G[y]); nb[G[y]].add(G[x])
HAND = {sd: np.where((BODY.cls == 'hand') & (BODY.side == sd))[0] for sd in 'LR'}
inreg = np.zeros(NG, bool)
for sd in 'LR': inreg[G[HAND[sd]]] = True
# rubber half length along the axis: fork_bars verts at the grip radius around the grip centre
W0 = S.C.worlds(None, 0); Bn0, Bi0, s0 = BIKE.frame_of(W0); Vf0 = BIKE.part(W0, 'fork_bars', Bi0)[0]; HL = {}
for sd in 'LR':
    c, ax, r, gp = MT.grip[sd]; d = Vf0 - c; al = d @ ax; rad = np.linalg.norm(d - np.outer(al, ax), axis=1)
    on = (np.abs(rad - r) < 0.004) & (np.abs(al) < 0.08); HL[sd] = (al[on].min(), al[on].max())
    print('GRIP', sd, 'r %.4f' % r, 'along %.3f..%.3f' % HL[sd])
frames = []
for a in S.H.g.j['animations']:
    clip = a['name']; n = int(round(S.H.dur[clip] * 30)) + 1
    frames += [(clip, k) for k in range(0, n, STEP)]
delta = np.zeros((len(BODY.p), 3))


def palm_reset():
    for sd in ('Left', 'Right'):
        m = HAND[sd[0]]
        S.PALM[sd] = S.CW0[sd + 'Hand'].inverted() @ Vector(BODY.p[m, :3].mean(axis=0))


for it in range(int(PAR.get('grip_iter', 4))):
    BODY.p[:, :3] += delta; palm_reset()
    best = {}; worst = 0.0; wf = None
    for clip, k in frames:
        fl = REF[clip]
        sides = [sd for sd in 'LR' if fl['hand' + sd][min(k, len(fl['hand' + sd]) - 1)] or PAR.get('grip_all')]
        if not sides: continue
        keys, res, Pz = S.solve(clip, k / 30.0, None)
        Wj = {j: Pz.W(j) for j in order}; WC = S.C.worlds(clip, k / 30.0); Bn, Bi, s_ = BIKE.frame_of(WC)
        idx = np.concatenate([HAND[sd] for sd in sides]); V = np.zeros((len(BODY.p), 3))
        sub = BODY.skin(Wj)   # (whole body; cheap enough at 4.5k verts)
        Vb = xf(Bi, sub)
        for sd in sides:
            c, ax, r, gp = MT.grip[sd]; a0, a1 = HL[sd]
            for i in HAND[sd]:
                d = Vb[i] - c; al = d @ ax
                if al < a0 - 0.005 or al > a1 + 0.005: continue
                pp = d - al * ax; rad = np.linalg.norm(pp)
                need = r + MARG - rad
                if need <= 0: continue
                if need > worst: worst, wf = need, (clip, k, sd)
                u = pp / max(rad, 1e-4)
                A = np.zeros((3, 3))
                for cc in range(4):
                    w = BODY.w[i, cc]
                    if w > 0: A += w * (np.array(Bi) @ np.array(Wj[order[BODY.j[i, cc]]]) @ BODY.ibm[order[BODY.j[i, cc]]])[:3, :3]
                dr = np.linalg.solve(A, u * need)
                g_ = G[i]
                if need > best.get(g_, (0,))[0]: best[g_] = (need, dr)
    BODY.p[:, :3] -= delta
    print('GPAD it', it, 'verts', len(best), 'worst need %.4f' % worst, wf)
    if not best or worst < 0.0008: break
    add = np.zeros((NG, 3))
    for g_, (need, dr) in best.items(): add[g_] = dr * PAR.get('grip_gain', 1.1)
    for _ in range(int(PAR.get('grip_smooth', 2))):
        sm = add.copy()
        for g_ in np.where(inreg)[0]:
            ns = [q for q in nb[g_] if inreg[q]]
            if ns: sm[g_] = 0.5 * add[g_] + 0.5 * np.mean(add[ns], axis=0)
        mag = np.linalg.norm(add, axis=1) >= np.linalg.norm(sm, axis=1)
        add = np.where(mag[:, None], add, sm)
    gd = np.zeros((NG, 3))
    for i in range(len(BODY.p)): gd[G[i]] = delta[i]
    gd += add; delta = gd[G]
    print('GPAD it', it, 'max move %.4f' % np.linalg.norm(delta, axis=1).max())
M = json.load(open(argv[3]))
P2 = BODY.p[:, :3] + delta
moved = np.where(np.linalg.norm(delta, axis=1) > 1e-6)[0]
fn = np.zeros((NG, 3))
for a, b, c in BODY.tris:
    n_ = np.cross(P2[b] - P2[a], P2[c] - P2[a]); fn[G[a]] += n_; fn[G[b]] += n_; fn[G[c]] += n_
touch = set(G[moved])
for g_ in list(touch): touch |= nb[g_]
for i in range(len(P2)):
    M['pos'][i] = [float(v) for v in P2[i]]
    if G[i] in touch:
        n_ = fn[G[i]]; M['nor'][i] = [float(v) for v in n_ / (np.linalg.norm(n_) or 1)]
json.dump(M, open(OUTM, 'w'))
print('GPAD_DONE moved verts', len(moved), 'max move %.4f' % np.linalg.norm(delta, axis=1).max())
